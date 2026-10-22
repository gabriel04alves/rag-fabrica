"""Peças da interface que se repetem nas telas (SPEC-030)."""

from streamlit.testing.v1 import AppTest

from rag_fabrica.app import interface


def _estado_vazio_com_link():
    from rag_fabrica.app import interface

    interface.estado_vazio("Sem projetos", "Nenhum projeto criado.", "https://exemplo.org", "Configurações › Projetos")


def _estado_vazio_sem_link():
    from rag_fabrica.app import interface

    interface.estado_vazio("Sem projetos", "Peça a um admin para criar um projeto.")


def _remocao():
    import streamlit as st

    from rag_fabrica.app import interface

    if interface.confirmar_remocao("projeto", "Portal", "Os repositórios ficam no índice.", "portal"):
        st.session_state.removido = True


def _remocao_bloqueada():
    from rag_fabrica.app import interface

    interface.confirmar_remocao("documento", "Ata.md", "Sai da busca.", "ata", bloqueado=True)


def test_estado_vazio_diz_o_que_falta_e_leva_a_pagina():
    at = AppTest.from_function(_estado_vazio_com_link).run()
    assert not at.exception
    [aviso] = at.info
    assert aviso.value == "Nenhum projeto criado." and aviso.proto.title == "Sem projetos"
    [link] = at.page_link
    assert link.proto.label == "Ir para Configurações › Projetos"


def test_estado_vazio_sem_pagina_nao_tem_link():
    at = AppTest.from_function(_estado_vazio_sem_link).run()
    assert at.info[0].proto.title == "Sem projetos"
    assert len(at.page_link) == 0


def test_remocao_pede_confirmacao_e_diz_o_efeito():
    at = AppTest.from_function(_remocao).run()
    assert not at.exception
    [secao] = at.expander
    assert secao.label == "Remover projeto"
    assert at.caption[0].value == "Os repositórios ficam no índice."
    assert at.checkbox(key="confirmar-portal").label == "Confirmo a remoção de Portal"
    botao = at.button(key="remover-portal")
    assert botao.label == "Remover projeto" and botao.disabled
    at.checkbox(key="confirmar-portal").check().run()
    assert not at.button(key="remover-portal").disabled
    at.button(key="remover-portal").click().run()
    assert at.session_state.removido


def test_remocao_bloqueada_fica_desabilitada_mesmo_confirmada():
    at = AppTest.from_function(_remocao_bloqueada).run()
    at.checkbox(key="confirmar-ata").check().run()
    assert at.button(key="remover-ata").disabled


def test_falha_nao_traz_a_excecao():
    texto = interface.falha("responder")
    assert texto.startswith("Não consegui responder agora.")
    assert "Error" not in texto and "Exception" not in texto


def test_icones_por_acao_sao_material_symbols():
    assert interface.ICONES["remover"] == ":material/delete:"
    assert all(i.startswith(":material/") and i.endswith(":") for i in interface.ICONES.values())


def _modo_local():
    from rag_fabrica.app import interface

    interface.aviso_modo_local()


def test_aviso_do_modo_local_e_uma_legenda_com_selo():
    at = AppTest.from_function(_modo_local).run()
    assert len(at.warning) == 0
    assert "Modo local" in at.caption[0].value and "orange-badge" in at.caption[0].value
