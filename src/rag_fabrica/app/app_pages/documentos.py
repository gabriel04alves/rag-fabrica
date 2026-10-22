"""Admin › Documentos: os documentos enviados, de todos os projetos (RF04, SPEC-016).

O admin edita a descrição, envia uma versão nova, troca os projetos, põe de
novo na fila e remove. Reindexar e remover são jobs do worker (RF02).
"""

import streamlit as st

from rag_fabrica.aplicacao.documentos import FORMATOS_ACEITOS, TAMANHO_MAXIMO
from rag_fabrica.app import sessao
from rag_fabrica.app.servicos import servicos
from rag_fabrica.app.tabelas import tabela_documentos
from rag_fabrica.dominio import DESCRICAO_MAXIMA, AcessoNegado

casos = servicos()
usuario = sessao.usuario_atual()

st.title("Documentos")

try:
    estados = casos.listar_documentos(usuario)
except AcessoNegado as erro:
    st.error(str(erro), title="Acesso negado")
    st.stop()

projetos = {p.id: p.nome for p in casos.listar_projetos(usuario)}
if not estados:
    st.info("Nenhum documento enviado. Envie documentos em Admin › Projetos.", title="Sem documentos")
    st.stop()

st.dataframe(tabela_documentos(estados, projetos), hide_index=True)

por_id = {e.documento.id: e for e in estados}
escolhido = st.selectbox(
    "Documento", list(por_id), format_func=lambda i: por_id[i].documento.nome, key="documento"
)
estado = por_id[escolhido]
documento = estado.documento


def erro_ou_rerun(acao, mensagem: str) -> None:
    try:
        acao()
    except ValueError as erro:
        st.error(str(erro), icon=":material/error:")
    else:
        st.toast(mensagem, icon=":material/check:")
        st.rerun()


with st.container(border=True):
    st.subheader(documento.nome)
    st.caption(f"Versão {documento.versao} · enviada em {documento.enviado_em:%d/%m/%Y %H:%M}")
    st.page_link(
        "app_pages/documento.py",
        label="Abrir o texto indexado",
        icon=":material/description:",
        query_params={"id": documento.id},
    )
    if estado.removendo:
        st.info("A remoção está na fila do worker.", icon=":material/hourglass_empty:")
        st.stop()

    with st.form(f"descricao-{documento.id}"):
        descricao = st.text_area(
            "Descrição (opcional)", value=documento.descricao, max_chars=DESCRICAO_MAXIMA,
            help="Vai no início de cada trecho do documento e ajuda a busca; salvar reindexa.",
        )
        if st.form_submit_button("Salvar descrição", icon=":material/save:"):
            erro_ou_rerun(
                lambda: casos.editar_descricao(usuario, documento.id, descricao),
                "Descrição salva; o worker vai reindexar.",
            )

    with st.form(f"versao-{documento.id}", clear_on_submit=True):
        arquivo = st.file_uploader(
            "Versão nova",
            help=f"Aceita {FORMATOS_ACEITOS}, até {TAMANHO_MAXIMO // (1024 * 1024)} MB. "
            "Nome, classe e projetos ficam; o worker troca o texto indexado.",
        )
        if st.form_submit_button("Enviar versão nova", icon=":material/upload_file:"):
            if arquivo is None:
                st.error("Escolha o arquivo da versão nova.")
            else:
                erro_ou_rerun(
                    lambda: casos.enviar_versao(usuario, documento.id, arquivo.name, arquivo.getvalue()),
                    "Versão nova enviada; o worker vai indexar.",
                )

    with st.container(horizontal=True, vertical_alignment="bottom"):
        escolhidos = st.multiselect(
            "Projetos", list(projetos), default=list(documento.projetos), format_func=projetos.get,
            key=f"projetos-{documento.id}",
        )
        if st.button("Salvar projetos", icon=":material/save:", key=f"salvar-projetos-{documento.id}"):
            atuais = set(documento.projetos)
            for projeto_id in set(escolhidos) - atuais:
                casos.vincular_documento(usuario, projeto_id, [documento.id])
            for projeto_id in atuais - set(escolhidos):
                casos.desvincular_documento(usuario, projeto_id, [documento.id])
            st.toast("Projetos salvos.", icon=":material/check:")
            st.rerun()
        if st.button(
            "Tentar de novo",
            icon=":material/refresh:",
            key=f"reindexar-{documento.id}",
            disabled=estado.ocupado,
            help="Põe o documento de novo na fila do worker, como depois de um erro.",
        ):
            erro_ou_rerun(lambda: casos.reindexar_documento(usuario, documento.id), "Documento na fila.")

    with st.expander("Remover documento", icon=":material/delete:"):
        st.caption(
            "Tira o documento da busca, de todos os projetos e do disco, com todas as versões. "
            "Não dá para desfazer."
        )
        confirmado = st.checkbox(f"Confirmo a remoção de {documento.nome}", key=f"confirmar-{documento.id}")
        if st.button(
            "Remover", type="primary", disabled=not confirmado or estado.ocupado, key=f"remover-{documento.id}"
        ):
            erro_ou_rerun(
                lambda: casos.solicitar_remocao_documento(usuario, documento.id),
                f"Remoção de {documento.nome} na fila do worker.",
            )
