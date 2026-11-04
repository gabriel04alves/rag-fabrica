"""Admin › Documentos: enviar e gerir os documentos de todos os projetos (RF04, SPEC-016).

O admin envia vários arquivos de uma vez para um projeto, edita a descrição,
envia uma versão nova, troca os projetos, põe de novo na fila e remove.
Indexar, reindexar e remover são jobs do worker (RF02). O envio fica aqui, e
não no projeto, desde a SPEC-030: é onde o admin procura os documentos.
"""

import streamlit as st

from rag_fabrica.aplicacao.gestao.documentos import FORMATOS_ACEITOS, TAMANHO_MAXIMO
from rag_fabrica.app import sessao
from rag_fabrica.app.components import (
    ESCOLHA, ESCOLHAS, ICONES, confirmar_remocao, estado_vazio, rotulo, tabela,
)
from rag_fabrica.app.servicos import servicos
from rag_fabrica.composicao import FUSO
from rag_fabrica.app.formatters import ROTULO_CLASSE_DOCUMENTO, situacao_documento, tabela_documentos
from rag_fabrica.dominio import DESCRICAO_MAXIMA, AcessoNegado

st.set_page_config(layout="wide")

casos = servicos()
usuario = sessao.usuario_atual()

st.title("Documentos")

try:
    estados = casos.listar_documentos(usuario)
except AcessoNegado as erro:
    st.error(str(erro), title="Acesso negado")
    st.stop()

st.caption(
    "Documentos técnicos enviados: documentação (A2) e atas e planos (A4). O worker indexa cada envio, "
    "com os segredos mascarados, e o chat os cita com nome e página."
)

projetos = {p.id: p.nome for p in casos.listar_projetos(usuario)}
CLASSE_POR_ROTULO = {nome: classe for classe, nome in ROTULO_CLASSE_DOCUMENTO.items()}

if not projetos:
    estado_vazio(
        "Sem projetos",
        "Todo documento pertence a um projeto. Crie um projeto antes de enviar documentos.",
        "app_pages/projetos.py",
        "Configurações › Projetos",
    )
    st.stop()


def enviar(projeto_id: int | None, arquivos: list, nome_da_classe: str | None, descricao: str) -> None:
    """Um documento por arquivo; a falha de um não impede os outros."""
    if not arquivos or nome_da_classe is None or projeto_id is None:
        st.error("Escolha ao menos um arquivo, o projeto e a classe.", icon=ICONES["erro"])
        return
    enviados, erros = [], []
    for arquivo in arquivos:
        try:
            envio = casos.enviar_documento(
                usuario, projeto_id, arquivo.name, arquivo.getvalue(), CLASSE_POR_ROTULO[nome_da_classe], descricao
            )
        except ValueError as erro:
            erros.append(f"{arquivo.name}: {erro}")
        else:
            enviados.append(
                envio.documento.nome if envio.novo else f"{arquivo.name} (já guardado como {envio.documento.nome})"
            )
    for erro in erros:
        st.error(erro, icon=ICONES["erro"])
    if enviados:
        st.toast(f"Enviados: {', '.join(enviados)}. O worker vai indexar.", icon=ICONES["na_fila"])
        if not erros:
            st.rerun()


# A ação da página; aberta quando ainda não há documento, como o próximo passo.
with st.expander("Enviar documentos", icon=ICONES["enviar"], expanded=not estados):
    with st.form("enviar", clear_on_submit=True, border=False):
        arquivos = st.file_uploader(
            rotulo("arquivos", "Arquivos"),
            accept_multiple_files=True,
            key="arquivos",
            help=f"Aceita {FORMATOS_ACEITOS}, até {TAMANHO_MAXIMO // (1024 * 1024)} MB cada.",
        )
        with st.container(horizontal=True, vertical_alignment="bottom"):
            projeto_envio = st.selectbox(
                rotulo("projeto", "Projeto"), list(projetos), format_func=projetos.get, key="projeto-envio", placeholder=ESCOLHA
            )
            classe = st.segmented_control(
                rotulo("classe", "Classe"), list(CLASSE_POR_ROTULO), default=list(CLASSE_POR_ROTULO)[0], key="classe-envio"
            )
        descricao = st.text_area(
            rotulo("descricao", "Descrição (opcional)"),
            max_chars=DESCRICAO_MAXIMA,
            key="descricao-envio",
            help="Do que trata o documento; ajuda a busca. Vale para todos os arquivos deste envio.",
        )
        enviou = st.form_submit_button("Enviar documentos", icon=ICONES["enviar"])
    if enviou:
        enviar(projeto_envio, arquivos or [], classe, descricao)

if not estados:
    estado_vazio("Sem documentos", "Nenhum documento enviado. Use o formulário acima para enviar o primeiro.")
    st.stop()

st.dataframe(
    **tabela(tabela_documentos(estados, projetos), "Indexado em"),
    alt="Documentos enviados, com a classe, os projetos e a situação",
)

por_id = {e.documento.id: e for e in estados}
escolhido = st.selectbox(
    rotulo("documento", "Documento"), list(por_id), format_func=lambda i: por_id[i].documento.nome, key="documento", placeholder=ESCOLHA
)
estado = por_id[escolhido]
documento = estado.documento


def erro_ou_rerun(acao, mensagem: str) -> None:
    try:
        acao()
    except ValueError as erro:
        st.error(str(erro), icon=ICONES["erro"])
    else:
        st.toast(mensagem, icon=ICONES["na_fila"])
        st.rerun()


with st.container(border=True):
    st.subheader(documento.nome, anchor=False)
    st.caption(f"Versão {documento.versao} · enviada em {documento.enviado_em.astimezone(FUSO):%d/%m/%Y %H:%M}")
    st.page_link(
        "app_pages/documento.py",
        label="Abrir o texto indexado",
        icon=":material/description:",
        query_params={"id": documento.id},
    )
    if estado.removendo:
        st.info("A remoção está na fila do worker.", icon=":material/hourglass_empty:")
        st.stop()
    if estado.ocupado:
        st.caption(
            f"Situação: {situacao_documento(estado)}. Tentar de novo e remover voltam quando o worker terminar."
        )

    def _salvar_projetos() -> None:
        """Grava ao mudar, sem botão "Salvar" (SPEC-030, R7)."""
        atuais, escolhidos = set(documento.projetos), set(st.session_state[f"projetos-{documento.id}"])
        for projeto_id in escolhidos - atuais:
            casos.vincular_documento(usuario, projeto_id, [documento.id])
        for projeto_id in atuais - escolhidos:
            casos.desvincular_documento(usuario, projeto_id, [documento.id])
        st.toast(f"Projetos de {documento.nome} salvos.", icon=ICONES["feito"])

    with st.container(horizontal=True, vertical_alignment="bottom"):
        st.multiselect(
            rotulo("projeto", "Projetos"), list(projetos), default=list(documento.projetos), format_func=projetos.get,
            key=f"projetos-{documento.id}", placeholder=ESCOLHAS, on_change=_salvar_projetos,
        )
        if st.button(
            "Tentar de novo",
            icon=ICONES["reindexar"],
            key=f"reindexar-{documento.id}",
            disabled=estado.ocupado,
            help="Põe o documento de novo na fila do worker, como depois de um erro.",
        ):
            erro_ou_rerun(lambda: casos.reindexar_documento(usuario, documento.id), "Documento na fila do worker.")

    with st.expander("Editar a descrição", icon=ICONES["renomear"]):
        with st.form(f"descricao-{documento.id}", border=False):
            descricao = st.text_area(
                rotulo("descricao", "Descrição (opcional)"), value=documento.descricao, max_chars=DESCRICAO_MAXIMA,
                key=f"texto-descricao-{documento.id}",
                help="Vai no início de cada trecho do documento e ajuda a busca; salvar reindexa.",
            )
            if st.form_submit_button("Salvar descrição", icon=ICONES["salvar"]):
                erro_ou_rerun(
                    lambda: casos.editar_descricao(usuario, documento.id, descricao),
                    "Descrição salva; o worker vai reindexar.",
                )

    with st.expander("Enviar versão nova", icon=ICONES["enviar"]):
        with st.form(f"versao-{documento.id}", clear_on_submit=True, border=False):
            arquivo = st.file_uploader(
                rotulo("arquivos", "Versão nova"),
                help=f"Aceita {FORMATOS_ACEITOS}, até {TAMANHO_MAXIMO // (1024 * 1024)} MB. "
                "Nome, classe e projetos ficam; o worker troca o texto indexado.",
            )
            if st.form_submit_button("Enviar versão nova", icon=ICONES["enviar"]):
                if arquivo is None:
                    st.error("Escolha o arquivo da versão nova.", icon=ICONES["erro"])
                else:
                    erro_ou_rerun(
                        lambda: casos.enviar_versao(usuario, documento.id, arquivo.name, arquivo.getvalue()),
                        "Versão nova enviada; o worker vai indexar.",
                    )

    if confirmar_remocao(
        "documento",
        documento.nome,
        "Tira o documento da busca, de todos os projetos e do disco, com todas as versões. Não dá para desfazer.",
        str(documento.id),
        bloqueado=estado.ocupado,
    ):
        erro_ou_rerun(
            lambda: casos.solicitar_remocao_documento(usuario, documento.id),
            f"Remoção de {documento.nome} na fila do worker.",
        )
