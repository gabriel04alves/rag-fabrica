"""Teste de fumaça da página de chat com AppTest e composição falsa."""

from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from rag_fabrica import composicao
from rag_fabrica.aplicacao.catalogo import ListarRepositorios
from rag_fabrica.aplicacao.ingerir import Ingerir
from rag_fabrica.aplicacao.responder import Responder
from tests import fakes

APP = str(Path(__file__).resolve().parents[2] / "src" / "rag_fabrica" / "app" / "main.py")


def _servicos(resposta: str, ingerido: bool = True) -> composicao.ServicosApp:
    embedder, indice, catalogo = fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso()
    if ingerido:
        Ingerir(
            fakes.ColetorFalso({"src/login.py": "def login(): pass"}, sha="abc123"),
            embedder, indice, catalogo, fakes.RelogioFalso(),
        )(fakes.REPO)
    return composicao.ServicosApp(
        responder=Responder(embedder, indice, fakes.GeradorFalso(resposta), catalogo, fakes.RelogioFalso()),
        listar_repositorios=ListarRepositorios(catalogo),
    )


@pytest.fixture
def app(monkeypatch):
    def iniciar(servicos):
        st.cache_resource.clear()
        monkeypatch.setattr(composicao, "carregar_configuracao", lambda: None)
        monkeypatch.setattr(composicao, "montar_app", lambda _: servicos)
        return AppTest.from_file(APP, default_timeout=10).run()

    return iniciar


def test_pergunta_volta_com_resposta_e_fonte_clicavel(app):
    at = app(_servicos("O login está em `login` [1]."))
    assert at.multiselect[0].value == ["fabrica-ifc/portal"]
    at.chat_input[0].set_value("Onde fica o login?").run()
    assert not at.exception
    textos = [m.value for m in at.markdown]
    assert "O login está em `login` [1]." in textos
    assert any(
        "https://github.com/fabrica-ifc/portal/blob/abc123/src/login.py#L1-L1" in t for t in textos
    )


def test_sem_repositorio_ingerido_orienta_o_worker(app):
    at = app(_servicos("x", ingerido=False))
    assert not at.exception
    assert "rag-worker ingerir" in at.info[0].value
    assert len(at.chat_input) == 0


def test_configuracao_invalida_mostra_erro(app, monkeypatch):
    def falha(_):
        raise composicao.ConfiguracaoInvalida("Defina GEMINI_MODELO_GERADOR")

    st.cache_resource.clear()
    monkeypatch.setattr(composicao, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(composicao, "montar_app", falha)
    at = AppTest.from_file(APP, default_timeout=10).run()
    assert "GEMINI_MODELO_GERADOR" in at.error[0].value
