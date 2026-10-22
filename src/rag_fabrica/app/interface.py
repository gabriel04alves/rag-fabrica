"""Peças que se repetem nas telas: ícones, estado vazio, falha e remoção (SPEC-030).

As convenções que elas seguem estão em `docs/arquitetura/interface.md`. Aqui não
há regra de negócio: quem confere papel, permissão e dado é o núcleo (RNF01).
"""

from collections.abc import Callable

import streamlit as st

from rag_fabrica.composicao import FUSO

# Material Symbols por ação; o mesmo ícone para a mesma ação em todas as telas.
ICONES = {
    "criar": ":material/add:",
    "salvar": ":material/save:",
    "renomear": ":material/edit:",
    "remover": ":material/delete:",
    "reingerir": ":material/sync:",
    "reindexar": ":material/refresh:",
    "pausar": ":material/pause:",
    "retomar": ":material/play_arrow:",
    "enviar": ":material/upload_file:",
    "baixar": ":material/download:",
    "ingerir": ":material/upload:",
    "vincular": ":material/link:",
    "acesso": ":material/lock:",
    "feito": ":material/check:",
    "na_fila": ":material/schedule:",
    "erro": ":material/error:",
    "vazio": ":material/inbox:",
    "ir": ":material/arrow_forward:",
}

# As páginas de admin, no menu "Configurações", na ordem do caminho do admin (SPEC-030).
PAGINAS_ADMIN = [
    ("app_pages/repositorios.py", "Repositórios", ":material/database:"),
    ("app_pages/projetos.py", "Projetos", ":material/folder:"),
    ("app_pages/documentos.py", "Documentos", ":material/description:"),
    ("app_pages/usuarios.py", "Usuários", ":material/group:"),
    ("app_pages/painel.py", "Painel", ":material/monitoring:"),
]
CHAT = "app_pages/chat.py"
PERFIL = "app_pages/conta.py"

# O placeholder padrão dos campos de escolha vem em inglês (RNF06).
ESCOLHA = "Escolha uma opção"
ESCOLHAS = "Escolha uma ou mais opções"


def colunas_de_data(*nomes: str) -> dict:
    """Datas em dd/mm/aaaa hh:mm, no fuso da Fábrica, em vez de UTC com o deslocamento."""
    return {n: st.column_config.DatetimeColumn(format="DD/MM/YYYY HH:mm", timezone=str(FUSO)) for n in nomes}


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
        confirmado = st.checkbox(f"Confirmo a remoção de {nome}", key=f"confirmar-{chave}")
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


def menu_da_conta(nome: str, pode_sair: bool) -> None:
    """O topo da barra lateral, acima de "Nova conversa": o perfil e a saída (SPEC-030)."""
    opcoes = {"Perfil": ":material/account_circle:"} | ({"Sair": ":material/logout:"} if pode_sair else {})
    escolha = st.menu_button(
        nome, list(opcoes), key="menu-conta", icon=":material/account_circle:",
        type="tertiary", format_func=lambda o: f"{opcoes[o]} {o}",
    )
    if escolha == "Perfil":
        st.switch_page(PERFIL)
    elif escolha == "Sair":
        st.logout()
    st.divider()  # separa a conta do chat, como Configurações no fim


def menu_de_configuracoes() -> None:
    """O fim da barra lateral, só para admin: as páginas de gestão, como "Configurações" (SPEC-030).

    Quem chama desenha antes de qualquer `st.stop()`, que descartaria o que viesse depois.
    """
    st.divider()
    icones = {titulo: icone for _, titulo, icone in PAGINAS_ADMIN}
    destino = st.menu_button(
        "Configurações", list(icones), key="menu-configuracoes", icon=":material/settings:",
        type="tertiary", format_func=lambda t: f"{icones[t]} {t}",
    )
    if destino:
        st.switch_page(next(c for c, titulo, _ in PAGINAS_ADMIN if titulo == destino))
