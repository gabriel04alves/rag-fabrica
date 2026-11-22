"""Os três pontos ao lado de cada conversa na barra lateral: compartilhar e exportar (RF20).

É um botão que abre um diálogo: o link e as mensagens só são consultados com o diálogo aberto,
não a cada rerun da lista. O diálogo fica aberto pelo `session_state` até ser fechado; assim
sobrevive ao rerun do script inteiro, como o do `AppTest`.
"""

import streamlit as st

from rag_fabrica import composicao
from rag_fabrica.app import compartilhar, exportar
from rag_fabrica.dominio import Conversa, Usuario

_ABERTO = "menu-conversa-aberto"  # id da conversa com o diálogo aberto


def menu(casos: composicao.ServicosApp, usuario: Usuario, conversa: Conversa) -> None:
    st.button(
        # O ícone vai no rótulo, que não pode ficar vazio (guarda de rótulos, R8).
        ":material/more_vert:", type="tertiary", key=f"menu-conversa-{conversa.id}",
        help="Compartilhar ou exportar a conversa", on_click=_abrir, args=(conversa.id,),
    )
    if st.session_state.get(_ABERTO) == conversa.id:
        _dialogo(casos, usuario, conversa)


def _abrir(conversa_id: int) -> None:
    st.session_state[_ABERTO] = conversa_id
    compartilhar.limpar_aviso()


def _fechar() -> None:
    st.session_state.pop(_ABERTO, None)
    compartilhar.limpar_aviso()


@st.dialog("Opções da conversa", on_dismiss=_fechar)
def _dialogo(casos: composicao.ServicosApp, usuario: Usuario, conversa: Conversa) -> None:
    st.caption(conversa.titulo)
    compartilhar.secao(casos, usuario, conversa.id)
    st.divider()
    exportar.secao(casos, usuario, conversa)
