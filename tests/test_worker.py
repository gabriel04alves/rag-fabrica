from dataclasses import replace
from datetime import timedelta

from rag_fabrica import composicao
from rag_fabrica.aplicacao.gestao.sincronizacao import AgendarSincronizacao
from rag_fabrica.aplicacao.ingestao.execucao import ExecutarProximoJob
from rag_fabrica.aplicacao.ingestao.remocao import RemoverRepositorio
from rag_fabrica.aplicacao.ingestao.ingerir import Ingerir
from rag_fabrica.aplicacao.gestao.jobs import SolicitarIngestao, SolicitarInventario
from rag_fabrica.aplicacao.ingestao.reindexacao import ReindexarTudo
from rag_fabrica.cli import worker
from rag_fabrica.dominio import AgendaSincronizacao, Papel, Repositorio, StatusJob, Usuario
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


def _servicos(arquivos, fila=None, levantar=None, documentos=None, embedder=None):
    ingerir = _ingerir(arquivos)
    fila = fila or fakes.FilaFalsa()

    def falha(org):
        raise RuntimeError("GitHub respondeu 401 ao consultar repositories")

    catalogo = fakes.CatalogoFalso()
    executar = ExecutarProximoJob(
        fila, fakes.RelogioFalso(), levantar or falha, ingerir, catalogo,
        RemoverRepositorio(fakes.IndiceFalso(), catalogo),
    )
    documentos = documentos or fakes.DocumentosFalsos()

    def indexar(documento_id):
        raise ValueError(f"Documento {documento_id} sem partes na camada bruta")

    reindexar = ReindexarTudo(ingerir, indexar, ingerir._catalogo, documentos, embedder or fakes.EmbedderFalso())
    return composicao.ServicosWorker(ingerir=ingerir, executar=executar, reindexar=reindexar)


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
    # Sem ramos conhecidos, a regra do ADR-0027 não poupa nada.
    assert "ramos no índice: 0 de 0" in saida and "a regra de ramos poupa 0 de 2 textos" in saida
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


def test_reindexar_refaz_os_repositorios_e_resume(monkeypatch, capsys):
    servicos = _servicos({"README.md": "# Oi"})
    servicos.ingerir(fakes.REPO)
    monkeypatch.setattr(worker, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(worker, "montar_worker", lambda _: servicos)
    assert worker.main(["reindexar"]) == 0
    saida = capsys.readouterr()
    assert f"reindexado: {fakes.REPO.nome_completo}" in saida.out
    assert "1 repositórios, 0 documentos, 0 falhas" in saida.out
    assert "[progresso]" in saida.err


def test_reindexar_com_falha_sai_com_codigo_1_e_diz_o_item(monkeypatch, capsys):
    from datetime import UTC, datetime

    from rag_fabrica.dominio import ClasseAtivo, Documento, FormatoDocumento

    documentos = fakes.DocumentosFalsos()
    documentos.documentos[7] = Documento(
        7, "Guia.md", FormatoDocumento.MARKDOWN, ClasseAtivo.DOCUMENTACAO, "h", 1, datetime(2026, 10, 1, tzinfo=UTC)
    )
    monkeypatch.setattr(worker, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(worker, "montar_worker", lambda _: _servicos({}, documentos=documentos))
    assert worker.main(["reindexar"]) == 1
    assert "falha: documento 7: Documento 7 sem partes" in capsys.readouterr().err


def test_reindexar_sem_modelo_falha_com_a_mensagem(monkeypatch, capsys):
    class SemModelo(fakes.EmbedderFalso):
        def embeddar_consulta(self, texto):
            raise RuntimeError("Não foi possível carregar o modelo de embedding m (abc1234): sem rede")

    monkeypatch.setattr(worker, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(worker, "montar_worker", lambda _: _servicos({}, embedder=SemModelo()))
    assert worker.main(["reindexar"]) == 1
    assert "Falha ao reindexar: Não foi possível carregar o modelo" in capsys.readouterr().err


def _com_agenda(arquivos, fila, agenda):
    servicos = _servicos(arquivos, fila)
    catalogo = servicos.ingerir._catalogo
    return composicao.ServicosWorker(
        ingerir=servicos.ingerir,
        executar=servicos.executar,
        reindexar=servicos.reindexar,
        agendar=AgendarSincronizacao(agenda, catalogo, fila, fakes.RelogioFalso()),
    )


def test_executar_enfileira_a_sincronizacao_quando_a_agenda_vence_e_a_executa(monkeypatch, capsys):
    fila = fakes.FilaFalsa()
    agora = fakes.RelogioFalso().agora()
    agenda = fakes.AgendaFalsa(AgendaSincronizacao(ativa=True, intervalo_horas=1, ultima_em=agora - timedelta(hours=2)))
    servicos = _com_agenda({"a.py": "x = 1"}, fila, agenda)
    servicos.ingerir(fakes.REPO)  # a collection já existe: a sincronização é incremental
    monkeypatch.setattr(worker, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(worker, "montar_worker", lambda _: servicos)

    assert worker.main(["executar", "--uma-vez"]) == 0

    [job] = fila.listar(10)
    assert (job.solicitado_por, job.status) == ("agenda", StatusJob.CONCLUIDO)
    assert job.resultado["incremental"] is True and job.resultado["sem_mudancas"] is True
    assert agenda.obter().ultima_em == agora
    assert "agenda: 1 sincronizações enfileiradas" in capsys.readouterr().out


def test_executar_com_agenda_desligada_nao_enfileira(monkeypatch):
    fila = fakes.FilaFalsa()
    servicos = _com_agenda({"a.py": "x = 1"}, fila, fakes.AgendaFalsa())
    servicos.ingerir(fakes.REPO)
    monkeypatch.setattr(worker, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(worker, "montar_worker", lambda _: servicos)
    assert worker.main(["executar", "--uma-vez"]) == 0
    assert fila.listar(10) == []


def test_falha_da_agenda_nao_derruba_o_worker(monkeypatch, capsys):
    fila = fakes.FilaFalsa()
    servicos = _com_agenda({"a.py": "x = 1"}, fila, fakes.AgendaFalsa())

    def quebra():
        raise RuntimeError("banco travado")

    servicos = replace(servicos, agendar=quebra)
    monkeypatch.setattr(worker, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(worker, "montar_worker", lambda _: servicos)
    assert worker.main(["executar", "--uma-vez"]) == 0
    assert "agenda de sincronização falhou: banco travado" in capsys.readouterr().err


def _executar_com_memoria(leituras, maximo):
    """Um worker cujo leitor de RAM devolve `leituras` em ordem; o último valor se repete."""
    fila = fakes.FilaFalsa()
    ingerir = _ingerir({f"a{i}.py": f"x = {i}\n" * 30 for i in range(5)})
    catalogo = fakes.CatalogoFalso()
    valores = iter(leituras)
    ultimo = [leituras[0]]

    def memoria():
        ultimo[0] = next(valores, ultimo[0])
        return ultimo[0]

    executar = ExecutarProximoJob(
        fila, fakes.RelogioFalso(), lambda org: {}, ingerir, catalogo,
        RemoverRepositorio(fakes.IndiceFalso(), catalogo),
        memoria_mb=memoria, memoria_maxima_mb=maximo,
    )
    SolicitarIngestao(fila, fakes.RelogioFalso(), catalogo)(Usuario("admin", Papel.ADMIN), [fakes.REPO])
    return executar()


def test_progresso_do_job_carrega_a_memoria_do_worker():
    job = _executar_com_memoria([1200], maximo=None)
    assert job.status is StatusJob.CONCLUIDO
    assert job.progresso.memoria_mb == 1200


def test_job_para_com_erro_legivel_acima_do_teto_de_memoria():
    job = _executar_com_memoria([1200, 4800], maximo=4000)
    assert job.status is StatusJob.ERRO
    assert "4800 MB" in job.erro and "4000 MB" in job.erro
    assert "RAG_WORKER_MEMORIA_MAX_MB" in job.erro
    assert job.progresso.memoria_mb == 4800  # a página mostra o pico que parou o job


def test_progresso_do_job_carrega_a_cpu_as_threads_e_os_nucleos_do_worker():
    """O painel compara o uso de CPU com as threads e os núcleos (SPEC-054)."""
    fila = fakes.FilaFalsa()
    catalogo = fakes.CatalogoFalso()
    executar = ExecutarProximoJob(
        fila, fakes.RelogioFalso(), lambda org: {}, _ingerir({"a.py": "x = 1\n" * 30}), catalogo,
        RemoverRepositorio(fakes.IndiceFalso(), catalogo),
        cpu_pct=lambda: 195, threads=2, nucleos=8,
    )
    SolicitarIngestao(fila, fakes.RelogioFalso(), catalogo)(Usuario("admin", Papel.ADMIN), [fakes.REPO])
    progresso = executar().progresso
    assert (progresso.cpu_pct, progresso.threads, progresso.nucleos) == (195, 2, 8)


def test_sem_teto_a_memoria_so_e_registrada():
    job = _executar_com_memoria([9000], maximo=None)
    assert job.status is StatusJob.CONCLUIDO


def test_fila_cheia_pula_os_pedidos_em_excesso_sem_falhar():
    catalogo = fakes.CatalogoFalso()
    fila = fakes.FilaFalsa(limite_ativos=1)
    outro = Repositorio("fabrica-ifc", "portal-back")
    jobs = SolicitarIngestao(fila, fakes.RelogioFalso(), catalogo)(Usuario("admin", Papel.ADMIN), [fakes.REPO, outro])
    assert [j.parametros["repositorio"] for j in jobs] == [fakes.REPO.nome_completo]


def test_agenda_com_fila_cheia_registra_os_pulados():
    from rag_fabrica.aplicacao.gestao.sincronizacao import SincronizarAgora

    catalogo = fakes.CatalogoFalso()
    for repo in (fakes.REPO, Repositorio("fabrica-ifc", "portal-back")):
        catalogo.registrar_repositorio(_indexado_falso(repo))
    fila = fakes.FilaFalsa(limite_ativos=1)
    resultado = SincronizarAgora(catalogo, fila, fakes.RelogioFalso())(Usuario("admin", Papel.ADMIN))
    assert len(resultado.jobs) == 1 and len(resultado.pulados) == 1


def _indexado_falso(repo):
    from rag_fabrica.dominio import RepositorioIndexado

    return RepositorioIndexado(repo, "a" * 40, f"col-{repo.nome}", {}, fakes.RelogioFalso().agora(), [])
