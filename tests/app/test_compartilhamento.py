"""Compartilhar a conversa pelo chat e abrir o link (RF20, ADR-0034)."""

from tests import fakes
from tests.app.test_chat import _servicos, app  # noqa: F401 (fixture)


def test_link_usa_a_origem_da_url_e_a_rota():
    from rag_fabrica.app.formatters import link_da_conversa

    url = "https://rag.exemplo.br/chat?x=1"
    assert link_da_conversa(url, "tok") == "https://rag.exemplo.br/compartilhada?t=tok"
    assert link_da_conversa(None, "tok") == "/compartilhada?t=tok"


def _botao(at, rotulo):
    return next(b for b in at.button if b.label == rotulo)


def _abrir_menu(at):
    """Clica nos três pontos da conversa atual na barra lateral, que abrem o diálogo."""
    return at.sidebar.button(key=f"menu-conversa-{at.session_state.conversa_id}").click().run()


def test_tres_pontos_na_barra_lateral_abrem_o_compartilhamento(app):
    at = app(_servicos("ok [1]", compartilhamentos=fakes.CompartilhamentosFalsos()))
    at.chat_input[0].set_value("Onde fica o login?").run()
    assert not [b for b in at.button if b.label == "Gerar link"]  # nada no cabeçalho da conversa
    _abrir_menu(at)
    assert not at.exception
    assert _botao(at, "Gerar link")


def test_dono_gera_copia_e_revoga_o_link(app):
    links = fakes.CompartilhamentosFalsos()
    at = app(_servicos("O login está em `login` [1].", compartilhamentos=links))
    at.chat_input[0].set_value("Onde fica o login?").run()
    _abrir_menu(at)
    _botao(at, "Gerar link").click().run()
    assert not at.exception
    [link] = links.links
    assert link.ativo and link.ate_mensagem == 2
    [codigo] = [c for c in at.code if "compartilhada?t=" in c.value]
    assert codigo.value.split("t=")[1] not in str(links.hashes)  # o banco guarda só o hash
    assert any("não volta a aparecer" in c.value for c in at.caption)

    _botao(at, "Revogar").click().run()
    assert not at.exception
    assert any("Link revogado" in a.value for a in at.success)  # o aviso fica no diálogo
    assert not links.links[0].ativo
    assert not [c for c in at.code if "compartilhada?t=" in c.value]
    assert _botao(at, "Gerar link")


def test_gerar_link_novo_revoga_o_anterior(app):
    links = fakes.CompartilhamentosFalsos()
    at = app(_servicos("ok [1]", compartilhamentos=links))
    at.chat_input[0].set_value("Onde fica o login?").run()
    _abrir_menu(at)
    _botao(at, "Gerar link").click().run()
    _botao(at, "Gerar link novo").click().run()
    assert not at.exception
    assert [l.ativo for l in links.links] == [False, True]


PAGINA = "app_pages/compartilhada.py"


def _compartilhar(at) -> str:
    """Gera o link pelo chat e devolve o token."""
    _abrir_menu(at)
    _botao(at, "Gerar link").click().run()
    [codigo] = [c for c in at.code if "compartilhada?t=" in c.value]
    return codigo.value.split("t=")[1]


def _abrir_link(at, token: str):
    at.query_params["t"] = token
    return at.switch_page(PAGINA).run()


def test_link_mostra_a_conversa_so_leitura_com_fontes_e_sem_votos(app):
    servicos = _servicos("O login está em `login` [1].", compartilhamentos=fakes.CompartilhamentosFalsos())
    at = app(servicos)
    at.chat_input[0].set_value("Onde fica o login?").run()
    token = _compartilhar(at)
    at.chat_input[0].set_value("e no frontend?").run()
    _abrir_link(at, token)
    assert not at.exception
    assert at.title[0].value == "Onde fica o login?"
    textos = [m.value for m in at.markdown]
    assert "O login está em `login` [1]." in textos
    assert sum(t == "O login está em `login` [1]." for t in textos) == 1  # a pergunta seguinte não aparece
    assert any("e no frontend?" in t for t in textos) is False
    assert any("](https://" in t for t in textos)  # as fontes seguem clicáveis (RF12)
    assert not at.get("feedback")  # sem votos
    assert not at.chat_input  # só leitura
    assert _botao(at, "Continuar numa conversa minha")


def test_link_invalido_e_revogado_mostram_so_a_mensagem(app):
    servicos = _servicos("ok [1]", compartilhamentos=fakes.CompartilhamentosFalsos())
    at = app(servicos)
    at.chat_input[0].set_value("Onde fica o login?").run()
    token = _compartilhar(at)
    _abrir_link(at, "nao-existe")
    assert [e.value for e in at.error] == ["Este link de conversa não existe. Confira o endereço com quem o enviou."]
    assert not at.title and not at.get("chat_message")

    servicos.revogar_compartilhamento(_usuario(), 1)
    _abrir_link(at, token)
    assert [e.value for e in at.error] == ["Quem compartilhou esta conversa revogou o link."]
    assert not at.get("chat_message")


def test_link_sem_token_orienta(app):
    at = app(_servicos("ok [1]"))
    at.switch_page(PAGINA).run()
    assert not at.exception
    assert at.error and "incompleto" in at.error[0].value


def test_continuar_abre_uma_conversa_minha_no_chat(app):
    servicos = _servicos("ok [1]", compartilhamentos=fakes.CompartilhamentosFalsos())
    at = app(servicos)
    at.chat_input[0].set_value("Onde fica o login?").run()
    token = _compartilhar(at)
    _abrir_link(at, token)
    _botao(at, "Continuar numa conversa minha").click().run()
    assert not at.exception
    conversas = servicos.listar_conversas(_usuario())
    assert len(conversas) == 2
    assert at.session_state.conversa_id == conversas[0].id
    assert at.title[0].value == "Onde fica o login?"
    assert at.chat_input  # dá para continuar perguntando


def test_entrada_avisa_para_abrir_o_link_de_novo(monkeypatch):
    import streamlit as st
    from streamlit.testing.v1 import AppTest

    from rag_fabrica import composicao
    from rag_fabrica.app import sessao
    from tests.app.servicos import servicos_falsos
    from tests.app.test_chat import APP

    st.cache_resource.clear()
    servicos = servicos_falsos(modo_login=composicao.ModoLogin.GOOGLE)
    monkeypatch.setattr(composicao, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(composicao, "montar_app", lambda _: servicos)
    monkeypatch.setattr(sessao, "login_configurado", lambda: True)
    monkeypatch.setattr(sessao, "identidade", lambda _casos: None)
    at = AppTest.from_file(APP, default_timeout=10)
    at.query_params["t"] = "qualquer"
    at.run()
    assert not at.exception
    assert any("abra o link de novo" in i.value for i in at.info)


def _usuario():
    from rag_fabrica import composicao

    return composicao.usuario_local()
