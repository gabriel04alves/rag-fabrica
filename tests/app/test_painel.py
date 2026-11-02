"""Admin › Painel com AppTest e serviços falsos (SPEC-013)."""

from datetime import timedelta
from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from rag_fabrica import composicao
from rag_fabrica.app.formatters import rotulo_classe
from rag_fabrica.dominio import ClasseAtivo, Consulta, Feedback, OrigemAbstencao, Resposta, Trecho, Voto
from tests import fakes
from tests.app.servicos import servicos_falsos

APP = str(Path(__file__).resolve().parents[2] / "src" / "rag_fabrica" / "app" / "main.py")
PAINEL = "app_pages/painel.py"
AGORA = fakes.RelogioFalso().agora()
TOKEN = "ghp_" + "b" * 36


def _consulta(pergunta, dias_atras=0, abstencao=False, **campos):
    return Consulta(
        pergunta=pergunta,
        repositorios=["fabrica-ifc/portal"],
        trechos=[Trecho(fakes.chunk("#3", "x", ClasseAtivo.RACIOCINIO), 0.2)],
        modelo="m",
        latencia_ms=1200,
        criada_em=AGORA - timedelta(days=dias_atras),
        resposta=Resposta("r", [], abstencao=abstencao, origem_abstencao=campos.pop("origem", None)),
        projeto_id=1,
        projeto="Portal",
        **campos,
    )


@pytest.fixture
def catalogo():
    catalogo = fakes.CatalogoFalso()
    catalogo.registrar_consulta(_consulta("Onde fica o login?"))
    catalogo.registrar_consulta(
        _consulta(
            f"O ana@ifc.edu.br pôs {TOKEN} onde?",
            abstencao=True,
            origem=OrigemAbstencao.LIMIAR,
        )
    )
    catalogo.registrar_consulta(_consulta("Antiga sem resposta", dias_atras=40, abstencao=True))
    catalogo.feedback[1] = Feedback(1, "p-1", Voto.POSITIVO, AGORA, "O fulano.silva acertou")
    catalogo.feedback[2] = Feedback(2, "p-1", Voto.NEGATIVO, AGORA)
    return catalogo


@pytest.fixture
def app(monkeypatch):
    def iniciar(servicos):
        st.cache_resource.clear()
        monkeypatch.setattr(composicao, "carregar_configuracao", lambda: None)
        monkeypatch.setattr(composicao, "montar_app", lambda _: servicos)
        return AppTest.from_file(APP, default_timeout=10).run()

    return iniciar


def test_painel_mostra_numeros_graficos_e_perguntas_sem_resposta(app, catalogo):
    at = app(servicos_falsos(catalogo=catalogo))
    at.switch_page(PAINEL).run()
    assert not at.exception

    metricas = {m.label: m.value for m in at.metric}
    assert metricas["Consultas"] == "2"
    assert metricas["Taxa de abstenção"] == "50%"
    assert metricas["Erros"] == "0"
    assert metricas["Latência mediana"] == "1,2 s"
    assert len(at.get("vega_lite_chart")) == 3

    tabela = at.dataframe[0].value
    assert list(tabela["Via"]) == ["limiar"]
    assert list(tabela["Projeto"]) == ["Portal"]
    assert list(tabela["Classes"]) == ["Raciocínio (A3)"]
    assert "Pergunta" not in tabela.columns


def test_trocar_o_periodo_inclui_consultas_antigas(app, catalogo):
    at = app(servicos_falsos(catalogo=catalogo))
    at.switch_page(PAINEL).run()
    at.segmented_control(key="periodo").set_value("Tudo").run()

    assert {m.label: m.value for m in at.metric}["Consultas"] == "3"
    assert len(at.dataframe[0].value) == 2


def test_painel_nao_mostra_o_texto_da_pergunta(app, catalogo):
    at = app(servicos_falsos(catalogo=catalogo))
    at.switch_page(PAINEL).run()

    tela = repr(at.dataframe[0].value.to_dict()) + " ".join(str(e.value) for e in at.markdown)
    assert "ana@ifc.edu.br" not in tela and TOKEN not in tela and "pôs" not in tela


def test_rotulo_da_classe_traz_o_codigo_da_tese():
    assert [rotulo_classe(c) for c in ClasseAtivo] == [
        "Código (A1)", "Documentação (A2)", "Raciocínio (A3)", "Atas e planos (A4)", "Autoria (A5)"
    ]


def test_painel_mostra_as_avaliacoes_sem_o_comentario(app, catalogo):
    at = app(servicos_falsos(catalogo=catalogo))
    at.switch_page(PAINEL).run()
    assert not at.exception

    metricas = {m.label: m.value for m in at.metric}
    assert metricas["Respostas avaliadas"] == "2"
    assert metricas["Votos positivos"] == "50%"
    assert metricas["Com comentário"] == "1"
    tela = " ".join(str(e.value) for e in [*at.markdown, *at.caption]) + repr(at.dataframe[0].value.to_dict())
    assert "fulano" not in tela and "p-1" not in tela


def test_painel_sem_consultas_avisa_antes_das_metricas(app):
    at = app(servicos_falsos())
    at.switch_page(PAINEL).run()
    assert not at.exception
    assert at.info[0].proto.title == "Sem consultas no período"
    assert len(at.metric) == 0
