"""Admin › Projetos: cria, renomeia, edita os repositórios e remove projetos (RF01, B3).

Remover um projeto só desfaz as associações; o índice dos repositórios fica.
"""

import streamlit as st

from rag_fabrica.app import sessao
from rag_fabrica.app.servicos import servicos
from rag_fabrica.dominio import AcessoNegado, Repositorio

casos = servicos()
usuario = sessao.usuario_atual()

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
        with st.container(horizontal=True, vertical_alignment="bottom"):
            novo_nome = st.text_input("Nome", value=projeto.nome, key=f"nome-{projeto.id}")
            renomear = st.button("Renomear", icon=":material/edit:", key=f"renomear-{projeto.id}")
        if renomear:
            try:
                casos.renomear_projeto(usuario, projeto.id, novo_nome)
                st.toast(f"Projeto renomeado para {novo_nome.strip()}.", icon=":material/check:")
                st.rerun()
            except ValueError as erro:
                st.error(str(erro))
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
        with st.expander("Remover projeto", icon=":material/delete:"):
            st.caption("Desfaz o projeto. Os repositórios continuam ingeridos e no índice.")
            confirmado = st.checkbox(
                f"Confirmo a remoção de {projeto.nome}", key=f"confirmar-{projeto.id}"
            )
            if st.button(
                "Remover", type="primary", disabled=not confirmado, key=f"remover-{projeto.id}"
            ):
                casos.remover_projeto(usuario, projeto.id)
                st.toast(f"Projeto {projeto.nome} removido.", icon=":material/check:")
                st.rerun()
