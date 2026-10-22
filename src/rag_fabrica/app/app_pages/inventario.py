"""Admin › Inventário: o levantamento da organização (C1) e os pedidos ao worker."""

import streamlit as st

from rag_fabrica.app import sessao
from rag_fabrica.app.interface import ESCOLHAS, ICONES, colunas_de_data, estado_vazio
from rag_fabrica.app.servicos import servicos
from rag_fabrica.app.tabelas import tabela_inventario, tabela_jobs
from rag_fabrica.dominio import AcessoNegado, Repositorio

st.set_page_config(layout="wide")

casos = servicos()
usuario = sessao.usuario_atual()

st.title("Inventário")

try:
    linhas = casos.listar_inventario(usuario)
except AcessoNegado as erro:
    st.error(str(erro), title="Acesso negado")
    st.stop()

if casos.org:
    st.caption(
        f"Os repositórios da organização `{casos.org}`, com as métricas do levantamento. "
        "Daqui se pede a ingestão; o worker executa (`uv run rag-worker executar`)."
    )
else:
    st.warning("Defina GITHUB_ORG no .env para levantar o inventário.", title="Organização ausente")

with st.container(horizontal=True, vertical_alignment="bottom"):
    if st.button("Atualizar inventário", icon=ICONES["reindexar"], key="atualizar", disabled=not casos.org):
        casos.solicitar_inventario(usuario)
        st.toast("Pedido gravado. O worker atualiza o inventário em segundo plano.", icon=ICONES["na_fila"])
    st.download_button(
        "Baixar CSV",
        data=casos.exportar_inventario_csv(usuario),
        file_name="inventario.csv",
        mime="text/csv",
        icon=ICONES["baixar"],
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
    estado_vazio(
        "Inventário vazio",
        "O inventário ainda não foi levantado. Clique em Atualizar inventário com o worker "
        "rodando (`uv run rag-worker executar`).",
    )
else:
    # O que o chat já consulta, para não ter de abrir Repositórios (SPEC-030).
    no_indice = {
        e.repositorio.nome_completo for e in casos.estado_dos_repositorios(usuario) if e.indexado
    }
    st.dataframe(
        tabela_inventario(linhas, no_indice),
        hide_index=True,
        alt="Repositórios da organização com as métricas do levantamento e se já estão no índice",
    )
    with st.container(horizontal=True, vertical_alignment="bottom"):
        para_ingerir = st.multiselect(
            "Repositórios para ingerir",
            [l.repositorio.nome_completo for l in linhas if not l.erro],
            key="ingerir",
            placeholder=ESCOLHAS,
            help="Os que já estão no índice voltam a ser ingeridos, como numa sincronização.",
        )
        if st.button("Ingerir selecionados", icon=ICONES["ingerir"], key="pedir_ingestao",
                     disabled=not para_ingerir):
            jobs = casos.solicitar_ingestao(usuario, [Repositorio.de_nome_completo(n) for n in para_ingerir])
            pulados = len(para_ingerir) - len(jobs)
            aviso = f"; {pulados} ignorado(s): pausados ou já na fila" if pulados else ""
            st.toast(f"{len(jobs)} pedido(s) de ingestão gravado(s){aviso}.", icon=ICONES["na_fila"])


@st.fragment(run_every="5s")
def painel_jobs() -> None:
    st.subheader("Pedidos ao worker", anchor=False)
    jobs = casos.listar_jobs(usuario, limite=10)
    if jobs:
        st.dataframe(
            tabela_jobs(jobs),
            hide_index=True,
            column_config=colunas_de_data("Criado em", "Concluído em"),
            alt="Pedidos recentes ao worker e seus status",
        )
    else:
        st.caption("Nenhum pedido ainda.")


painel_jobs()
