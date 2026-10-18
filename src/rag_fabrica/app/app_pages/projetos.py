"""Admin › Projetos: agrupa repositórios do inventário em projetos (RF01, B3)."""

import streamlit as st

from rag_fabrica.app.servicos import servicos
from rag_fabrica.dominio import AcessoNegado, Repositorio

casos = servicos()
usuario = casos.usuario

st.title("Projetos")

try:
    inventario = [l.repositorio.nome_completo for l in casos.listar_inventario(usuario)]
except AcessoNegado as erro:
    st.error(str(erro), title="Acesso negado")
    st.stop()

with st.form("novo_projeto", clear_on_submit=True):
    nome = st.text_input("Nome do projeto")
    if st.form_submit_button("Criar projeto", icon=":material/add:"):
        try:
            casos.criar_projeto(usuario, nome)
            st.toast(f"Projeto {nome.strip()} criado.", icon=":material/check:")
        except ValueError as erro:
            st.error(str(erro))

for projeto in casos.listar_projetos():
    atuais = [r.nome_completo for r in projeto.repositorios]
    with st.container(border=True):
        st.subheader(projeto.nome)
        escolhidos = st.multiselect(
            "Repositórios",
            sorted(set(inventario) | set(atuais)),
            default=atuais,
            key=f"repos-{projeto.id}",
        )
        if st.button("Salvar", icon=":material/save:", key=f"salvar-{projeto.id}"):
            casos.associar_repositorios(
                usuario, projeto.id, [Repositorio.de_nome_completo(n) for n in escolhidos]
            )
            st.toast(f"Repositórios de {projeto.nome} salvos.", icon=":material/check:")
