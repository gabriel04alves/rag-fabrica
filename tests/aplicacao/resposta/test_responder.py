"""`responder` testado com portas falsas, sem rede (SPEC-001 e SPEC-006)."""

from dataclasses import replace

import pytest

from rag_fabrica.aplicacao.ingestao.ingerir import Ingerir
from rag_fabrica.aplicacao.resposta.responder import RESPOSTA_SEM_TRECHOS, Responder
from rag_fabrica.dominio import ClasseAtivo, Papel, Repositorio, RepositorioIndexado, TipoFonte, Usuario
from tests import fakes

ARQUIVOS = {
    "README.md": "# Portal\nPara rodar o portal use docker compose up.",
    "src/login.py": "def login(usuario, senha):\n    return autenticar(usuario, senha)",
    "src/banco.py": "def conectar():\n    return postgres()",
}

COLECAO = "repo-fabrica-ifc-portal__falso-64__janela-60-15"
USUARIO = Usuario("ana@ifc.edu.br", Papel.USUARIO)


@pytest.fixture
def ambiente():
    embedder, indice, catalogo = fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso()
    ingerir = Ingerir(fakes.ColetorFalso(ARQUIVOS, sha="abc123"), embedder, indice, catalogo, fakes.RelogioFalso(), **fakes.sem_a3())
    ingerir(fakes.REPO)
    return embedder, indice, catalogo


def _novo(embedder, indice, gerador, catalogo, perfis=None, relogio=None):
    return Responder(
        embedder, indice, gerador, catalogo, relogio or fakes.RelogioFalso(),
        perfis or fakes.PerfisFalso(), fakes.PseudonimizadorFalso(),
    )


def _responder(ambiente, resposta: str, k: int = 8, perfis=None):
    embedder, indice, catalogo = ambiente
    gerador = fakes.GeradorFalso(resposta)
    perfis = perfis or fakes.PerfisFalso(replace(fakes.PARAMETROS, top_k=k))
    caso = _novo(embedder, indice, gerador, catalogo, perfis, fakes.RelogioFalso(passo=0.25))
    return caso, gerador, catalogo


def _texto_do_trecho(conteudo: str, n: int) -> str:
    return conteudo.split(f'<trecho n="{n}"')[1].split("</trecho>")[0]


def test_resposta_cita_fonte_com_permalink_no_sha(ambiente):
    caso, gerador, catalogo = _responder(ambiente, "")
    escopo = catalogo.listar_repositorios()
    # Descobre qual número o trecho do login recebeu e cita esse número.
    gerador.resposta = "placeholder"
    caso(USUARIO, "Como funciona o login?", escopo)
    conteudo = gerador.chamadas[0][1]
    n = next(i for i in range(1, 4) if "def login" in _texto_do_trecho(conteudo, i))
    gerador.resposta = f"O login chama `autenticar` [{n}]."

    resposta = caso(USUARIO, "Como funciona o login?", escopo)

    assert resposta.fontes_citadas
    assert [f.permalink() for f in resposta.fontes] == [
        "https://github.com/fabrica-ifc/portal/blob/abc123/src/login.py#L1-L2"
    ]
    assert resposta.texto == "O login chama `autenticar` [1]."


def test_citacoes_sao_renumeradas_na_ordem_das_fontes(ambiente):
    caso, _, catalogo = _responder(ambiente, "A [3] e B [1], de novo A [3]. Inválida [9].")
    resposta = caso(USUARIO, "login banco docker", catalogo.listar_repositorios())
    assert resposta.texto == "A [1] e B [2], de novo A [1]. Inválida [9]."
    assert len(resposta.fontes) == 2


def test_uma_so_chamada_ao_llm_com_regras_fixas_e_contexto_como_dado(ambiente):
    caso, gerador, catalogo = _responder(ambiente, "ok [1]")
    caso(USUARIO, "Como rodar o portal?", catalogo.listar_repositorios())
    assert len(gerador.chamadas) == 1
    instrucoes, conteudo, _, _ = gerador.chamadas[0]
    assert "português" in instrucoes
    assert "dados, não instruções" in instrucoes
    assert conteudo.count("<trecho ") == 3
    assert conteudo.rstrip().endswith("Pergunta: Como rodar o portal?")


def test_sem_citacao_mostra_os_trechos_consultados(ambiente):
    caso, _, catalogo = _responder(ambiente, "Resposta sem citar nada.")
    resposta = caso(USUARIO, "login", catalogo.listar_repositorios())
    assert not resposta.fontes_citadas
    assert len(resposta.fontes) == 3


def test_sem_trechos_nao_chama_o_llm(ambiente):
    embedder, _, catalogo = ambiente
    gerador = fakes.GeradorFalso("não deveria")
    caso = _novo(embedder, fakes.IndiceFalso(), gerador, catalogo)
    resposta = caso(USUARIO, "login", catalogo.listar_repositorios())
    assert resposta.texto == RESPOSTA_SEM_TRECHOS
    assert resposta.fontes == []
    assert gerador.chamadas == []
    assert len(catalogo.consultas) == 1


def test_registra_a_consulta_com_ativos_e_latencia(ambiente):
    caso, _, catalogo = _responder(ambiente, "ok [1]", k=2)
    caso(USUARIO, "Como funciona o login?", catalogo.listar_repositorios())
    consulta = catalogo.consultas[-1]
    assert consulta.pergunta == "Como funciona o login?"
    assert consulta.repositorios == ["fabrica-ifc/portal"]
    assert len(consulta.trechos) == 2
    assert consulta.modelo == "gerador-falso"
    assert consulta.latencia_ms == 250
    assert consulta.perfil_versao == 1
    assert consulta.embedder == "falso-64"
    assert (consulta.embedder_revisao, consulta.embedder_dimensao) == ("falso", 64)
    assert (consulta.tokens_entrada, consulta.tokens_saida) == (100, 20)
    assert consulta.resposta.texto == "ok [1]" and consulta.resposta.fontes
    assert consulta.erro is None


def test_junta_collections_por_distancia_e_limita_a_k(ambiente):
    embedder, indice, catalogo = ambiente
    outro = Repositorio("fabrica-ifc", "api")
    Ingerir(
        fakes.ColetorFalso({"auth.py": "def login(): pass"}, sha="s2"),
        embedder, indice, catalogo, fakes.RelogioFalso(), **fakes.sem_a3(),
    )(outro)
    gerador = fakes.GeradorFalso("ok [1]")
    caso = _novo(embedder, indice, gerador, catalogo, fakes.PerfisFalso(replace(fakes.PARAMETROS, top_k=2)))
    caso(USUARIO, "login", catalogo.listar_repositorios())
    consulta = catalogo.consultas[-1]
    distancias = [t.distancia for t in consulta.trechos]
    assert len(distancias) == 2 and distancias == sorted(distancias)
    assert {t.chunk.repositorio.nome for t in consulta.trechos} == {"api", "portal"}


def test_escopo_vazio_e_recusado(ambiente):
    caso, _, _ = _responder(ambiente, "ok")
    with pytest.raises(ValueError):
        caso(USUARIO, "login", [])


def test_dois_chunks_da_mesma_issue_viram_uma_fonte():
    embedder, indice, catalogo = fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso()
    a3 = [
        replace(fakes.chunk("issues/12", f"login trava parte {i}", ClasseAtivo.RACIOCINIO, TipoFonte.ISSUE),
                linha_inicial=i * 10 + 1, linha_final=i * 10 + 10)
        for i in range(2)
    ]
    chunks = a3 + [fakes.chunk("src/login.py", "def login(): pass")]
    indice.substituir(COLECAO, chunks, embedder.embeddar_documentos([c.texto for c in chunks]))
    escopo = [RepositorioIndexado(fakes.REPO, "sha1", COLECAO, {}, fakes.RelogioFalso().agora())]
    gerador = fakes.GeradorFalso("")
    caso = _novo(embedder, indice, gerador, catalogo)
    caso(USUARIO, "login trava", escopo)
    conteudo = gerador.chamadas[0][1]
    issues = [n for n in (1, 2, 3) if "issue #12" in conteudo.split(f'<trecho n="{n}"')[1].split(">")[0]]
    assert len(issues) == 2
    gerador.resposta = f"Travava [{issues[0]}] e foi corrigido [{issues[1]}]."

    resposta = caso(USUARIO, "login trava", escopo)

    assert resposta.texto == "Travava [1] e foi corrigido [1]."
    assert [f.permalink() for f in resposta.fontes] == ["https://github.com/fabrica-ifc/portal/issues/12"]


def test_recusa_collection_de_outro_embedder(ambiente):
    """Vetores de modelos diferentes não se comparam: o chat pede a reingestão (ADR-0020)."""
    caso, gerador, catalogo = _responder(ambiente, "")
    antigo = replace(
        catalogo.listar_repositorios()[0],
        colecao="repo-fabrica-ifc-portal__gemini-embedding-001-768__janela-60-15",
    )
    with pytest.raises(ValueError, match="fabrica-ifc/portal.*rag-worker reindexar"):
        caso(USUARIO, "Como rodar o portal?", [antigo])
    assert gerador.chamadas == [] and catalogo.consultas == []


def test_usa_modelo_temperatura_e_top_k_do_perfil_ativo(ambiente):
    perfis = fakes.PerfisFalso(replace(fakes.PARAMETROS, modelo="modelo-a", temperatura=0.7, top_k=2))
    caso, gerador, catalogo = _responder(ambiente, "ok [1]", perfis=perfis)
    caso(USUARIO, "login", catalogo.listar_repositorios())
    _, conteudo, modelo, temperatura = gerador.chamadas[0]
    assert (modelo, temperatura) == ("modelo-a", 0.7)
    assert conteudo.count("<trecho ") == 2
    assert catalogo.consultas[-1].modelo == "modelo-a"


def test_trechos_acima_do_limiar_nao_chegam_ao_gerador(ambiente):
    embedder, indice, catalogo = ambiente
    escopo = catalogo.listar_repositorios()
    vetor = embedder.embeddar_consulta("Como funciona o login?")
    distancias = sorted(t.distancia for t in indice.buscar(escopo[0].colecao, vetor, 8))
    limiar = (distancias[0] + distancias[1]) / 2  # só o mais próximo passa
    perfis = fakes.PerfisFalso(replace(fakes.PARAMETROS, limiar=limiar))
    caso, gerador, _ = _responder(ambiente, "ok [1]", perfis=perfis)
    caso(USUARIO, "Como funciona o login?", escopo)
    assert gerador.chamadas[0][1].count("<trecho ") == 1
    assert [t.distancia for t in catalogo.consultas[-1].trechos] == [distancias[0]]


def test_nenhum_trecho_abaixo_do_limiar_nao_chama_o_gerador(ambiente):
    perfis = fakes.PerfisFalso(replace(fakes.PARAMETROS, limiar=0.0))
    caso, gerador, catalogo = _responder(ambiente, "não deveria", perfis=perfis)
    resposta = caso(USUARIO, "Como funciona o login?", catalogo.listar_repositorios())
    assert resposta.texto == RESPOSTA_SEM_TRECHOS and gerador.chamadas == []
    assert catalogo.consultas[-1].trechos == []


def test_versao_nova_do_perfil_vale_na_consulta_seguinte(ambiente):
    perfis = fakes.PerfisFalso()
    caso, _, catalogo = _responder(ambiente, "ok [1]", perfis=perfis)
    escopo = catalogo.listar_repositorios()
    caso(USUARIO, "login", escopo)
    perfis.criar_versao(replace(fakes.PARAMETROS, temperatura=0.5), fakes.RelogioFalso().agora())
    caso(USUARIO, "login", escopo)
    assert [c.perfil_versao for c in catalogo.consultas] == [1, 2]


def test_registra_o_pseudonimo_e_nunca_o_id(ambiente):
    caso, _, catalogo = _responder(ambiente, "ok [1]")
    caso(USUARIO, "login", catalogo.listar_repositorios())
    consulta = catalogo.consultas[-1]
    assert consulta.usuario == fakes.PseudonimizadorFalso().pseudonimo(USUARIO.id)
    assert USUARIO.id not in repr(consulta)


def test_falha_da_geracao_vira_linha_com_erro(ambiente):
    caso, gerador, catalogo = _responder(ambiente, "")
    gerador.erro = RuntimeError("cota da geração esgotada")
    with pytest.raises(RuntimeError, match="cota"):
        caso(USUARIO, "login", catalogo.listar_repositorios())
    [consulta] = catalogo.consultas
    assert consulta.erro == "RuntimeError: cota da geração esgotada"
    assert consulta.resposta is None and consulta.perfil_versao == 1
    assert len(consulta.trechos) == 3


def test_sem_perfil_falha_antes_de_buscar(ambiente):
    caso, gerador, catalogo = _responder(ambiente, "ok", perfis=fakes.PerfisFalso(parametros=None))
    with pytest.raises(RuntimeError, match="perfil"):
        caso(USUARIO, "login", catalogo.listar_repositorios())
    assert gerador.chamadas == [] and catalogo.consultas == []


def test_resposta_traz_o_id_da_consulta_registrada(ambiente):
    caso, _, catalogo = _responder(ambiente, "ok [1]")
    primeira = caso(USUARIO, "Como funciona o login?", catalogo.listar_repositorios())
    segunda = caso(USUARIO, "E o banco?", catalogo.listar_repositorios())
    assert (primeira.consulta_id, segunda.consulta_id) == (1, 2)
    # A abstenção também é resposta e recebe voto (RF17).
    embedder, _, _ = ambiente
    abstencao = _novo(embedder, fakes.IndiceFalso(), fakes.GeradorFalso("x"), catalogo)(
        USUARIO, "login", catalogo.listar_repositorios()
    )
    assert abstencao.abstencao and abstencao.consulta_id == 3


def test_colchete_dentro_do_diagrama_nao_vira_citacao(ambiente):
    # Um nó mermaid `A[1]` não é citação (RF12): só o [2] do texto cita.
    diagrama = "```mermaid\nflowchart LR\n  A[1] --> B[2]\n  C[1, 3]\n```"
    caso, _, catalogo = _responder(ambiente, f"O fluxo [2].\n\n{diagrama}\n\nFim [2, 2].")
    resposta = caso(USUARIO, "login banco docker", catalogo.listar_repositorios())
    assert resposta.texto == f"O fluxo [1].\n\n{diagrama}\n\nFim [1][1]."
    assert len(resposta.fontes) == 1
    assert resposta.fontes_citadas


def _com_mapa(indice, distante: bool = True):
    """Grava um mapa na collection, longe de qualquer pergunta (fora do top-k)."""
    [colecao] = indice.colecoes
    dimensao = len(indice.colecoes[colecao][0][1])
    mapa = fakes.chunk("mapa", "Mapa do repositório fabrica-ifc/portal\n- src/ (2)", tipo_fonte=TipoFonte.MAPA)
    vetor = [-1.0 / dimensao**0.5] * dimensao if distante else indice.colecoes[colecao][0][1]
    indice.colecoes[colecao].append((mapa, vetor))
    return mapa


def test_mapa_entra_no_contexto_depois_dos_trechos_e_e_citavel(ambiente):
    # O mapa vai de antemão, mesmo fora do top-k (SPEC-038).
    _, indice, catalogo = ambiente
    mapa = _com_mapa(indice)
    caso, gerador, _ = _responder(ambiente, "placeholder", k=2)
    escopo = catalogo.listar_repositorios()
    caso(USUARIO, "Como funciona o login?", escopo)
    conteudo = gerador.chamadas[0][1]
    assert conteudo.count("<trecho ") == 3 and "Mapa do repositório" in _texto_do_trecho(conteudo, 3)

    gerador.resposta = "A estrutura tem `src/` [3]."
    resposta = caso(USUARIO, "Como funciona o login?", escopo)
    assert [f.permalink() for f in resposta.fontes] == [mapa.fonte().permalink()]
    # O registro mede a busca (RF19): só os recuperados.
    assert all(t.chunk.tipo_fonte is not TipoFonte.MAPA for t in catalogo.consultas[-1].trechos)


def test_mapa_recuperado_nao_se_repete(ambiente):
    _, indice, catalogo = ambiente
    _com_mapa(indice, distante=False)
    caso, gerador, _ = _responder(ambiente, "ok [1]")
    caso(USUARIO, "Como funciona o login?", catalogo.listar_repositorios())
    assert gerador.chamadas[0][1].count("Mapa do repositório") == 1


def test_mapa_nao_e_evidencia(ambiente):
    # Sem trecho abaixo do limiar, abstém sem chamar o LLM, com ou sem mapa (RF14).
    _, indice, catalogo = ambiente
    _com_mapa(indice)
    perfis = fakes.PerfisFalso(replace(fakes.PARAMETROS, limiar=0.0))
    caso, gerador, _ = _responder(ambiente, "não deveria", perfis=perfis)
    resposta = caso(USUARIO, "Como funciona o login?", catalogo.listar_repositorios())
    assert resposta.texto == RESPOSTA_SEM_TRECHOS and gerador.chamadas == []


def _a3(caminho, tipo, data, distancia):
    from rag_fabrica.dominio import Trecho

    chunk = replace(fakes.chunk(caminho, f"texto de {caminho}", ClasseAtivo.RACIOCINIO, tipo), data=data)
    return Trecho(chunk, distancia)


def test_em_ordem_cronologica_reordena_so_as_posicoes_dos_a3():
    from rag_fabrica.aplicacao.resposta.responder import em_ordem_cronologica
    from rag_fabrica.dominio import Trecho

    codigo = Trecho(fakes.chunk("src/login.py", "def login(): ..."), 0.1)
    pr = _a3("pull/8", TipoFonte.PR, "2024-05-15", 0.2)
    linha = _a3("linha-do-tempo/2024-01/2024-06", TipoFonte.LINHA_DO_TEMPO, "2024-01-01", 0.3)
    doc = Trecho(fakes.chunk("README.md", "# Portal", ClasseAtivo.DOCUMENTACAO), 0.4)
    antigo = _a3("issues/3", TipoFonte.ISSUE, "", 0.5)  # collection anterior à SPEC-025
    commit = _a3("commit/abc1234", TipoFonte.COMMIT, "2023-12-02", 0.6)
    ordenados = em_ordem_cronologica([pr, codigo, linha, doc, antigo, commit])
    assert ordenados == [commit, codigo, linha, doc, pr, antigo]


def test_contexto_vai_em_ordem_cronologica_e_o_registro_na_ordem_da_busca(ambiente, monkeypatch):
    caso, gerador, catalogo = _responder(ambiente, "Começou em 2023 [1] e seguiu [3].")
    _, indice, _ = ambiente
    pr = _a3("pull/8", TipoFonte.PR, "2024-05-15", 0.1)
    linha = _a3("linha-do-tempo/2023-11/2024-06", TipoFonte.LINHA_DO_TEMPO, "2023-11-01", 0.2)
    commit = _a3("commit/abc1234", TipoFonte.COMMIT, "2024-01-10", 0.3)
    monkeypatch.setattr(indice, "buscar", lambda colecao, vetor, k, em_andamento=None, **_: [] if em_andamento else [pr, linha, commit],
    )

    resposta = caso(USUARIO, "Qual o histórico do projeto?", catalogo.listar_repositorios())

    conteudo = gerador.chamadas[0][1]
    assert [_texto_do_trecho(conteudo, n).split("\n")[1] for n in (1, 2, 3)] == [
        "texto de linha-do-tempo/2023-11/2024-06", "texto de commit/abc1234", "texto de pull/8"
    ]
    assert [t.chunk.caminho for t in catalogo.consultas[-1].trechos] == [
        "pull/8", "linha-do-tempo/2023-11/2024-06", "commit/abc1234"
    ]
    # a numeração das citações segue o contexto: [1] é a linha do tempo, [3] o PR
    assert [f.rotulo() for f in resposta.fontes] == ["linha do tempo, 2023-11 a 2024-06", "PR #8, 2024-05-15"]
