"""Admin › Usuários: quem entra, com que papel, e quem está desativado (RF11, ADR-0002).

Só entra quem está nesta lista e ativo. O núcleo confere a lista a cada
interação: desativar uma conta vale na próxima ação da pessoa.
"""

import streamlit as st

from rag_fabrica.app import sessao
from rag_fabrica.app.components import ICONES, rotulo, tabela
from rag_fabrica.app.servicos import servicos
from rag_fabrica.app.formatters import ROTULO_PAPEL, tabela_usuarios
from rag_fabrica.dominio import AcessoNegado, CadastroInvalido, Papel

casos = servicos()
usuario = sessao.usuario_atual()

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

# Adicionar fica num formulário de uma linha, separado da edição; Enter no e-mail envia (SPEC-030, R10).
with st.form("nova-conta", clear_on_submit=True, border=False):
    with st.container(horizontal=True, vertical_alignment="bottom"):
        email = st.text_input(rotulo("email", "E-mail da conta nova"), key="usuario-email", placeholder="nome@gmail.com")
        papel = st.segmented_control(
            rotulo("papel", "Papel"), list(Papel), default=Papel.USUARIO, required=True, format_func=ROTULO_PAPEL.get,
            key="usuario-papel-nova",
        )
        adicionar = st.form_submit_button("Adicionar conta", icon=ICONES["criar"])
if adicionar:
    try:
        nova = casos.salvar_usuario(usuario, email, papel, True)
    except CadastroInvalido as erro:
        st.error(str(erro), icon=ICONES["erro"])
    else:
        st.session_state["usuario-conta"] = nova.email  # o cartão já abre na conta nova
        st.toast(f"Conta {nova.email} adicionada.", icon=ICONES["feito"])
        contas = casos.listar_usuarios(usuario)

st.dataframe(
    **tabela(tabela_usuarios(contas), "Cadastrado em"),
    alt="Contas liberadas, com o papel, se estão ativas e o consentimento",
)
por_email = {c.email: c for c in contas}


def salvar(conta) -> None:
    """Grava ao mudar o papel ou a ativação; na recusa, os campos voltam ao gravado (SPEC-030, R7)."""
    estado, papel, ativo = st.session_state, f"usuario-papel-{conta.email}", f"usuario-ativo-{conta.email}"
    try:
        salvo = casos.salvar_usuario(usuario, conta.email, estado[papel], estado[ativo])
    except CadastroInvalido as erro:
        estado[papel], estado[ativo] = conta.papel, conta.ativo
        estado["usuario-erro"] = str(erro)
        return
    st.toast(f"Conta {salvo.email} salva.", icon=ICONES["feito"])


if not por_email:
    st.stop()

if st.session_state.get("usuario-conta") not in por_email:
    st.session_state.pop("usuario-conta", None)
with st.container(border=True):
    escolha = st.selectbox(rotulo("conta", "Conta"), list(por_email), key="usuario-conta")
    atual = por_email[escolha]
    st.subheader(atual.email, anchor=False)
    # Sem `default=`/`value=`: na recusa, o callback devolve os campos pelo estado.
    st.session_state.setdefault(f"usuario-papel-{atual.email}", atual.papel)
    st.session_state.setdefault(f"usuario-ativo-{atual.email}", atual.ativo)
    st.segmented_control(
        rotulo("papel", "Papel"), list(Papel), required=True, format_func=ROTULO_PAPEL.get,
        key=f"usuario-papel-{atual.email}", on_change=salvar, args=(atual,),
    )
    st.toggle(rotulo("ativo", "Ativo"), key=f"usuario-ativo-{atual.email}", on_change=salvar, args=(atual,))
    if erro := st.session_state.pop("usuario-erro", None):
        st.error(erro, icon=ICONES["erro"])
