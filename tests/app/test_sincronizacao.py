"""Admin › Sincronização com AppTest: agenda, "Sincronizar agora" e histórico (SPEC-015)."""

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from rag_fabrica import composicao
from rag_fabrica.dominio import (
    AgendaSincronizacao,
    ClasseAtivo,
    Papel,
    Ramo,
    Repositorio,
    RepositorioIndexado,
    TipoJob,
)
from tests import fakes
from tests.app.servicos import servicos_falsos

APP = str(Path(__file__).resolve().parents[2] / "src" / "rag_fabrica" / "app" / "main.py")
PAGINA = "app_pages/sincronizacao.py"
INSTANTE = datetime(2026, 10, 30, 12, 0, tzinfo=UTC)
FRONT = Repositorio("fabrica-ifc", "portal-front")


def _indexado(repo):
    return RepositorioIndexado(
        repo, "abc", f"col-{repo.nome}", {ClasseAtivo.CODIGO: 5}, INSTANTE, [Ramo("main", INSTANTE, True, "abc")]
    )


@pytest.fixture
def estado():
    catalogo, fila, agenda = fakes.CatalogoFalso(), fakes.FilaFalsa(), fakes.AgendaFalsa()
    for repo in (fakes.REPO, FRONT):
        catalogo.registrar_repositorio(_indexado(repo))
    return catalogo, fila, agenda


@pytest.fixture
def app(monkeypatch):
    def iniciar(papel=Papel.ADMIN, **servicos):
        st.cache_resource.clear()
        monkeypatch.setattr(composicao, "carregar_configuracao", lambda: None)
        monkeypatch.setattr(composicao, "montar_app", lambda _: servicos_falsos(papel=papel, **servicos))
        at = AppTest.from_file(APP, default_timeout=10).run()
        return at.switch_page(PAGINA).run()

    return iniciar


def test_agenda_comeca_desligada_e_a_pagina_diz_que_nao_ha_proxima(app, estado):
    catalogo, fila, agenda = estado
    at = app(catalogo=catalogo, fila=fila, agenda=agenda)
    assert not at.exception
    assert at.toggle(key="agenda-ativa").value is False
    assert at.selectbox(key="agenda-intervalo").value == 24
    assert {m.label: m.value for m in at.metric} == {"Última execução": "—", "Próxima execução": "Desligada"}


def test_ligar_e_escolher_a_frequencia_grava_a_agenda(app, estado):
    catalogo, fila, agenda = estado
    at = app(catalogo=catalogo, fila=fila, agenda=agenda)
    at.toggle(key="agenda-ativa").set_value(True).run()
    assert agenda.obter().ativa and agenda.obter().intervalo_horas == 24
    at.selectbox(key="agenda-intervalo").set_value(6).run()
    gravada = agenda.obter()
    assert (gravada.ativa, gravada.intervalo_horas) == (True, 6)
    assert gravada.alterada_por == composicao.ID_LOCAL
    metricas = {m.label: m.value for m in at.metric}
    assert metricas["Última execução"] != "—" and metricas["Próxima execução"] not in ("—", "Desligada")
    assert [o for o in at.selectbox(key="agenda-intervalo").options] == [
        "A cada hora", "A cada 6 horas", "A cada 12 horas", "Diária", "Semanal"
    ]


def test_mostra_a_ultima_e_a_proxima_execucao(app, estado):
    catalogo, fila, _ = estado
    ultima = datetime.now(UTC) - timedelta(hours=2)
    agenda = fakes.AgendaFalsa(AgendaSincronizacao(ativa=True, intervalo_horas=6, ultima_em=ultima))
    at = app(catalogo=catalogo, fila=fila, agenda=agenda)
    metricas = {m.label: m.value for m in at.metric}
    assert metricas["Última execução"] == f"{ultima.astimezone(composicao.FUSO):%d/%m/%Y %H:%M}"
    proxima = (ultima + timedelta(hours=6)).astimezone(composicao.FUSO)
    assert metricas["Próxima execução"] == f"{proxima:%d/%m/%Y %H:%M}"


def test_sincronizar_agora_enfileira_um_job_por_repositorio(app, estado):
    catalogo, fila, agenda = estado
    at = app(catalogo=catalogo, fila=fila, agenda=agenda)
    at.button(key="sincronizar-agora").click().run()
    assert not at.exception
    jobs = fila.listar(10)
    assert sorted(j.parametros["repositorio"] for j in jobs) == ["fabrica-ifc/portal", "fabrica-ifc/portal-front"]
    assert {(j.tipo, j.parametros["reprocessar"], j.solicitado_por) for j in jobs} == {
        (TipoJob.INGESTAO, False, composicao.ID_LOCAL)
    }
    tabela = at.dataframe[0].value
    assert list(tabela["Pedido por"]) == ["manual", "manual"] and list(tabela["Status"]) == ["na fila"] * 2


def test_sincronizar_agora_avisa_do_pausado_e_do_ocupado(app, estado):
    catalogo, fila, agenda = estado
    catalogo.pausar(FRONT, True)
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": fakes.REPO.nome_completo}, "admin-local", INSTANTE)
    at = app(catalogo=catalogo, fila=fila, agenda=agenda)
    at.button(key="sincronizar-agora").click().run()
    assert len(fila.listar(10)) == 1  # nada novo
    assert any("2 repositório(s) ignorado(s)" in w.value for w in at.warning)


def test_historico_mostra_o_que_a_diferenca_fez_e_ignora_reindexacao(app, estado):
    catalogo, fila, agenda = estado
    a = fila.enfileirar(TipoJob.INGESTAO, {"repositorio": "fabrica-ifc/portal", "reprocessar": False}, "agenda", INSTANTE)
    fila.concluir(a.id, {"incremental": True, "chunks_novos": 3, "chunks_atualizados": 1, "chunks_removidos": 2,
                         "sem_mudancas": False}, INSTANTE)
    b = fila.enfileirar(TipoJob.INGESTAO, {"repositorio": "fabrica-ifc/portal-front", "reprocessar": False}, "agenda", INSTANTE)
    fila.concluir(b.id, {"incremental": True, "chunks_novos": 0, "chunks_atualizados": 0, "chunks_removidos": 0,
                         "sem_mudancas": True}, INSTANTE)
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": "fabrica-ifc/portal", "reprocessar": True}, "admin-local", INSTANTE)
    at = app(catalogo=catalogo, fila=fila, agenda=agenda)
    tabela = at.dataframe[0].value
    assert list(tabela["Job"]) == [b.id, a.id]
    assert list(tabela["Pedido por"]) == ["agenda", "agenda"]
    assert list(tabela["Resultado ou erro"]) == ["sem mudanças", ""]
    linha = tabela.iloc[1]
    assert (linha["Novos"], linha["Atualizados"], linha["Removidos"]) == (3, 1, 2)


def test_historico_vazio_orienta(app, estado):
    catalogo, fila, agenda = estado
    at = app(catalogo=catalogo, fila=fila, agenda=agenda)
    assert not at.dataframe
    assert any("Nenhuma sincronização ainda" in i.value or "Nenhuma sincronização ainda" in str(i.proto) for i in at.info)


def test_usuario_comum_nao_ve_a_pagina(app):
    st.cache_resource.clear()
    with pytest.raises(ValueError, match="Could not find a navigation page"):
        app(papel=Papel.USUARIO)
