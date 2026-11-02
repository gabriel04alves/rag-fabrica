"""Minha conta › Perfil: quem entrou, o papel e o consentimento aceito (RNF04, SPEC-014)."""

import streamlit as st

from rag_fabrica.app import sessao
from rag_fabrica.app.formatters import ROTULO_PAPEL, consentimento_em_texto
from rag_fabrica.dominio.contas.consentimento import TERMO

cadastro = sessao.cadastro_atual()
quem = sessao.identidade_atual()

st.title("Perfil")

with st.container(border=True):
    st.markdown(f"**{quem.nome or cadastro.email}**")
    st.markdown(
        f"E-mail: {cadastro.email}  \n"
        f"Papel: {ROTULO_PAPEL[cadastro.papel]}  \n"
        f"Consentimento: {consentimento_em_texto(cadastro)}"
    )
    st.caption("As suas perguntas ficam registradas com um id pseudônimo, nunca com o e-mail.")

with st.expander("Termo de consentimento", icon=":material/policy:"):
    st.markdown(TERMO)
