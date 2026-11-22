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


def test_dono_gera_copia_e_revoga_o_link(app):
    links = fakes.CompartilhamentosFalsos()
    at = app(_servicos("O login está em `login` [1].", compartilhamentos=links))
    at.chat_input[0].set_value("Onde fica o login?").run()
    _botao(at, "Gerar link").click().run()
    assert not at.exception
    [link] = links.links
    assert link.ativo and link.ate_mensagem == 2
    [codigo] = [c for c in at.code if "compartilhada?t=" in c.value]
    assert codigo.value.split("t=")[1] not in str(links.hashes)  # o banco guarda só o hash
    assert any("não volta a aparecer" in c.value for c in at.caption)

    _botao(at, "Revogar").click().run()
    assert not at.exception
    assert not links.links[0].ativo
    assert not [c for c in at.code if "compartilhada?t=" in c.value]
    assert _botao(at, "Gerar link")


def test_gerar_link_novo_revoga_o_anterior(app):
    links = fakes.CompartilhamentosFalsos()
    at = app(_servicos("ok [1]", compartilhamentos=links))
    at.chat_input[0].set_value("Onde fica o login?").run()
    _botao(at, "Gerar link").click().run()
    _botao(at, "Gerar link novo").click().run()
    assert not at.exception
    assert [l.ativo for l in links.links] == [False, True]
