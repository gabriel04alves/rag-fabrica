"""Quem está usando o app nesta execução (RF11, RNF04, SPEC-014).

A cada rerun, o `main.py` chama `entrar`: lê a identidade do `st.user` e
pergunta ao núcleo se a pessoa pode entrar. O papel não fica guardado entre
execuções; desativar uma conta vale na próxima interação. Quem não pode entrar
vê uma tela própria, e o script para antes da navegação.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import NoReturn

import streamlit as st

from rag_fabrica import composicao
from rag_fabrica.app.interface import rotulo
from rag_fabrica.dominio import (
    AcessoNegado,
    ConsentimentoPendente,
    EmailNaoVerificado,
    NaoCadastrado,
    Usuario,
    UsuarioCadastrado,
    UsuarioInativo,
)
from rag_fabrica.dominio.consentimento import TERMO, VERSAO_TERMO

PROVEDOR = "google"  # a seção `[auth.google]` montada pela composição
_CADASTRO = "_cadastro"
_IDENTIDADE = "_identidade"


@dataclass(frozen=True)
class Identidade:
    """O que o provedor afirma sobre a pessoa."""

    email: str
    verificado: bool
    nome: str | None = None


def login_configurado() -> bool:
    """Se o Streamlit recebeu a seção `[auth]`, o que só o `servidor.py` faz."""
    try:
        return "auth" in st.secrets
    except FileNotFoundError:
        return False


def identidade(casos: composicao.ServicosApp) -> Identidade | None:
    """A identidade desta sessão, ou `None` antes do login."""
    if casos.modo_login is composicao.ModoLogin.LOCAL:
        return Identidade(composicao.ID_LOCAL, True, "Admin local")
    if not st.user.is_logged_in:
        return None
    return Identidade(
        email=str(st.user.get("email") or ""),
        # O Google manda `email_verified` no token de identidade; sem ele, não confia.
        verificado=st.user.get("email_verified") is True,
        nome=st.user.get("name"),
    )


def entrar(casos: composicao.ServicosApp) -> Usuario:
    """O usuário desta execução; se ele não pode entrar, mostra o porquê e para."""
    st.session_state.pop(_CADASTRO, None)
    if casos.modo_login is composicao.ModoLogin.GOOGLE and not login_configurado():
        st.error(
            "O login com Google está ligado, mas o Streamlit não recebeu a configuração. "
            "Suba o app pelo lançador: `uv run streamlit run src/rag_fabrica/app/servidor.py`.",
            title="Login sem configuração",
        )
        st.stop()
    quem = identidade(casos)
    if quem is None:
        _pagina(_tela_entrar, "Entrar", ":material/login:")
    try:
        cadastro = casos.entrar(quem.email, quem.verificado)
    except ConsentimentoPendente:
        _pagina(lambda: _tela_consentimento(casos, quem), "Termo de consentimento", ":material/policy:")
    except AcessoNegado as recusa:
        _pagina(lambda: _tela_sem_acesso(quem, recusa), "Sem acesso", ":material/block:")
    st.session_state[_CADASTRO] = cadastro
    st.session_state[_IDENTIDADE] = quem
    return cadastro.usuario()


def usuario_atual() -> Usuario:
    """O usuário que o `main.py` deixou liberado nesta execução."""
    return cadastro_atual().usuario()


def cadastro_atual() -> UsuarioCadastrado:
    return st.session_state[_CADASTRO]


def identidade_atual() -> Identidade:
    return st.session_state[_IDENTIDADE]


def nome_atual() -> str:
    """O nome da pessoa no menu da conta; sem nome, o e-mail."""
    return identidade_atual().nome or cadastro_atual().email


def _pagina(tela, titulo: str, icone: str) -> NoReturn:
    """Mostra só esta tela, sem as páginas do app, e encerra a execução."""
    st.navigation([st.Page(tela, title=titulo, icon=icone)], position="hidden").run()
    st.stop()
    raise AssertionError("st.stop() encerra a execução")


def _tela_entrar() -> None:
    st.set_page_config(layout="wide")
    arquivos = Path(__file__).with_name("login")
    st.html(arquivos / "estilo.css")
    with st.container(horizontal_alignment="center"):
        with st.container(width=1120):
            st.html(
                '<div class="rf-login-marca">'
                '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" '
                'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
                '<path d="m8 7-5 5 5 5m8-10 5 5-5 5m-3-12-2 14"/></svg>'
                '<span>RAG da Fábrica</span></div>'
            )
            entrada, exemplo = st.columns([1.15, 1], gap="large")
            with entrada:
                st.html(arquivos / "apresentacao.html")
                st.markdown("Entre com a conta Google que o admin liberou.")
                if st.button("Entrar com Google", icon=":material/login:", type="primary", width="stretch"):
                    st.login(PROVEDOR)
                st.caption("Ainda sem acesso? Peça ao admin da Fábrica para cadastrar sua conta.")
            with exemplo:
                st.html(arquivos / "exemplo.html")


_MOTIVOS = {
    NaoCadastrado: "O e-mail **{email}** não está liberado. Peça ao admin da Fábrica para cadastrá-lo.",
    UsuarioInativo: "A conta **{email}** está desativada. Fale com o admin da Fábrica se precisar do acesso.",
    EmailNaoVerificado: "O Google não confirmou o e-mail **{email}**. Entre com uma conta de e-mail verificado.",
}


def _tela_sem_acesso(quem: Identidade, recusa: AcessoNegado) -> None:
    st.title("Sem acesso", anchor=False)
    motivo = _MOTIVOS.get(type(recusa), "O acesso de **{email}** foi recusado.")
    st.error(motivo.format(email=quem.email), icon=":material/block:")
    if st.button("Entrar com outra conta", icon=":material/logout:"):
        st.logout()


def _tela_consentimento(casos: composicao.ServicosApp, quem: Identidade) -> None:
    st.title("Termo de consentimento", anchor=False)
    st.caption(f"Versão {VERSAO_TERMO}. Leia antes do primeiro uso.")
    with st.container(border=True):
        st.markdown(TERMO)
    aceito = st.checkbox(rotulo("termo", "Li e concordo com o termo"))
    with st.container(horizontal=True):
        if st.button("Aceitar e continuar", type="primary", disabled=not aceito, icon=":material/check:"):
            casos.registrar_consentimento(quem.email, quem.verificado, VERSAO_TERMO)
            st.rerun()
        if casos.modo_login is composicao.ModoLogin.GOOGLE and st.button("Sair", icon=":material/logout:"):
            st.logout()
