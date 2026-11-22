"""Compartilhar a conversa por link interno, só leitura e revogável (RF20, ADR-0034).

A seção do diálogo "Opções da conversa" (`menu_conversa.py`).

O núcleo confere o dono e a permissão; aqui só se monta o link e se mostra o estado.
O token não fica no banco, só o hash: o link aparece uma vez, nesta sessão.
"""

import streamlit as st

from rag_fabrica import composicao
from rag_fabrica.app.components import ICONES
from rag_fabrica.app.formatters import link_da_conversa
from rag_fabrica.composicao import FUSO
from rag_fabrica.dominio import AcessoNegado, Usuario

_GERADO = "link-gerado"  # (id da conversa, link) do último link gerado nesta sessão
# (id da conversa, "erro" ou "feito", texto): o aviso aparece dentro do diálogo. Um `st.toast`
# no callback de um botão do diálogo, que reroda só o fragmento, apaga a página.
_AVISO = "aviso-compartilhamento"


def _gerar(casos: composicao.ServicosApp, usuario: Usuario, conversa_id: int) -> None:
    try:
        token = casos.compartilhar_conversa(usuario, conversa_id)
    except (ValueError, AcessoNegado) as erro:
        st.session_state[_AVISO] = (conversa_id, "erro", str(erro))
        return
    st.session_state.pop(_AVISO, None)
    st.session_state[_GERADO] = (conversa_id, link_da_conversa(st.context.url, token))


def _revogar(casos: composicao.ServicosApp, usuario: Usuario, conversa_id: int) -> None:
    try:
        casos.revogar_compartilhamento(usuario, conversa_id)
    except (ValueError, AcessoNegado) as erro:
        st.session_state[_AVISO] = (conversa_id, "erro", str(erro))
        return
    st.session_state.pop(_GERADO, None)
    st.session_state[_AVISO] = (conversa_id, "feito", "Link revogado. Quem tiver o endereço não abre mais a conversa.")


def limpar_aviso() -> None:
    """Tira o aviso anterior: cada abertura do diálogo começa sem ele."""
    st.session_state.pop(_AVISO, None)


def secao(casos: composicao.ServicosApp, usuario: Usuario, conversa_id: int) -> None:
    """Gerar, copiar e revogar o link da conversa, com o aviso da última ação."""
    st.markdown(":material/share: **Compartilhar**")
    _compartilhamento(casos, usuario, conversa_id)
    aviso = st.session_state.get(_AVISO)
    if aviso and aviso[0] == conversa_id:
        (st.error if aviso[1] == "erro" else st.success)(aviso[2], icon=ICONES[aviso[1]])


def _compartilhamento(casos: composicao.ServicosApp, usuario: Usuario, conversa_id: int) -> None:
    st.caption(
        "Quem abrir o link precisa entrar no app e ter acesso ao projeto. Vê a conversa como está "
        "agora, só para leitura, e pode continuá-la numa conversa própria."
    )
    argumentos = (casos, usuario, conversa_id)
    gerado = st.session_state.get(_GERADO)
    if gerado and gerado[0] == conversa_id:
        st.code(gerado[1], language=None, wrap_lines=True)
        st.caption("Copie agora: o link não volta a aparecer. Se perdê-lo, gere outro.")
    ativo = casos.compartilhamento_da_conversa(usuario, conversa_id)
    if ativo is None:
        st.button("Gerar link", icon=":material/link:", type="primary", on_click=_gerar, args=argumentos)
        return
    if not (gerado and gerado[0] == conversa_id):
        st.caption(f"Link ativo desde {ativo.criado_em.astimezone(FUSO):%d/%m/%Y %H:%M}.")
    with st.container(horizontal=True):
        st.button(
            "Gerar link novo", icon=":material/autorenew:", on_click=_gerar, args=argumentos,
            help="Revoga o link atual e gera outro com a conversa como está agora.",
        )
        st.button("Revogar", icon=":material/link_off:", on_click=_revogar, args=argumentos)
