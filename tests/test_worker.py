from rag_fabrica import composicao
from rag_fabrica.aplicacao.execucao import ExecutarProximoJob
from rag_fabrica.aplicacao.remocao import RemoverRepositorio
from rag_fabrica.aplicacao.ingerir import Ingerir
from rag_fabrica.aplicacao.jobs import SolicitarIngestao, SolicitarInventario
from rag_fabrica.cli import worker
from rag_fabrica.dominio import StatusJob
from tests import fakes


def _ingerir(arquivos):
    return Ingerir(
        fakes.ColetorFalso(arquivos, sha="abc123"),
        fakes.EmbedderFalso(),
        fakes.IndiceFalso(),
        fakes.CatalogoFalso(),
        fakes.RelogioFalso(),
        **fakes.sem_a3(),
    )


def _servicos(arquivos, fila=None, levantar=None):
    ingerir = _ingerir(arquivos)
    fila = fila or fakes.FilaFalsa()

    def falha(org):
        raise RuntimeError("GitHub respondeu 401 ao consultar repositories")

    catalogo = fakes.CatalogoFalso()
    executar = ExecutarProximoJob(
        fila, fakes.RelogioFalso(), levantar or falha, ingerir, catalogo,
        RemoverRepositorio(fakes.IndiceFalso(), catalogo),
    )
    return composicao.ServicosWorker(ingerir=ingerir, executar=executar)


def test_ingerir_imprime_sha_collection_e_contagem(monkeypatch, capsys):
    monkeypatch.setattr(worker, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(worker, "montar_worker", lambda _: _servicos({"README.md": "# Oi", "a.py": "x = 1"}))
    assert worker.main(["ingerir", "fabrica-ifc/portal"]) == 0
    saida = capsys.readouterr().out
    assert "fabrica-ifc/portal" in saida and "abc123" in saida
    assert "codigo: 1" in saida and "documentacao: 1" in saida
    assert "segredos mascarados: 0" in saida


def test_ingerir_com_reprocessar_le_so_a_camada_bruta(monkeypatch, capsys):
    servicos = _servicos({"a.py": "x = 1"})
    monkeypatch.setattr(worker, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(worker, "montar_worker", lambda _: servicos)
    assert worker.main(["ingerir", "fabrica-ifc/portal", "--reprocessar"]) == 0
    assert servicos.ingerir._coletor.atualizacoes == [False]
    assert "reprocessado da camada bruta" in capsys.readouterr().out


def test_falha_sai_com_codigo_1_e_mensagem(monkeypatch, capsys):
    monkeypatch.setattr(worker, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(worker, "montar_worker", lambda _: _servicos({"uv.lock": "x"}))
    assert worker.main(["ingerir", "fabrica-ifc/portal"]) == 1
    assert "nenhum ativo ingerível" in capsys.readouterr().err


def test_nome_invalido_sai_com_codigo_1(monkeypatch, capsys):
    monkeypatch.setattr(worker, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(worker, "montar_worker", lambda _: _servicos({}))
    assert worker.main(["ingerir", "portal"]) == 1
    assert "owner/nome" in capsys.readouterr().err


def test_executar_consome_a_fila_e_para_quando_vazia(monkeypatch, capsys):
    fila = fakes.FilaFalsa()
    admin = composicao.usuario_local()
    SolicitarIngestao(fila, fakes.RelogioFalso(), fakes.CatalogoFalso())(admin, [fakes.REPO])
    SolicitarInventario(fila, fakes.RelogioFalso(), "fabrica-ifc")(admin)
    monkeypatch.setattr(worker, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(worker, "montar_worker", lambda _: _servicos({"a.py": "x = 1"}, fila))
    assert worker.main(["executar", "--uma-vez"]) == 0
    assert [j.status for j in fila.listar(10)] == [StatusJob.ERRO, StatusJob.CONCLUIDO]
    saida = capsys.readouterr()
    assert "job 1 (ingestao) concluido" in saida.out
    assert "job 2 (inventario) erro: GitHub respondeu 401" in saida.err


def test_executar_recupera_jobs_interrompidos(monkeypatch, capsys):
    fila = fakes.FilaFalsa()
    SolicitarIngestao(fila, fakes.RelogioFalso(), fakes.CatalogoFalso())(composicao.usuario_local(), [fakes.REPO])
    fila.proximo(fakes.RelogioFalso().agora())
    monkeypatch.setattr(worker, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(worker, "montar_worker", lambda _: _servicos({}, fila))
    assert worker.main(["executar", "--uma-vez"]) == 0
    assert fila.jobs[1].status is StatusJob.ERRO
    assert "1 job interrompido" in capsys.readouterr().out


def test_ingerir_imprime_ramos_blobs_e_textos(monkeypatch, capsys):
    monkeypatch.setattr(worker, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(worker, "montar_worker", lambda _: _servicos({"README.md": "# Oi", "a.py": "x = 1"}))
    assert worker.main(["ingerir", "fabrica-ifc/portal"]) == 0
    saida = capsys.readouterr().out
    assert "blobs distintos: 2" in saida and "chunks: 2" in saida and "textos embeddados: 2" in saida
    assert "codigo: 1 chunks, 1 ativos, 1 arquivos" in saida


def test_estimar_conta_sem_embeddar_nem_gravar(monkeypatch, capsys):
    servicos = _servicos({"README.md": "# Oi", "a.py": "x = 1"})
    monkeypatch.setattr(worker, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(worker, "montar_worker", lambda _: servicos)
    assert worker.main(["ingerir", "fabrica-ifc/portal", "--estimar", "--reprocessar"]) == 0
    saida = capsys.readouterr().out
    assert "estimativa" in saida and "textos a embeddar: 2" in saida
    assert servicos.ingerir._embedder.lotes == [] and servicos.ingerir._indice.colecoes == {}
    assert servicos.ingerir._coletor.atualizacoes == [False]


def test_ingerir_imprime_o_progresso_no_stderr(monkeypatch, capsys):
    """SPEC-029: cada etapa e cada lote no stderr; o resumo segue sozinho no stdout."""
    monkeypatch.setattr(worker, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(worker, "montar_worker", lambda _: _servicos({"README.md": "# Oi", "a.py": "x = 1"}))
    assert worker.main(["ingerir", "fabrica-ifc/portal"]) == 0
    capturado = capsys.readouterr()
    linhas = capturado.err.splitlines()
    assert linhas[0] == "[progresso] issues e PRs"
    assert "[progresso] embedding 0/2 textos · 0 ramos" in linhas
    assert "[progresso] embedding 2/2 textos · 0 ramos" in linhas
    assert linhas[-1] == "[progresso] gravando no índice 2/2 textos · 0 ramos"
    assert "[progresso]" not in capturado.out
