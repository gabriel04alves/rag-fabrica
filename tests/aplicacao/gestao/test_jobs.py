import pytest

from rag_fabrica.aplicacao.ingestao.execucao import ExecutarProximoJob
from rag_fabrica.aplicacao.ingestao.ingerir import Ingerir
from rag_fabrica.aplicacao.ingestao.remocao import RemoverRepositorio
from rag_fabrica.aplicacao.gestao.jobs import ListarJobs, SolicitarIngestao, SolicitarInventario
from rag_fabrica.aplicacao.gestao.repositorios import (
    SolicitarReindexacao,
    SolicitarRemocao,
    SolicitarSincronizacao,
)
from rag_fabrica.dominio import (
    AcessoNegado,
    ClasseAtivo,
    EtapaIngestao,
    Papel,
    ProgressoIngestao,
    Repositorio,
    StatusJob,
    TipoJob,
    Usuario,
)
from tests import fakes

ADMIN = Usuario("local", Papel.ADMIN)
USUARIO = Usuario("u1", Papel.USUARIO)
FRONT = Repositorio("fabrica-ifc", "portal-front")


@pytest.fixture
def fila():
    return fakes.FilaFalsa()


def _executor(fila, levantar=None, ingerir=None, indice=None, catalogo=None):
    indice = indice or fakes.IndiceFalso()
    catalogo = catalogo or fakes.CatalogoFalso()
    ingerir = ingerir or Ingerir(
        fakes.ColetorFalso({"README.md": "# Oi", "a.py": "x = 1"}, sha="abc123"),
        fakes.EmbedderFalso(), indice, catalogo, fakes.RelogioFalso(), **fakes.sem_a3(),
    )
    return ExecutarProximoJob(
        fila, fakes.RelogioFalso(), levantar or (lambda org: {"repositorios": 0}), ingerir,
        catalogo, RemoverRepositorio(indice, catalogo),
    )


def test_solicitar_grava_jobs_pendentes(fila):
    inventario = SolicitarInventario(fila, fakes.RelogioFalso(), "fabrica-ifc")(ADMIN)
    ingestoes = SolicitarIngestao(fila, fakes.RelogioFalso(), fakes.CatalogoFalso())(ADMIN, [fakes.REPO, FRONT])
    assert (inventario.tipo, inventario.parametros) == (TipoJob.INVENTARIO, {"org": "fabrica-ifc"})
    assert [j.parametros for j in ingestoes] == [
        {"repositorio": "fabrica-ifc/portal"},
        {"repositorio": "fabrica-ifc/portal-front"},
    ]
    assert all(j.status is StatusJob.PENDENTE and j.solicitado_por == "local" for j in fila.jobs.values())
    assert [j.id for j in ListarJobs(fila)(ADMIN)] == [3, 2, 1]


@pytest.mark.parametrize(
    "chamar",
    [
        lambda f: SolicitarInventario(f, fakes.RelogioFalso(), "fabrica-ifc")(USUARIO),
        lambda f: SolicitarIngestao(f, fakes.RelogioFalso(), fakes.CatalogoFalso())(USUARIO, [fakes.REPO]),
        lambda f: ListarJobs(f)(USUARIO),
    ],
)
def test_fila_so_para_admin(fila, chamar):
    with pytest.raises(AcessoNegado):
        chamar(fila)
    assert fila.jobs == {}


def test_worker_executa_inventario(fila):
    chamadas = []

    def levantar(org):
        chamadas.append(org)
        return {"repositorios": 2, "com_erro": 0, "erros": []}

    SolicitarInventario(fila, fakes.RelogioFalso(), "fabrica-ifc")(ADMIN)
    job = _executor(fila, levantar=levantar)()
    assert chamadas == ["fabrica-ifc"]
    assert job.status is StatusJob.CONCLUIDO
    assert job.resultado == {"repositorios": 2, "com_erro": 0, "erros": []}
    assert job.concluido_em is not None


def test_worker_executa_ingestao_com_o_caso_de_uso_da_spec_001(fila):
    indice, catalogo = fakes.IndiceFalso(), fakes.CatalogoFalso()
    SolicitarIngestao(fila, fakes.RelogioFalso(), fakes.CatalogoFalso())(ADMIN, [fakes.REPO])
    job = _executor(fila, indice=indice, catalogo=catalogo)()
    assert job.status is StatusJob.CONCLUIDO
    assert job.resultado["sha"] == "abc123"
    assert job.resultado["chunks_por_classe"] == {"codigo": 1, "documentacao": 1}
    assert job.resultado["ativos_por_classe"] == {"codigo": 1, "documentacao": 1}
    assert job.resultado["ativos_por_tipo"] == {"codigo": 1, "doc": 1}
    assert job.resultado["segredos_mascarados"] == 0
    assert job.resultado["discussoes_truncadas"] == 0
    assert job.resultado["indice"] == {"hnsw": {"space": "cosine"}}
    assert job.resultado["reprocessado"] is False
    assert len(indice.colecoes) == 1
    assert [r.repositorio for r in catalogo.listar_repositorios()] == [fakes.REPO]


def test_falha_vira_erro_com_mensagem(fila):
    def levantar(org):
        raise RuntimeError("GitHub respondeu 401")

    SolicitarInventario(fila, fakes.RelogioFalso(), "fabrica-ifc")(ADMIN)
    job = _executor(fila, levantar=levantar)()
    assert job.status is StatusJob.ERRO
    assert job.erro == "GitHub respondeu 401"


def test_falha_sem_mensagem_mostra_o_tipo(fila):
    def levantar(org):
        raise KeyError()

    SolicitarInventario(fila, fakes.RelogioFalso(), "fabrica-ifc")(ADMIN)
    assert _executor(fila, levantar=levantar)().erro == "KeyError"


def test_fila_vazia_devolve_none(fila):
    assert _executor(fila)() is None


def test_recupera_jobs_interrompidos(fila):
    SolicitarInventario(fila, fakes.RelogioFalso(), "fabrica-ifc")(ADMIN)
    fila.proximo(fakes.RelogioFalso().agora())  # o worker morreu aqui
    assert _executor(fila).recuperar_interrompidos() == 1
    assert fila.jobs[1].status is StatusJob.ERRO and "interrompido" in fila.jobs[1].erro


def test_inventario_sem_organizacao_e_recusado(fila):
    with pytest.raises(ValueError, match="organização"):
        SolicitarInventario(fila, fakes.RelogioFalso(), None)(ADMIN)
    assert fila.jobs == {}


def test_job_de_ingestao_pode_reprocessar_da_camada_bruta(fila):
    chamadas = []

    def ingerir(repositorio, reprocessar=False, progresso=None):
        chamadas.append(reprocessar)
        raise RuntimeError("issues e PRs não estão na camada bruta")

    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": "fabrica-ifc/portal", "reprocessar": True},
                    "admin-local", fakes.RelogioFalso().agora())
    job = _executor(fila, ingerir=ingerir)()
    assert chamadas == [True]
    assert job.status is StatusJob.ERRO and "camada bruta" in job.erro


def _ingerir_ramos(coletor):
    return Ingerir(
        coletor, fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso(),
        fakes.RelogioFalso(), **fakes.sem_a3(),
    )


def test_ingestao_registra_ramos_blobs_chunks_e_textos(fila):
    """SPEC-024: o job diz quantos ramos, versões e chunks entraram, e quanto custou (RNF02, RNF03)."""
    coletor = fakes.ColetorFalso(por_ramo={
        "main": {"README.md": "# Oi"},
        "dev": {"README.md": "# Oi", "a.py": "x = 1"},
    })
    SolicitarIngestao(fila, fakes.RelogioFalso(), fakes.CatalogoFalso())(ADMIN, [fakes.REPO])
    job = _executor(fila, ingerir=_ingerir_ramos(coletor))()
    assert job.status is StatusJob.CONCLUIDO
    assert job.resultado["ramos"] == {"main": "ponta-main", "dev": "ponta-dev"}
    assert job.resultado["ramo_padrao"] == "main"
    assert job.resultado["blobs_distintos"] == 2
    assert job.resultado["arquivos_por_classe"] == {"codigo": 1, "documentacao": 1}
    assert job.resultado["chunks"] == 2
    assert job.resultado["textos_embeddados"] == 2
    assert job.resultado["embedder"] == {"nome": "falso-64", "revisao": "falso", "dimensao": 64}


def test_falha_do_git_na_ingestao_vira_erro(fila):
    class ColetorQuebrado:
        def capturar(self, repositorio, atualizar=True):
            raise RuntimeError("git ls-tree falhou: not a tree object")

    SolicitarIngestao(fila, fakes.RelogioFalso(), fakes.CatalogoFalso())(ADMIN, [fakes.REPO])
    job = _executor(fila, ingerir=_ingerir_ramos(ColetorQuebrado()))()
    assert job.status is StatusJob.ERRO
    assert job.erro == "git ls-tree falhou: not a tree object"


def test_reindexar_atualiza_a_contagem_por_classe(fila):
    """Critério da SPEC-005: o job conclui e o catálogo traz a contagem nova."""
    indice, catalogo = fakes.IndiceFalso(), fakes.CatalogoFalso()
    coletor = fakes.ColetorFalso({"a.py": "x = 1"}, sha="abc123")
    ingerir = Ingerir(coletor, fakes.EmbedderFalso(), indice, catalogo, fakes.RelogioFalso(), **fakes.sem_a3())
    SolicitarSincronizacao(catalogo, fila, fakes.RelogioFalso())(ADMIN, fakes.REPO)
    _executor(fila, ingerir=ingerir, indice=indice, catalogo=catalogo)()
    coletor.arquivos = {"a.py": "x = 1", "README.md": "# Oi"}

    SolicitarReindexacao(catalogo, fila, fakes.RelogioFalso())(ADMIN, fakes.REPO)
    job = _executor(fila, ingerir=ingerir, indice=indice, catalogo=catalogo)()

    assert job.status is StatusJob.CONCLUIDO and job.resultado["reprocessado"] is True
    assert catalogo.listar_repositorios()[0].chunks_por_classe == {
        ClasseAtivo.CODIGO: 1, ClasseAtivo.DOCUMENTACAO: 1,
    }


def test_job_de_repositorio_pausado_depois_de_enfileirado_vira_erro(fila):
    catalogo = fakes.CatalogoFalso()
    chamadas = []
    SolicitarSincronizacao(catalogo, fila, fakes.RelogioFalso())(ADMIN, fakes.REPO)
    catalogo.pausar(fakes.REPO, True)
    job = _executor(fila, ingerir=lambda r, reprocessar=False, progresso=None: chamadas.append(r), catalogo=catalogo)()
    assert chamadas == []
    assert job.status is StatusJob.ERRO and "pausado" in job.erro


def test_worker_remove_o_repositorio(fila):
    indice, catalogo = fakes.IndiceFalso(), fakes.CatalogoFalso()
    SolicitarSincronizacao(catalogo, fila, fakes.RelogioFalso())(ADMIN, fakes.REPO)
    _executor(fila, indice=indice, catalogo=catalogo)()
    colecao = catalogo.listar_repositorios()[0].colecao
    projeto = catalogo.criar_projeto("Portal", fakes.RelogioFalso().agora())
    catalogo.associar(projeto.id, [fakes.REPO])

    SolicitarRemocao(catalogo, fila, fakes.RelogioFalso())(ADMIN, fakes.REPO)
    job = _executor(fila, indice=indice, catalogo=catalogo)()

    assert job.status is StatusJob.CONCLUIDO
    assert job.resultado == {"colecao": colecao, "removida": True}
    assert colecao not in indice.colecoes
    assert catalogo.listar_repositorios() == []
    assert catalogo.listar_projetos()[0].repositorios == []


# SPEC-029: o progresso fica em `jobs` durante a execução.

PROGRESSO = ProgressoIngestao(EtapaIngestao.EMBEDDING, ramos=2, textos_embeddados=100, textos_total=300)


def test_progresso_fica_gravado_durante_a_execucao(fila):
    vistos = []

    def ingerir(repositorio, reprocessar=False, progresso=None):
        progresso(PROGRESSO)
        vistos.append(fila.obter(1))  # o app lendo a fila no meio do job
        raise RuntimeError("parou aqui")

    SolicitarIngestao(fila, fakes.RelogioFalso(), fakes.CatalogoFalso())(ADMIN, [fakes.REPO])
    _executor(fila, ingerir=ingerir)()
    assert vistos[0].status is StatusJob.EXECUTANDO
    assert vistos[0].progresso == PROGRESSO
    assert vistos[0].progresso_em == fakes.RelogioFalso().agora()


def test_falha_no_meio_mantem_o_ultimo_progresso_e_o_erro(fila):
    """RNF02: o admin vê até onde o job foi e por que parou."""

    def ingerir(repositorio, reprocessar=False, progresso=None):
        progresso(ProgressoIngestao(EtapaIngestao.DISCUSSOES))
        progresso(PROGRESSO)
        raise RuntimeError("429: cota diária de embedding esgotada")

    SolicitarIngestao(fila, fakes.RelogioFalso(), fakes.CatalogoFalso())(ADMIN, [fakes.REPO])
    job = _executor(fila, ingerir=ingerir)()
    assert job.status is StatusJob.ERRO
    assert job.erro == "429: cota diária de embedding esgotada"
    assert job.progresso == PROGRESSO


def test_ingestao_real_termina_com_o_progresso_no_indice(fila):
    SolicitarIngestao(fila, fakes.RelogioFalso(), fakes.CatalogoFalso())(ADMIN, [fakes.REPO])
    job = _executor(fila)()
    assert job.status is StatusJob.CONCLUIDO
    assert job.progresso.etapa is EtapaIngestao.INDICE
    assert job.progresso.textos_embeddados == job.resultado["textos_embeddados"]


def test_reindexar_sem_o_modelo_falha_o_job_com_a_mensagem(fila):
    """SPEC-032: sem troca de embedder; o job termina em erro e diz por quê (RNF02)."""

    class SemModelo(fakes.EmbedderFalso):
        def embeddar_documentos(self, textos):
            raise RuntimeError("Não foi possível carregar o modelo de embedding m (abc1234): sem rede")

    indice, catalogo = fakes.IndiceFalso(), fakes.CatalogoFalso()
    ingerir = Ingerir(
        fakes.ColetorFalso({"README.md": "# Oi"}, sha="abc123"),
        SemModelo(), indice, catalogo, fakes.RelogioFalso(), **fakes.sem_a3(),
    )
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": "fabrica-ifc/portal", "reprocessar": True},
                    "admin-local", fakes.RelogioFalso().agora())
    job = _executor(fila, ingerir=ingerir, indice=indice, catalogo=catalogo)()
    assert job.status is StatusJob.ERRO and "carregar o modelo de embedding" in job.erro
    assert catalogo.listar_repositorios() == []  # nada gravado com vetor de outro modelo
