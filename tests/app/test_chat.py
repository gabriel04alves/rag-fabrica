"""Teste de fumaça da página de chat com AppTest e composição falsa."""

from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from rag_fabrica import composicao
from rag_fabrica.aplicacao.ingerir import Ingerir
from rag_fabrica.dominio import Discussao, Repositorio, TipoFonte
from tests import fakes
from tests.app.servicos import servicos_falsos

APP = str(Path(__file__).resolve().parents[2] / "src" / "rag_fabrica" / "app" / "main.py")


FRONT = Repositorio("fabrica-ifc", "portal-front")


def _servicos(
    resposta: str, ingerido: bool = True, projeto: bool = True, discussoes=(), gerador=None
) -> composicao.ServicosApp:
    embedder, indice, catalogo = fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso()
    if ingerido:
        for repo, arquivos in ((fakes.REPO, {"src/login.py": "def login(): pass"}), (FRONT, {"tela.js": "tela()"})):
            Ingerir(
                fakes.ColetorFalso(arquivos, sha="abc123"),
                embedder, indice, catalogo, fakes.RelogioFalso(),
                historico=fakes.HistoricoFalso({}),
                rastreador=fakes.RastreadorFalso(list(discussoes) if repo == fakes.REPO else []),
            )(repo)
    if projeto:
        criado = catalogo.criar_projeto("Portal", fakes.RelogioFalso().agora())
        catalogo.associar(criado.id, [fakes.REPO, FRONT])
        catalogo.criar_projeto("Vazio", fakes.RelogioFalso().agora())
    return servicos_falsos(
        resposta=resposta, embedder=embedder, indice=indice, catalogo=catalogo, gerador=gerador
    )


@pytest.fixture
def app(monkeypatch):
    def iniciar(servicos):
        st.cache_resource.clear()
        monkeypatch.setattr(composicao, "carregar_configuracao", lambda: None)
        monkeypatch.setattr(composicao, "montar_app", lambda _: servicos)
        return AppTest.from_file(APP, default_timeout=10).run()

    return iniciar


def test_projeto_com_dois_repositorios_no_seletor_de_escopo(app):
    at = app(_servicos("x"))
    assert not at.exception
    assert at.selectbox[0].label == "Projeto"
    assert at.selectbox[0].options == ["Portal", "Vazio"]
    assert at.multiselect[0].value == ["fabrica-ifc/portal", "fabrica-ifc/portal-front"]


def test_pergunta_volta_com_resposta_e_fonte_clicavel(app):
    at = app(_servicos("O login está em `login` [1]."))
    at.chat_input[0].set_value("Onde fica o login?").run()
    assert not at.exception
    textos = [m.value for m in at.markdown]
    assert "O login está em `login` [1]." in textos
    assert any(
        "https://github.com/fabrica-ifc/portal/blob/abc123/src/login.py#L1-L1" in t for t in textos
    )


def test_fonte_de_issue_mostra_o_rotulo_e_o_link_da_issue(app):
    issue = Discussao(TipoFonte.ISSUE, 12, "Login trava", "O login trava.", "closed",
                      datetime(2026, 3, 1, tzinfo=UTC), [])
    at = app(_servicos("Travava [1][2][3].", discussoes=[issue]))
    at.chat_input[0].set_value("Por que o login trava?").run()
    assert not at.exception
    fontes = next(m.value for m in at.markdown if "https://github.com" in m.value)
    assert "[fabrica-ifc/portal · issue #12](https://github.com/fabrica-ifc/portal/issues/12)" in fontes
    assert "fabrica-ifc/portal · src/login.py, L1–L1" in fontes


def test_projeto_sem_repositorio_ingerido_orienta_a_ingestao(app):
    at = app(_servicos("x"))
    at.selectbox[0].select("Vazio").run()
    assert not at.exception
    assert "Admin › Inventário" in at.info[0].value
    assert len(at.chat_input) == 0


def test_sem_projeto_orienta_criar(app):
    at = app(_servicos("x", projeto=False))
    assert not at.exception
    assert "Admin › Projetos" in at.info[0].value
    assert len(at.chat_input) == 0


def test_configuracao_invalida_mostra_erro(app, monkeypatch):
    def falha(_):
        raise composicao.ConfiguracaoInvalida("Defina GEMINI_MODELO_GERADOR")

    st.cache_resource.clear()
    monkeypatch.setattr(composicao, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(composicao, "montar_app", falha)
    at = AppTest.from_file(APP, default_timeout=10).run()
    assert "GEMINI_MODELO_GERADOR" in at.error[0].value


def test_seletor_do_chat_acompanha_a_gestao_dos_projetos(app):
    servicos = _servicos("x")
    portal, vazio = servicos.listar_projetos()
    at = app(servicos)
    at.switch_page("app_pages/projetos.py").run()
    at.multiselect(key=f"repos-{portal.id}").set_value(["fabrica-ifc/portal-front"]).run()
    at.button(key=f"salvar-{portal.id}").click().run()
    at.checkbox(key=f"confirmar-{vazio.id}").check().run()
    at.button(key=f"remover-{vazio.id}").click().run()
    at.switch_page("app_pages/chat.py").run()
    assert not at.exception
    assert at.selectbox[0].options == ["Portal"]
    assert at.multiselect[0].options == ["fabrica-ifc/portal-front"]


def test_falha_da_geracao_mostra_erro_e_fica_registrada(app):
    """SPEC-006: a falha vira linha em `consultas`, e o chat não mostra traceback."""
    gerador = fakes.GeradorFalso("")
    gerador.erro = RuntimeError("429 RESOURCE_EXHAUSTED")
    servicos = _servicos("", gerador=gerador)
    at = app(servicos)
    at.chat_input[0].set_value("Onde fica o login?").run()
    assert not at.exception
    assert "RuntimeError" in at.error[0].value
    [consulta] = servicos.responder._catalogo.consultas
    assert consulta.erro.startswith("RuntimeError") and consulta.resposta is None


def test_indice_de_outro_embedder_mostra_a_orientacao(app):
    servicos = _servicos("x")
    catalogo = servicos.responder._catalogo
    for nome, indexado in list(catalogo.repositorios.items()):
        catalogo.repositorios[nome] = replace(indexado, colecao="repo__outro-768__janela")
    at = app(servicos)
    at.chat_input[0].set_value("Onde fica o login?").run()
    assert not at.exception
    assert "reingira" in at.error[0].value
