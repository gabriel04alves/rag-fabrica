"""Compartilhar a conversa aberta por link interno, só leitura e revogável (RF20, ADR-0034).

O núcleo confere o dono e a permissão; aqui só se monta o link e se mostra o estado.
O token não fica no banco, só o hash: o link aparece uma vez, nesta sessão.
"""

import streamlit as st

from rag_fabrica import composicao
from rag_fabrica.app.components import ICONES
from rag_fabrica.app.formatters import link_da_conversa
from rag_fabrica.composicao import FUSO
from rag_fabrica.dominio import AcessoNegado, Conversa, Usuario

_GERADO = "link-gerado"  # (id da conversa, link) do último link gerado nesta sessão


def _gerar(casos: composicao.ServicosApp, usuario: Usuario, conversa_id: int) -> None:
    try:
        token = casos.compartilhar_conversa(usuario, conversa_id)
    except (ValueError, AcessoNegado) as erro:
        st.toast(str(erro), icon=ICONES["erro"])
        return
    st.session_state[_GERADO] = (conversa_id, link_da_conversa(st.context.url, token))


def _revogar(casos: composicao.ServicosApp, usuario: Usuario, conversa_id: int) -> None:
    try:
        casos.revogar_compartilhamento(usuario, conversa_id)
    except (ValueError, AcessoNegado) as erro:
        st.toast(str(erro), icon=ICONES["erro"])
        return
    st.session_state.pop(_GERADO, None)
    st.toast("Link revogado. Quem tiver o endereço não abre mais a conversa.", icon=ICONES["feito"])


def painel(casos: composicao.ServicosApp, usuario: Usuario, conversa: Conversa) -> None:
    """O botão "Compartilhar" da conversa, com gerar, copiar e revogar o link."""
    with st.popover("Compartilhar", icon=":material/share:", type="tertiary"):
        st.caption(
            "Quem abrir o link precisa entrar no app e ter acesso ao projeto. Vê a conversa como está "
            "agora, só para leitura, e pode continuá-la numa conversa própria."
        )
        argumentos = (casos, usuario, conversa.id)
        gerado = st.session_state.get(_GERADO)
        if gerado and gerado[0] == conversa.id:
            st.code(gerado[1], language=None, wrap_lines=True)
            st.caption("Copie agora: o link não volta a aparecer. Se perdê-lo, gere outro.")
        ativo = casos.compartilhamento_da_conversa(usuario, conversa.id)
        if ativo is None:
            st.button("Gerar link", icon=":material/link:", type="primary", on_click=_gerar, args=argumentos)
            return
        if not (gerado and gerado[0] == conversa.id):
            st.caption(f"Link ativo desde {ativo.criado_em.astimezone(FUSO):%d/%m/%Y %H:%M}.")
        with st.container(horizontal=True):
            st.button(
                "Gerar link novo", icon=":material/autorenew:", on_click=_gerar, args=argumentos,
                help="Revoga o link atual e gera outro com a conversa como está agora.",
            )
            st.button("Revogar", icon=":material/link_off:", on_click=_revogar, args=argumentos)
