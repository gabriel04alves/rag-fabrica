"""Admin › Repositórios com AppTest e serviços falsos (SPEC-005, RF02)."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from rag_fabrica import composicao
from rag_fabrica.app.formatters import tabela_da_organizacao, tabela_ramos, tabela_repositorios
from rag_fabrica.dominio import (
    ClasseAtivo,
    ClasseRamo,
    EstadoRepositorio,
    EtapaIngestao,
    Job,
    Papel,
    ProgressoIngestao,
    Ramo,
    Repositorio,
    RepositorioIndexado,
    StatusJob,
    TipoJob,
    Usuario,
)
from tests import fakes
from tests.app.servicos import servicos_falsos
from tests.app.test_admin import _linha

APP = str(Path(__file__).resolve().parents[2] / "src" / "rag_fabrica" / "app" / "main.py")
PAGINA = "app_pages/repositorios.py"
FRONT = Repositorio("fabrica-ifc", "portal-front")
INSTANTE = datetime(2026, 10, 18, 12, 0, tzinfo=UTC)
RAMOS = [
    Ramo("main", INSTANTE, True, "a" * 40),
    Ramo("dev", INSTANTE, False, "b" * 40),
]


def _indexado(repo=fakes.REPO):
    return RepositorioIndexado(
        repo, "a" * 40, f"col-{repo.nome}",
        {ClasseAtivo.CODIGO: 5, ClasseAtivo.RACIOCINIO: 2}, INSTANTE, list(RAMOS),
    )


@pytest.fixture
def estado():
    catalogo, fila = fakes.CatalogoFalso(), fakes.FilaFalsa()
    catalogo.registrar_repositorio(_indexado())
    return catalogo, fila


@pytest.fixture
def app(monkeypatch):
    def iniciar(servicos):
        st.cache_resource.clear()
        monkeypatch.setattr(composicao, "carregar_configuracao", lambda: None)
        monkeypatch.setattr(composicao, "montar_app", lambda _: servicos)
        at = AppTest.from_file(APP, default_timeout=10).run()
        return at.switch_page(PAGINA).run()

    return iniciar


def _organizacao(at):
    """A tabela da organização: a que tem a coluna Situação."""
    return next(d.value for d in at.dataframe if "Situação" in d.value.columns)


def _tela(at) -> str:
    return " ".join(str(d.value.to_dict()) for d in at.dataframe)


def test_mostra_pontas_contagem_e_erro(app, estado):
    catalogo, fila = estado
    job = fila.enfileirar(TipoJob.REMOCAO, {"repositorio": FRONT.nome_completo}, "admin-local", INSTANTE)
    fila.falhar(job.id, "collection travada", INSTANTE)
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    assert not at.exception
    tabela = _organizacao(at)
    assert list(tabela["Repositório"]) == ["fabrica-ifc/portal", "fabrica-ifc/portal-front"]
    assert tabela.iloc[0]["Chunks por classe"] == "Código: 5 · Raciocínio: 2"
    assert tabela.iloc[0]["Ramos"] == "2"  # a coluna tem vazio: vira texto, com "—" (SPEC-030)
    assert tabela.iloc[1]["Ramos"] == "—"
    assert tabela.iloc[1]["Erro"] == "collection travada"
    ramos = at.dataframe[0].value  # o cartão do selecionado vem antes da tabela
    assert list(ramos["Ramo"]) == ["main", "dev"]
    assert list(ramos["SHA da ponta"]) == ["a" * 40, "b" * 40]


def test_sincronizar_e_reindexar_gravam_jobs(app, estado):
    catalogo, fila = estado
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    # Sincronizar é a ação principal do cartão (SPEC-030, R6).
    reingerir = at.button(key="sincronizar")
    assert (reingerir.label, reingerir.proto.type) == ("Sincronizar", "primary")
    reingerir.click().run()
    assert not at.exception
    [job] = fila.listar(10)
    assert job.parametros == {"repositorio": "fabrica-ifc/portal", "reprocessar": False}

    fila.concluir(job.id, {}, INSTANTE)  # o worker terminou
    at.run()
    at.button(key="reindexar").click().run()
    assert fila.listar(1)[0].parametros == {"repositorio": "fabrica-ifc/portal", "reprocessar": True}


def test_segundo_pedido_mostra_aviso(app, estado):
    catalogo, fila = estado
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    at.button(key="sincronizar").click().run()
    assert at.button(key="sincronizar").disabled  # ocupado
    at.checkbox(key="confirmar-repositorio").check().run()
    at.button(key="remover-repositorio").click().run()
    assert not at.exception
    assert len(fila.listar(10)) == 1
    assert any("já tem o job" in w.value for w in at.warning)


def test_pausar_e_retomar(app, estado):
    catalogo, fila = estado
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    at.button(key="pausar").click().run()
    assert catalogo.pausados() == {fakes.REPO}
    assert at.button(key="pausar").label == "Retomar"
    assert at.button(key="sincronizar").disabled and at.button(key="reindexar").disabled
    assert "pausado" in _organizacao(at).iloc[0]["Situação"]

    at.button(key="pausar").click().run()
    assert catalogo.pausados() == set()
    assert at.button(key="pausar").label == "Pausar"


def test_remover_pede_confirmacao(app, estado):
    catalogo, fila = estado
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    assert at.button(key="remover-repositorio").disabled
    at.checkbox(key="confirmar-repositorio").check().run()
    at.button(key="remover-repositorio").click().run()
    assert not at.exception
    [job] = fila.listar(10)
    assert (job.tipo, job.parametros) == (TipoJob.REMOCAO, {"repositorio": "fabrica-ifc/portal"})
    assert not at.checkbox(key="confirmar-repositorio").value


def test_sem_nada_levantado_orienta_atualizar_o_inventario(app):
    at = app(servicos_falsos())
    assert not at.exception
    assert at.info[0].proto.title == "Nada levantado"
    assert "Atualizar inventário" in at.info[0].value and "rag-worker executar" in at.info[0].value


def test_usuario_sem_papel_nao_ve_a_pagina(monkeypatch):
    st.cache_resource.clear()
    servicos = servicos_falsos(papel=Papel.USUARIO)
    monkeypatch.setattr(composicao, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(composicao, "montar_app", lambda _: servicos)
    at = AppTest.from_file(APP, default_timeout=10).run()
    with pytest.raises(ValueError):
        at.switch_page(PAGINA)


def test_tabela_de_repositorios_descreve_situacao_e_ultimo_job():
    job = Job(7, TipoJob.INGESTAO, {"repositorio": "fabrica-ifc/portal", "reprocessar": True},
              StatusJob.EXECUTANDO, "admin-local", INSTANTE)
    [linha] = tabela_repositorios([EstadoRepositorio(fakes.REPO, _indexado(), True, job)])
    assert linha["Situação"] == "pausado, executando"
    assert linha["Último job"] == "reindexar (executando)"
    assert linha["Ponta do ramo padrão"] == "main@aaaaaaa"
    assert linha["Ingerido em"] == INSTANTE
    [nao_indexado] = tabela_repositorios([EstadoRepositorio(FRONT)])
    assert (nao_indexado["Situação"], nao_indexado["Ramos"], nao_indexado["Último job"]) == ("fora do índice", None, "")


def test_tabela_de_ramos():
    assert tabela_ramos(RAMOS)[0] == {
        "Ramo": "main", "Padrão": True, "Classe": "", "No índice": True, "SHA da ponta": "a" * 40,
        "Último commit": INSTANTE,
    }


# SPEC-043: a classe de cada ramo e se ele entrou no índice (ADR-0027).
CLASSIFICADOS = [
    Ramo("main", INSTANTE, True, "a" * 40, ClasseRamo.PRINCIPAL),
    Ramo("Dev", INSTANTE, False, "b" * 40, ClasseRamo.INTEGRACAO),
    Ramo("feature/velha", INSTANTE, False, "c" * 40, ClasseRamo.EM_ANDAMENTO, no_indice=False),
]


def test_tabela_de_ramos_traz_a_classe_e_se_esta_no_indice():
    linhas = tabela_ramos(CLASSIFICADOS)
    assert [(linha["Classe"], linha["No índice"]) for linha in linhas] == [
        ("principal", True), ("integração", True), ("em andamento", False),
    ]


def test_pagina_mostra_quantos_ramos_ficaram_no_indice(app):
    from dataclasses import replace

    catalogo, fila = fakes.CatalogoFalso(), fakes.FilaFalsa()
    catalogo.registrar_repositorio(replace(_indexado(), ramos=CLASSIFICADOS))
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    assert at.main.expander[0].label == "Ramos (3, 2 no índice)"
    tabela = at.main.expander[0].dataframe[0].value
    assert list(tabela["Classe"]) == ["principal", "integração", "em andamento"]
    assert list(tabela["No índice"]) == [True, True, False]


# SPEC-029: progresso do job na página.

PROGRESSO = ProgressoIngestao(EtapaIngestao.EMBEDDING, ramos=2, textos_embeddados=300, textos_total=1200)


def _ingestao_em_execucao(fila):
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": fakes.REPO.nome_completo}, "admin-local", INSTANTE)
    job = fila.proximo(INSTANTE)
    fila.registrar_progresso(job.id, PROGRESSO, INSTANTE)
    return job


def test_job_em_execucao_mostra_barra_e_progresso(app, estado):
    catalogo, fila = estado
    _ingestao_em_execucao(fila)
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    assert not at.exception
    assert _organizacao(at).iloc[0]["Progresso"] == "embedding 300/1.200 textos · 2 ramos"
    barras = at.get("progress")
    assert len(barras) == 1
    assert barras[0].proto.value == 25
    # 12 h UTC são 9 h em São Paulo, qualquer que seja o fuso da máquina que roda o teste.
    assert barras[0].proto.text == "fabrica-ifc/portal: embedding 300/1.200 textos · 2 ramos (atualizado às 09:00:00)"


def test_job_que_falhou_mantem_progresso_e_erro_sem_barra(app, estado):
    """RNF02: o admin vê até onde o job foi e por que parou."""
    catalogo, fila = estado
    job = _ingestao_em_execucao(fila)
    fila.falhar(job.id, "429: cota diária esgotada", INSTANTE)
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    linha = _organizacao(at).iloc[0]
    assert linha["Progresso"] == "embedding 300/1.200 textos · 2 ramos"
    assert linha["Erro"] == "Cota da API esgotada (429): o pedido volta a funcionar quando a cota renovar."
    assert len(at.get("progress")) == 0


def test_tabela_sem_progresso_fica_vazia():
    estado = EstadoRepositorio(fakes.REPO, _indexado())
    assert tabela_repositorios([estado])[0]["Progresso"] == ""


# SPEC-030: cartão do repositório com o motivo do bloqueio, as ações e os ramos recolhidos.


def test_motivo_do_bloqueio_aparece_no_cartao(app, estado):
    catalogo, fila = estado
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    at.button(key="pausar").click().run()
    assert any("Retome para pedir de novo" in c.value for c in at.caption)
    at.button(key="pausar").click().run()
    at.button(key="sincronizar").click().run()
    assert any("Há um pedido em andamento (sincronizar, pendente)" in c.value for c in at.caption)


def test_ramos_ficam_recolhidos_e_a_remocao_no_fim(app, estado):
    catalogo, fila = estado
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    assert [e.label for e in at.main.expander] == ["Ramos (2)", "Remover repositório"]
    assert at.subheader[0].value == "fabrica-ifc/portal"



# SPEC-030, R6: o inventário da organização na mesma página, numa tabela só.


@pytest.fixture
def organizacao(estado):
    catalogo, fila = estado
    catalogo.salvar_inventario([_linha(fakes.REPO), _linha(FRONT, erro="repositório vazio")])
    return catalogo, fila


def test_tabela_une_o_inventario_e_o_indice(app, organizacao):
    catalogo, fila = organizacao
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    assert not at.exception
    tabela = _organizacao(at)
    assert list(tabela["Repositório"]) == ["fabrica-ifc/portal", "fabrica-ifc/portal-front"]
    assert list(tabela["Situação"]) == ["ativo", "fora do índice"]
    assert tabela.iloc[0]["Linhas de código"] == 340
    assert tabela.iloc[0]["Chunks por classe"] == "Código: 5 · Raciocínio: 2"
    assert tabela.iloc[1]["Erro"] == "repositório vazio"
    # As métricas do levantamento ficam no CSV.
    assert "Semestres (commits/contribuidores)" not in tabela.columns


def test_indice_vem_antes_e_o_resto_por_nome():
    outro = Repositorio("fabrica-ifc", "aaa")
    linhas = tabela_da_organizacao(
        [_linha(outro), _linha(fakes.REPO)], [EstadoRepositorio(fakes.REPO, _indexado())]
    )
    assert [l["Repositório"] for l in linhas] == ["fabrica-ifc/portal", "fabrica-ifc/aaa"]
    assert linhas[1]["Ramos"] is None and linhas[1]["Situação"] == "disponível para ingerir"


def test_atualizar_inventario_e_csvs_ficam_no_topo(app, organizacao):
    catalogo, fila = organizacao
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    rotulos = [b.label for b in at.get("download_button")]
    assert "Baixar CSV" in rotulos and "Baixar CSV dos ramos" in rotulos
    at.button(key="atualizar").click().run()
    [job] = fila.listar(10)
    assert (job.tipo, job.parametros) == (TipoJob.INVENTARIO, {"org": "fabrica-ifc"})


LIVRE = Repositorio("fabrica-ifc", "livre")


def test_sem_lista_de_selecao_duplicada_e_disponiveis_em_destaque(app, organizacao):
    catalogo, fila = organizacao
    catalogo.salvar_inventario([_linha(fakes.REPO), _linha(FRONT, erro="repositório vazio"), _linha(LIVRE)])
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    assert not at.exception
    assert len(at.multiselect) == 0  # o seletor "Repositório" basta
    tabela = _organizacao(at)
    assert list(tabela["Situação"]) == ["ativo", "disponível para ingerir", "fora do índice"]


def test_ingerir_pelo_cartao(app, organizacao):
    catalogo, fila = organizacao
    catalogo.salvar_inventario([_linha(fakes.REPO), _linha(LIVRE)])
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    at.selectbox(key="repositorio").set_value("fabrica-ifc/livre").run()
    at.button(key="ingerir-um").click().run()
    assert not at.exception
    assert [(j.tipo, j.parametros) for j in fila.listar(10)] == [
        (TipoJob.INGESTAO, {"repositorio": "fabrica-ifc/livre"})
    ]


def test_cartao_de_repositorio_fora_do_indice_oferece_ingerir(app, estado):
    catalogo, fila = estado
    catalogo.salvar_inventario([_linha(fakes.REPO), _linha(FRONT)])
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    at.selectbox(key="repositorio").set_value("fabrica-ifc/portal-front").run()
    assert not at.exception
    ingerir = at.button(key="ingerir-um")
    assert (ingerir.label, ingerir.proto.type) == ("Ingerir", "primary")
    assert not [e for e in at.main.expander if e.label.startswith("Remover")]
    ingerir.click().run()
    assert [(j.tipo, j.parametros) for j in fila.listar(10)] == [
        (TipoJob.INGESTAO, {"repositorio": "fabrica-ifc/portal-front"})
    ]


def test_repositorio_com_erro_no_levantamento_nao_se_ingere(app, organizacao):
    catalogo, fila = organizacao
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    at.selectbox(key="repositorio").set_value("fabrica-ifc/portal-front").run()
    assert at.button(key="ingerir-um").disabled
    assert any("repositório vazio" in c.value for c in at.caption)


def test_pedidos_ao_worker_no_fim_sem_token(app, organizacao):
    catalogo, fila = organizacao
    job = fila.enfileirar(TipoJob.INVENTARIO, {"org": "fabrica-ifc"}, "admin-local", INSTANTE)
    fila.falhar(job.id, "GitHub respondeu 401 ao consultar repositories", INSTANTE)
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    assert at.subheader[-1].value == "Pedidos ao worker"
    tela = _tela(at)
    assert "GitHub respondeu 401" in tela and "ghp_" not in tela


# SPEC-049: painel de ingestão ao vivo no topo da página.


def _textos(elementos) -> str:
    return " ".join(str(e.value) for e in elementos)


def test_painel_mostra_fila_vazia_e_limites(app, estado):
    catalogo, fila = estado
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    assert not at.exception
    metricas = {m.label: m.value for m in at.metric}
    assert metricas == {"No índice": "1", "Em execução": "0 de 1", "Na fila": "0 de 60", "RAM do worker": "—",
        "CPU do worker": "—",
    }


def test_painel_mostra_job_em_execucao_com_ram_e_tempo(app, estado):
    catalogo, fila = estado
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": fakes.REPO.nome_completo}, "admin-local", INSTANTE)
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": FRONT.nome_completo}, "admin-local", INSTANTE)
    job = fila.proximo(INSTANTE)
    fila.registrar_progresso(job.id, replace(PROGRESSO, memoria_mb=2100), INSTANTE)
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    metricas = {m.label: m.value for m in at.metric}
    assert metricas == {
        "No índice": "1", "Em execução": "1 de 1", "Na fila": "1 de 60", "RAM do worker": "2.100 MB",
        "CPU do worker": "—",
    }
    assert "RAM 2.100 MB" in _textos(at.caption)
    assert len(at.get("progress")) == 1


def test_painel_mostra_a_cpu_do_worker_contra_as_threads(app, estado):
    """SPEC-054: a CPU ao lado da RAM diz se o gargalo é o número de threads."""
    catalogo, fila = estado
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": fakes.REPO.nome_completo}, "admin-local", INSTANTE)
    job = fila.proximo(INSTANTE)
    fila.registrar_progresso(job.id, replace(PROGRESSO, cpu_pct=195, threads=2, nucleos=8), INSTANTE)
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    metricas = {m.label: m.value for m in at.metric}
    assert metricas["CPU do worker"] == "195% de 200%"
    assert "CPU 195%" in _textos(at.caption)
    # Usa as 2 threads inteiras e há 8 núcleos: a página diz que subir as threads acelera.
    assert "RAG_EMBEDDER_THREADS" in _textos(at.caption)


def test_cpu_abaixo_das_threads_nao_sugere_subir(app, estado):
    catalogo, fila = estado
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": fakes.REPO.nome_completo}, "admin-local", INSTANTE)
    job = fila.proximo(INSTANTE)
    fila.registrar_progresso(job.id, replace(PROGRESSO, cpu_pct=60, threads=4, nucleos=8), INSTANTE)
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    assert {m.label: m.value for m in at.metric}["CPU do worker"] == "60% de 400%"
    assert "RAG_EMBEDDER_THREADS" not in _textos(at.caption)


def test_horarios_do_painel_no_fuso_de_sao_paulo(app, estado, servidor_em_utc):
    """O servidor roda em UTC; o progresso e as falhas aparecem no horário de São Paulo (12 h UTC são 9 h)."""
    catalogo, fila = estado
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": fakes.REPO.nome_completo}, "admin-local", INSTANTE)
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": FRONT.nome_completo}, "admin-local", INSTANTE)
    falhou = fila.proximo(INSTANTE)
    fila.falhar(falhou.id, "quebrou", INSTANTE)
    atual = fila.proximo(INSTANTE)
    fila.registrar_progresso(atual.id, PROGRESSO, INSTANTE)
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    assert "atualizado às 09:00:00" in at.get("progress")[0].proto.text
    assert f"job {falhou.id}" in _textos(at.caption) and "18/10 09:00" in _textos(at.caption)


def test_ram_perto_do_teto_avisa(app, estado):
    catalogo, fila = estado
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": fakes.REPO.nome_completo}, "admin-local", INSTANTE)
    job = fila.proximo(INSTANTE)
    fila.registrar_progresso(job.id, replace(PROGRESSO, memoria_mb=4000), INSTANTE)  # 89% do teto de 4500
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    assert any("teto" in w.value for w in at.warning)


def test_job_sem_sinal_vira_alerta_com_o_que_fazer(app, estado):
    catalogo, fila = estado
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": fakes.REPO.nome_completo}, "admin-local", INSTANTE)
    job = fila.proximo(INSTANTE - timedelta(minutes=30))
    fila.registrar_progresso(job.id, PROGRESSO, INSTANTE - timedelta(minutes=12))
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    [alerta] = [e for e in at.error if e.proto.title == "Sem sinal do worker"]
    assert "12 min" in alerta.value and "memória" in alerta.value


def test_falha_por_memoria_aparece_inteira_no_painel(app, estado):
    catalogo, fila = estado
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": fakes.REPO.nome_completo}, "admin-local", INSTANTE)
    job = fila.proximo(INSTANTE)
    mensagem = "O worker usou 4800 MB de memória, acima do teto de 4000 MB (RAG_WORKER_MEMORIA_MAX_MB)."
    fila.falhar(job.id, mensagem, INSTANTE)
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    assert any(e.value == mensagem and e.proto.title == fakes.REPO.nome_completo for e in at.error)
    assert len(at.get("progress")) == 0


def test_inventario_com_fila_cheia_avisa_em_vez_de_quebrar(app, estado, monkeypatch):
    catalogo, _ = estado
    fila = fakes.FilaFalsa(limite_ativos=1)
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": fakes.REPO.nome_completo}, "admin-local", INSTANTE)
    at = app(servicos_falsos(catalogo=catalogo, fila=fila, org="fabrica-ifc"))
    at.button(key="atualizar").click().run()
    assert not at.exception
    assert any("fila" in w.value for w in at.warning)


def test_painel_ocioso_diz_que_o_worker_esta_livre(app, estado):
    catalogo, fila = estado
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    assert "Worker ocioso" in _textos(at.caption)


def test_fila_quase_cheia_avisa(app, estado):
    catalogo, _ = estado
    fila = fakes.FilaFalsa(max_executando=1)
    for i in range(52):  # 52 de 60 é mais que 85%
        fila.enfileirar(TipoJob.INGESTAO, {"repositorio": f"o/r{i}"}, "admin-local", INSTANTE)
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    assert any(w.proto.title == "Fila quase cheia" for w in at.warning)


def test_falha_antiga_fica_recolhida_e_a_recente_aberta(app, estado):
    catalogo, fila = estado
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": fakes.REPO.nome_completo}, "admin-local", INSTANTE)
    job = fila.proximo(INSTANTE)
    fila.falhar(job.id, "boom", INSTANTE)  # 2026-10-18, muito antes de agora
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    [falhas] = [e for e in at.expander if e.label.startswith("Falhas recentes")]
    assert falhas.proto.expanded is False
