"""O modo desenvolvedor no chat: interruptor só para admin e o rastro à direita (SPEC-039)."""

from rag_fabrica.dominio import Papel
from tests.app.test_chat import _servicos, app  # noqa: F401 (fixture)

INTERRUPTOR = "modo-desenvolvedor"


def _depurador(at) -> bool:
    return any("Depurador" in s.value for s in at.subheader)


def test_interruptor_so_para_admin(app):  # noqa: F811
    assert any(t.key == INTERRUPTOR for t in app(_servicos("x")).sidebar.toggle)
    assert not app(_servicos("x", papel=Papel.USUARIO)).toggle


def test_desligado_o_chat_nao_tem_painel(app):  # noqa: F811
    at = app(_servicos("O login está em `login` [1]."))
    at.chat_input[0].set_value("Onde fica o login?").run()
    assert not at.exception
    assert not _depurador(at)


def test_ligado_o_painel_mostra_cada_passo_da_pergunta(app):  # noqa: F811
    at = app(_servicos("O login está em `login` [1]."))
    at.toggle(key=INTERRUPTOR).set_value(True).run()
    assert _depurador(at) and "Faça uma pergunta" in " ".join(c.value for c in at.caption)

    at.chat_input[0].set_value("Onde fica o login?").run()

    assert not at.exception
    assert "O login está em `login` [1]." in [m.value for m in at.markdown]  # a resposta não muda
    passos = [s.label for s in at.status]
    assert any("Busca" in p for p in passos)
    # A chamada única do modo simples, num passo só: o início e o fim viram o mesmo passo.
    assert len([p for p in passos if "resposta" in p]) == 1
    assert not any("em andamento" in p for p in passos)
    assert any("Fim" in p for p in passos)
    codigo = " ".join(c.value for c in at.code)
    assert "O login está em `login` [1]." in codigo  # a saída bruta do modelo
    assert any(s.key and s.key.startswith("rastro-") for s in at.selectbox)  # o rastro ficou na sessão


def test_o_interruptor_segue_entre_as_paginas(app):  # noqa: F811
    at = app(_servicos("x"))
    at.toggle(key=INTERRUPTOR).set_value(True).run()
    at.switch_page("app_pages/painel.py").run()
    at.switch_page("app_pages/chat.py").run()
    assert not at.exception
    assert _depurador(at)
