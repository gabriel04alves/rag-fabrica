"""Admin › Repositórios: estado de cada repositório e as ações por `jobs` (RF02, C1).

As ações rodam em callbacks, antes do script, para que a página já mostre o
estado depois do pedido. O worker executa; a tabela se atualiza a cada 5 s,
com o progresso que o worker grava em `jobs` (SPEC-029). A página só lê.
"""

from collections.abc import Callable

import streamlit as st

from rag_fabrica.app import sessao
from rag_fabrica.app.servicos import servicos
from rag_fabrica.app.tabelas import tabela_ramos, tabela_repositorios
from rag_fabrica.dominio import (
    AcessoNegado,
    Repositorio,
    RepositorioOcupado,
    RepositorioPausado,
    StatusJob,
)

casos = servicos()
usuario = sessao.usuario_atual()

st.title("Repositórios")

try:
    estados = casos.estado_dos_repositorios(usuario)
except AcessoNegado as erro:
    st.error(str(erro), title="Acesso negado")
    st.stop()

st.caption(
    "Sincronizar busca o remoto e refaz a ingestão; reindexar refaz o índice só com o que já "
    "está em disco. O worker executa os pedidos (`uv run rag-worker executar`)."
)


@st.fragment(run_every="5s")
def painel_estado() -> None:
    atuais = casos.estado_dos_repositorios(usuario)
    if atuais:
        st.dataframe(
            tabela_repositorios(atuais),
            hide_index=True,
            alt="Repositórios com a situação, os ramos, a contagem por classe e o último job",
        )
    for e in atuais:
        job = e.ultimo_job
        if job and job.status is StatusJob.EXECUTANDO and job.progresso:
            hora = job.progresso_em.astimezone().strftime("%H:%M:%S") if job.progresso_em else "?"
            st.progress(
                job.progresso.fracao or 0.0,
                text=f"{e.repositorio.nome_completo}: {job.progresso.descricao} (atualizado às {hora})",
            )


if not estados:
    st.info(
        "Nenhum repositório no índice. Peça a ingestão em Admin › Inventário.",
        title="Nada para gerenciar",
    )
    st.stop()

painel_estado()


def _pedir(acao: Callable[[], object], mensagem: str) -> None:
    """Callback: grava o pedido e guarda o aviso para mostrar abaixo dos botões."""
    try:
        acao()
    except (RepositorioPausado, RepositorioOcupado) as erro:
        st.session_state.aviso_repositorio = ("warning", str(erro))
    except AcessoNegado as erro:
        st.session_state.aviso_repositorio = ("error", str(erro))
    else:
        st.session_state.aviso_repositorio = ("toast", mensagem)


def _remover(repositorio: Repositorio) -> None:
    _pedir(lambda: casos.solicitar_remocao(usuario, repositorio), f"Remoção de {repositorio.nome} pedida.")
    st.session_state["confirmar-remocao"] = False


por_nome = {e.repositorio.nome_completo: e for e in estados}
nome = st.selectbox("Repositório", list(por_nome), key="repositorio")
estado = por_nome[nome]
repositorio = estado.repositorio

with st.container(border=True):
    if estado.indexado:
        st.dataframe(
            tabela_ramos(estado.indexado.ramos),
            hide_index=True,
            alt=f"Ramos de {nome} com o SHA da ponta na última ingestão",
        )
    else:
        st.caption("Ainda não está no índice.")

    with st.container(horizontal=True, vertical_alignment="bottom"):
        bloqueado = estado.pausado or estado.ocupado
        st.button(
            "Sincronizar", icon=":material/sync:", key="sincronizar", disabled=bloqueado,
            on_click=_pedir,
            args=(lambda: casos.solicitar_sincronizacao(usuario, repositorio), f"Sincronização de {repositorio.nome} pedida."),
        )
        st.button(
            "Reindexar", icon=":material/refresh:", key="reindexar", disabled=bloqueado,
            help="Refaz o índice a partir da camada bruta, sem chamar o GitHub.",
            on_click=_pedir,
            args=(lambda: casos.solicitar_reindexacao(usuario, repositorio), f"Reindexação de {repositorio.nome} pedida."),
        )
        st.button(
            "Retomar" if estado.pausado else "Pausar",
            icon=":material/play_arrow:" if estado.pausado else ":material/pause:",
            key="pausar",
            help="Pausado, o worker não sincroniza nem reindexa o repositório.",
            on_click=_pedir,
            args=(
                lambda: casos.pausar_repositorio(usuario, repositorio, not estado.pausado),
                f"{repositorio.nome} {'retomado' if estado.pausado else 'pausado'}.",
            ),
        )
        confirmado = st.checkbox("Confirmo a remoção", key="confirmar-remocao")
        st.button(
            "Remover", icon=":material/delete:", key="remover", type="primary", disabled=not confirmado,
            help="Apaga a collection e tira o repositório dos projetos. O clone e as discussões ficam em disco.",
            on_click=_remover, args=(repositorio,),
        )

if aviso := st.session_state.pop("aviso_repositorio", None):
    tipo, texto = aviso
    if tipo == "toast":
        st.toast(texto, icon=":material/schedule:")
    elif tipo == "warning":
        st.warning(texto, title="Pedido recusado")
    else:
        st.error(texto, title="Acesso negado")
