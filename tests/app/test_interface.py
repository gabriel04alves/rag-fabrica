"""Peças da interface que se repetem nas telas (SPEC-030)."""

from streamlit.testing.v1 import AppTest

from rag_fabrica.app import components


def _estado_vazio_com_link():
    from rag_fabrica.app import components

    components.estado_vazio("Sem projetos", "Nenhum projeto criado.", "https://exemplo.org", "Configurações › Projetos")


def _estado_vazio_sem_link():
    from rag_fabrica.app import components

    components.estado_vazio("Sem projetos", "Peça a um admin para criar um projeto.")


def _remocao():
    import streamlit as st

    from rag_fabrica.app import components

    if components.confirmar_remocao("projeto", "Portal", "Os repositórios ficam no índice.", "portal"):
        st.session_state.removido = True


def _remocao_bloqueada():
    from rag_fabrica.app import components

    components.confirmar_remocao("documento", "Ata.md", "Sai da busca.", "ata", bloqueado=True)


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
    assert at.checkbox(key="confirmar-portal").label == ":material/warning: Confirmo a remoção de Portal"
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
    texto = components.falha("responder")
    assert texto.startswith("Não consegui responder agora.")
    assert "Error" not in texto and "Exception" not in texto


def test_icones_por_acao_sao_material_symbols():
    assert components.ICONES["remover"] == ":material/delete:"
    assert all(i.startswith(":material/") and i.endswith(":") for i in components.ICONES.values())


def _modo_local():
    from rag_fabrica.app import components

    components.aviso_modo_local()


def test_aviso_do_modo_local_e_uma_legenda_com_selo():
    at = AppTest.from_function(_modo_local).run()
    assert len(at.warning) == 0
    assert "Modo local" in at.caption[0].value and "orange-badge" in at.caption[0].value


def test_tabela_troca_o_vazio_por_travessao_e_formata_a_data_com_vazio():
    """O `st.dataframe` mostra "None" no vazio, em inglês e sem opção própria (SPEC-030, R11)."""
    from datetime import UTC, datetime

    quando = datetime(2026, 10, 21, 15, 30, tzinfo=UTC)
    args = components.tabela(
        [
            {"Nome": "a", "Partes": 3, "Indexado em": quando, "Criado em": quando},
            {"Nome": None, "Partes": None, "Indexado em": None, "Criado em": quando},
        ],
        "Indexado em",
        "Criado em",
    )
    assert args["hide_index"] is True
    linhas = args["data"]
    assert linhas[1]["Nome"] == "—" and linhas[1]["Partes"] == "—"
    # O número com vazio vira texto alinhado à direita, em vez de cair no "None" do Arrow.
    assert linhas[0]["Partes"] == "3"
    assert args["column_config"]["Partes"]["alignment"] == "right"
    # A data com vazio vira texto já no fuso da Fábrica; a sem vazio segue tipada e formatada.
    assert (linhas[0]["Indexado em"], linhas[1]["Indexado em"]) == ("21/10/2026 12:30", "—")
    assert linhas[1]["Criado em"] == quando
    assert set(args["column_config"]) == {"Criado em", "Partes"}


def test_marca_geral_vira_selo_e_numero_continua_citacao():
    texto = "O projeto usa JWT [1]. Um JWT é um token assinado [geral]. Outro [Geral]."

    convertido = components.com_selos(texto)

    assert convertido.count(components.SELO_GERAL) == 2
    assert "[geral]" not in convertido.lower() and "[1]" in convertido
