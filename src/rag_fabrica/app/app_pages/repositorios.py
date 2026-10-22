"""Admin › Repositórios: estado de cada repositório e as ações por `jobs` (RF02, C1).

As ações rodam em callbacks, antes do script, para que a página já mostre o
estado depois do pedido. O worker executa; a tabela se atualiza a cada 5 s,
com o progresso que o worker grava em `jobs` (SPEC-029). A página só lê.
"""

from collections.abc import Callable

import streamlit as st

from rag_fabrica.app import sessao
from rag_fabrica.app.interface import ESCOLHA, ICONES, colunas_de_data, confirmar_remocao, estado_vazio
from rag_fabrica.app.servicos import servicos
from rag_fabrica.app.tabelas import acao_do_job, tabela_ramos, tabela_repositorios
from rag_fabrica.dominio import (
    AcessoNegado,
    Repositorio,
    RepositorioOcupado,
    RepositorioPausado,
    StatusJob,
)

st.set_page_config(layout="wide")

casos = servicos()
usuario = sessao.usuario_atual()

st.title("Repositórios")

try:
    estados = casos.estado_dos_repositorios(usuario)
except AcessoNegado as erro:
    st.error(str(erro), title="Acesso negado")
    st.stop()

st.caption(
    "O que está no índice e em que estado. Sincronizar busca o remoto e refaz a ingestão; reindexar "
    "refaz o índice só com o que já está em disco. O worker executa os pedidos (`uv run rag-worker executar`)."
)


@st.fragment(run_every="5s")
def painel_estado() -> None:
    atuais = casos.estado_dos_repositorios(usuario)
    if atuais:
        st.dataframe(
            tabela_repositorios(atuais),
            hide_index=True,
            column_config=colunas_de_data("Ingerido em"),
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
    estado_vazio(
        "Nada no índice",
        "Nenhum repositório foi ingerido. Escolha os repositórios e peça a ingestão em Admin › Inventário.",
        "app_pages/inventario.py",
        "Admin › Inventário",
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
    _pedir(lambda: casos.solicitar_remocao(usuario, repositorio), f"Remoção de {repositorio.nome} na fila do worker.")
    st.session_state["confirmar-repositorio"] = False


por_nome = {e.repositorio.nome_completo: e for e in estados}
nome = st.selectbox("Repositório", list(por_nome), key="repositorio", placeholder=ESCOLHA)
estado = por_nome[nome]
repositorio = estado.repositorio
job = estado.ultimo_job

with st.container(border=True):
    st.subheader(nome, anchor=False)
    # O motivo do bloqueio vem antes dos botões desabilitados.
    if estado.pausado:
        st.badge("Pausado", icon=ICONES["pausar"], color="orange")
        st.caption("Pausado, o worker não sincroniza nem reindexa este repositório. Retome para pedir de novo.")
    elif estado.ocupado and job:
        st.caption(
            f"Há um pedido em andamento ({acao_do_job(job)}, {job.status.value}). "
            "As ações voltam quando o worker terminar."
        )

    with st.container(horizontal=True, vertical_alignment="bottom"):
        bloqueado = estado.pausado or estado.ocupado
        st.button(
            "Sincronizar", icon=ICONES["sincronizar"], key="sincronizar", disabled=bloqueado,
            help="Busca o remoto no GitHub e refaz a ingestão.",
            on_click=_pedir,
            args=(lambda: casos.solicitar_sincronizacao(usuario, repositorio), f"Sincronização de {repositorio.nome} na fila do worker."),
        )
        st.button(
            "Reindexar", icon=ICONES["reindexar"], key="reindexar", disabled=bloqueado,
            help="Refaz o índice a partir da camada bruta, sem chamar o GitHub.",
            on_click=_pedir,
            args=(lambda: casos.solicitar_reindexacao(usuario, repositorio), f"Reindexação de {repositorio.nome} na fila do worker."),
        )
        st.button(
            "Retomar" if estado.pausado else "Pausar",
            icon=ICONES["retomar"] if estado.pausado else ICONES["pausar"],
            key="pausar",
            help="Pausado, o worker não sincroniza nem reindexa o repositório.",
            on_click=_pedir,
            args=(
                lambda: casos.pausar_repositorio(usuario, repositorio, not estado.pausado),
                f"{repositorio.nome} {'retomado' if estado.pausado else 'pausado'}.",
            ),
        )

    ramos = estado.indexado.ramos if estado.indexado else []
    with st.expander(f"Ramos ({len(ramos)})", icon=":material/account_tree:"):
        if estado.indexado:
            st.dataframe(
                tabela_ramos(ramos),
                hide_index=True,
                column_config=colunas_de_data("Último commit"),
                alt=f"Ramos de {nome} com o SHA da ponta na última ingestão",
            )
        else:
            st.caption("Ainda não está no índice.")

    confirmar_remocao(
        "repositório",
        repositorio.nome,
        "Apaga a collection e tira o repositório dos projetos. O clone e as discussões ficam em disco.",
        "repositorio",
        on_click=_remover,
        args=(repositorio,),
    )

if aviso := st.session_state.pop("aviso_repositorio", None):
    tipo, texto = aviso
    if tipo == "toast":
        st.toast(texto, icon=ICONES["na_fila"])
    elif tipo == "warning":
        st.warning(texto, title="Pedido recusado")
    else:
        st.error(texto, title="Acesso negado")
