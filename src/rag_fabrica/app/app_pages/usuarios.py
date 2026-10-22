"""Admin › Usuários: quem entra, com que papel, e quem está desativado (RF11, ADR-0002).

Só entra quem está nesta lista e ativo. O núcleo confere a lista a cada
interação: desativar uma conta vale na próxima ação da pessoa.
"""

import streamlit as st

from rag_fabrica.app import sessao
from rag_fabrica.app.interface import ICONES, colunas_de_data
from rag_fabrica.app.servicos import servicos
from rag_fabrica.app.tabelas import ROTULO_PAPEL, tabela_usuarios
from rag_fabrica.dominio import AcessoNegado, CadastroInvalido, Papel

casos = servicos()
usuario = sessao.usuario_atual()
NOVA = "Nova conta"

st.title("Usuários")
st.caption(
    "Só entra quem está nesta lista e ativo, com a conta Google do mesmo e-mail. "
    "Desativar vale na próxima interação da pessoa; o histórico dela fica."
)

try:
    contas = casos.listar_usuarios(usuario)
except AcessoNegado as erro:
    st.error(str(erro), title="Acesso negado")
    st.stop()

st.dataframe(
    tabela_usuarios(contas),
    hide_index=True,
    column_config=colunas_de_data("Cadastrado em"),
    alt="Contas liberadas, com o papel, se estão ativas e o consentimento",
)
por_email = {c.email: c for c in contas}


def salvar(email: str, sufixo: str) -> None:
    # Lê os widgets pelo estado: o callback roda antes do script, com os valores do clique.
    estado = st.session_state
    try:
        salvo = casos.salvar_usuario(
            usuario, email or estado.get("usuario-email", ""),
            estado[f"usuario-papel-{sufixo}"], estado[f"usuario-ativo-{sufixo}"],
        )
    except CadastroInvalido as erro:
        estado["usuario-erro"] = str(erro)
        return
    if not email:
        estado["usuario-email"] = ""
    st.toast(f"Conta {salvo.email} salva.", icon=ICONES["feito"])


with st.container(border=True):
    escolha = st.selectbox("Conta", [NOVA, *por_email], key="usuario-conta")
    atual = por_email.get(escolha)
    sufixo = atual.email if atual else "nova"
    if atual:
        st.markdown(f"**{atual.email}**")
    else:
        st.text_input("E-mail", key="usuario-email", placeholder="nome@gmail.com")
    st.segmented_control(
        "Papel",
        list(Papel),
        default=atual.papel if atual else Papel.USUARIO,
        required=True,
        format_func=ROTULO_PAPEL.get,
        key=f"usuario-papel-{sufixo}",
    )
    st.toggle("Ativo", value=atual.ativo if atual else True, key=f"usuario-ativo-{sufixo}")
    st.button(
        "Salvar conta", type="primary", icon=ICONES["salvar"], key="usuario-salvar",
        on_click=salvar, args=(atual.email if atual else "", sufixo),
    )
    if erro := st.session_state.pop("usuario-erro", None):
        st.error(erro, icon=ICONES["erro"])
