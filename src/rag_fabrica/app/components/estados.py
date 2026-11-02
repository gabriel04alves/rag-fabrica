"""Estados da tela: falha, estado vazio, confirmação de remoção e aviso do modo local (SPEC-030)."""

from collections.abc import Callable

import streamlit as st

from rag_fabrica.app.components.campos import rotulo
from rag_fabrica.app.components.icones import ICONES


def falha(acao: str) -> str:
    """A falha inesperada, sem o nome nem o texto da exceção (RF18, RNF06)."""
    return f"Não consegui {acao} agora. Tente de novo em instantes; se continuar, avise um admin."


def estado_vazio(titulo: str, texto: str, pagina: str | None = None, destino: str | None = None) -> None:
    """O que falta e o que fazer; com `pagina`, o link para onde se resolve.

    Só passe `pagina` quando quem vê pode abri-la: uma página de admin não
    existe na navegação de quem não é admin.
    """
    st.info(texto, title=titulo, icon=ICONES["vazio"])
    if pagina:
        st.page_link(pagina, label=f"Ir para {destino}", icon=ICONES["ir"])


def confirmar_remocao(
    objeto: str,
    nome: str,
    efeito: str,
    chave: str,
    *,
    bloqueado: bool = False,
    on_click: Callable | None = None,
    args: tuple = (),
) -> bool:
    """A remoção no fim do cartão: o efeito, a confirmação e o botão, recolhidos."""
    with st.expander(f"Remover {objeto}", icon=ICONES["remover"]):
        st.caption(efeito)
        confirmado = st.checkbox(rotulo("confirmar", f"Confirmo a remoção de {nome}"), key=f"confirmar-{chave}")
        return st.button(
            f"Remover {objeto}",
            icon=ICONES["remover"],
            key=f"remover-{chave}",
            disabled=bloqueado or not confirmado,
            on_click=on_click,
            args=args,
        )


def aviso_modo_local() -> None:
    """Legenda leve no topo de cada página, no lugar de um aviso amarelo."""
    st.caption(
        ":orange-badge[:material/lock_open: Modo local] "
        "Sem login: todo acesso entra como o admin local. Use só nesta máquina."
    )
