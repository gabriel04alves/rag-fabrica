"""Admin › Projetos: cria, renomeia, edita os repositórios e remove projetos (RF01, B3).

Remover um projeto só desfaz as associações; o índice dos repositórios fica.
Cada projeto tem seus documentos: o admin envia, vincula um já enviado e
desvincula (RF04). O worker indexa o documento enviado (RF02).
"""

import streamlit as st

from rag_fabrica.aplicacao.documentos import FORMATOS_ACEITOS, TAMANHO_MAXIMO
from rag_fabrica.app import sessao
from rag_fabrica.app.servicos import servicos
from rag_fabrica.app.tabelas import ROTULO_CLASSE_DOCUMENTO, tabela_documentos
from rag_fabrica.dominio import AcessoNegado, Projeto, Repositorio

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

CLASSE_POR_ROTULO = {rotulo: classe for classe, rotulo in ROTULO_CLASSE_DOCUMENTO.items()}


def documentos_do_projeto(projeto: Projeto) -> None:
    estados = casos.listar_documentos(usuario, projeto.id)
    if estados:
        st.dataframe(tabela_documentos(estados), hide_index=True)
    else:
        st.caption("Nenhum documento neste projeto.")

    with st.form(f"enviar-{projeto.id}", clear_on_submit=True):
        arquivo = st.file_uploader(
            "Arquivo",
            key=f"arquivo-{projeto.id}",
            help=f"Aceita {FORMATOS_ACEITOS}, até {TAMANHO_MAXIMO // (1024 * 1024)} MB.",
        )
        rotulo = st.segmented_control(
            "Classe", list(CLASSE_POR_ROTULO), default=list(CLASSE_POR_ROTULO)[0], key=f"classe-{projeto.id}"
        )
        enviar = st.form_submit_button("Enviar documento", icon=":material/upload_file:")
    if enviar:
        if arquivo is None or rotulo is None:
            st.error("Escolha o arquivo e a classe.")
        else:
            try:
                envio = casos.enviar_documento(
                    usuario, projeto.id, arquivo.name, arquivo.getvalue(), CLASSE_POR_ROTULO[rotulo]
                )
            except ValueError as erro:
                st.error(str(erro), icon=":material/error:")
            else:
                if envio.novo:
                    st.toast(f"{envio.documento.nome} enviado; o worker vai indexar.", icon=":material/check:")
                else:
                    st.toast(
                        f"O mesmo conteúdo já estava guardado como {envio.documento.nome}; foi vinculado.",
                        icon=":material/link:",
                    )
                st.rerun()

    no_projeto = {e.documento.id for e in estados}
    outros = {
        e.documento.nome: e.documento.id
        for e in casos.listar_documentos(usuario)
        if e.documento.id not in no_projeto
    }
    if outros:
        with st.container(horizontal=True, vertical_alignment="bottom"):
            escolhido = st.selectbox(
                "Vincular documento já enviado", list(outros), index=None, key=f"vincular-doc-{projeto.id}"
            )
            if st.button(
                "Vincular", icon=":material/link:", key=f"vincular-{projeto.id}", disabled=escolhido is None
            ):
                casos.vincular_documento(usuario, projeto.id, [outros[escolhido]])
                st.rerun()
    if estados:
        por_nome = {e.documento.nome: e for e in estados}
        with st.container(horizontal=True, vertical_alignment="bottom"):
            escolhido = st.selectbox(
                "Documento do projeto", list(por_nome), index=None, key=f"documento-{projeto.id}"
            )
            estado = por_nome.get(escolhido)
            if st.button(
                "Desvincular", icon=":material/link_off:", key=f"desvincular-{projeto.id}", disabled=estado is None
            ):
                casos.desvincular_documento(usuario, projeto.id, [estado.documento.id])
                st.rerun()
            if st.button(
                "Tentar de novo",
                icon=":material/refresh:",
                key=f"reindexar-{projeto.id}",
                disabled=estado is None or estado.ocupado,
                help="Põe o documento de novo na fila do worker, como depois de um erro.",
            ):
                try:
                    casos.reindexar_documento(usuario, estado.documento.id)
                except ValueError as erro:
                    st.error(str(erro), icon=":material/error:")
                else:
                    st.rerun()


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
        with st.expander("Documentos", icon=":material/description:"):
            documentos_do_projeto(projeto)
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
