"""Admin › Inventário: o levantamento da organização (C1) e os pedidos ao worker."""

import streamlit as st

from rag_fabrica.app import sessao
from rag_fabrica.app.servicos import servicos
from rag_fabrica.app.tabelas import tabela_inventario, tabela_jobs
from rag_fabrica.dominio import AcessoNegado, Repositorio

casos = servicos()
usuario = sessao.usuario_atual()

st.title("Inventário")

try:
    linhas = casos.listar_inventario(usuario)
except AcessoNegado as erro:
    st.error(str(erro), title="Acesso negado")
    st.stop()

if casos.org:
    st.caption(f"Organização `{casos.org}`. A coleta roda no worker (`uv run rag-worker executar`).")
else:
    st.warning("Defina GITHUB_ORG no .env para levantar o inventário.", title="Organização ausente")

with st.container(horizontal=True, vertical_alignment="bottom"):
    if st.button("Atualizar inventário", icon=":material/refresh:", key="atualizar", disabled=not casos.org):
        casos.solicitar_inventario(usuario)
        st.toast("Pedido gravado. O worker atualiza o inventário em segundo plano.", icon=":material/schedule:")
    st.download_button(
        "Baixar CSV",
        data=casos.exportar_inventario_csv(usuario),
        file_name="inventario.csv",
        mime="text/csv",
        icon=":material/download:",
        disabled=not linhas,
    )
    st.download_button(
        "Baixar CSV dos ramos",
        data=casos.exportar_ramos_csv(usuario),
        file_name="inventario_ramos.csv",
        mime="text/csv",
        icon=":material/account_tree:",
        disabled=not linhas,
        help="A ponta de cada ramo no levantamento, para refazer as contagens de commits.",
    )

if not linhas:
    st.info(
        "O inventário ainda não foi levantado. Clique em Atualizar inventário com o worker "
        "rodando (`uv run rag-worker executar`).",
        title="Inventário vazio",
    )
else:
    st.dataframe(
        tabela_inventario(linhas),
        hide_index=True,
        alt="Repositórios da organização com as métricas do levantamento",
    )
    with st.container(horizontal=True, vertical_alignment="bottom"):
        para_ingerir = st.multiselect(
            "Repositórios para ingerir",
            [l.repositorio.nome_completo for l in linhas if not l.erro],
            key="ingerir",
        )
        if st.button("Ingerir selecionados", icon=":material/upload:", key="pedir_ingestao",
                     disabled=not para_ingerir):
            jobs = casos.solicitar_ingestao(usuario, [Repositorio.de_nome_completo(n) for n in para_ingerir])
            pulados = len(para_ingerir) - len(jobs)
            aviso = f"; {pulados} ignorado(s): pausados ou já na fila" if pulados else ""
            st.toast(f"{len(jobs)} pedido(s) de ingestão gravado(s){aviso}.", icon=":material/schedule:")


@st.fragment(run_every="5s")
def painel_jobs() -> None:
    st.subheader("Pedidos ao worker")
    jobs = casos.listar_jobs(usuario, limite=10)
    if jobs:
        st.dataframe(tabela_jobs(jobs), hide_index=True, alt="Pedidos recentes ao worker e seus status")
    else:
        st.caption("Nenhum pedido ainda.")


painel_jobs()
