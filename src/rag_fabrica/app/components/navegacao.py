"""Navegação: as páginas de admin, o menu Configurações e o menu da conta na barra lateral (SPEC-030)."""

import streamlit as st


# As páginas de admin, no menu "Configurações", na ordem do caminho do admin (SPEC-030).
PAGINAS_ADMIN = [
    ("app_pages/repositorios.py", "Repositórios", ":material/database:"),
    ("app_pages/sincronizacao.py", "Sincronização", ":material/event_repeat:"),
    ("app_pages/projetos.py", "Projetos", ":material/folder:"),
    ("app_pages/documentos.py", "Documentos", ":material/description:"),
    ("app_pages/usuarios.py", "Usuários", ":material/group:"),
    ("app_pages/modelos.py", "Modelos", ":material/psychology:"),
    ("app_pages/resposta.py", "Resposta", ":material/tune:"),
    ("app_pages/painel.py", "Painel", ":material/monitoring:"),
]


CHAT = "app_pages/chat.py"


PERFIL = "app_pages/conta.py"


def configuracoes(aberta: bool) -> None:
    """As páginas de gestão na barra lateral, só para admin (SPEC-030, R15).

    No chat, a seção fica recolhida numa linha, para as conversas e a conta caberem
    na tela; fora dele, é a navegação e vem aberta (SPEC-050). O `st.page_link` da
    página aberta já sai destacado: a barra mostra onde se está.
    """
    with st.expander("Configurações", icon=":material/settings:", expanded=aberta):
        for caminho, titulo, icone in PAGINAS_ADMIN:
            st.page_link(caminho, label=titulo, icon=icone)


def menu_da_conta(nome: str, pode_sair: bool) -> None:
    """O fim da barra lateral: o perfil e a saída, num expander recolhido como o de Configurações (SPEC-030).

    Quem chama desenha antes de qualquer `st.stop()`, que descartaria o que viesse depois.
    """
    st.divider()
    with st.expander(nome, icon=":material/account_circle:"):
        st.page_link(PERFIL, label="Perfil", icon=":material/badge:")
        if pode_sair and st.button("Sair", key="sair", icon=":material/logout:", type="tertiary"):
            st.logout()
