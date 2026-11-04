"""Admin › Repositórios: a organização, o índice e os pedidos ao worker (RF02, RF16, KM B2).

Desde a SPEC-030, o inventário fica aqui: uma tabela com todos os repositórios
da organização e a situação de cada um no índice. Ingerir e sincronizar são as
ações principais. As ações rodam em callbacks, antes do script, para que a
página já mostre o estado depois do pedido. O worker executa; a tabela e os
pedidos se atualizam a cada 5 s, com o progresso que o worker grava em `jobs`
(SPEC-029). A página só lê.

No topo, o painel de ingestão (SPEC-049) mostra ao vivo a fila, a RAM do worker, cada
job em execução e as falhas recentes, inclusive a parada por memória.
"""

from collections.abc import Callable
from datetime import UTC, datetime, timedelta

import streamlit as st

from rag_fabrica.app import sessao
from rag_fabrica.app.components import (
    ESCOLHA, ICONES, confirmar_remocao, colorir_situacao, estado_vazio, rotulo, tabela,
)
from rag_fabrica.app.servicos import servicos
from rag_fabrica.composicao import FUSO
from rag_fabrica.app.formatters import (
    acao_do_job,
    ajuda_da_cpu,
    cpu_do_worker,
    dica_de_threads,
    resumo_do_erro,
    tabela_da_organizacao,
    tabela_jobs,
    tabela_ramos,
    titulo_dos_ramos,
)
from rag_fabrica.app.formatters import duracao
from rag_fabrica.dominio import (
    AcessoNegado,
    EstadoRepositorio,
    FilaCheia,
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
    inventario = casos.listar_inventario(usuario)
    estados = casos.estado_dos_repositorios(usuario)
except AcessoNegado as erro:
    st.error(str(erro), title="Acesso negado")
    st.stop()

if casos.org:
    st.caption(
        f"Os repositórios da organização `{casos.org}` e a situação de cada um no índice. Sincronizar busca o "
        "remoto e embedda só o que mudou; reindexar refaz o índice do zero com o que está em disco. A "
        "agenda e a sincronização de todos os repositórios ficam em Admin › Sincronização. O worker executa "
        "os pedidos (`uv run rag-worker executar`)."
    )
else:
    st.warning("Defina GITHUB_ORG no .env para levantar o inventário.", title="Organização ausente")


# Perto do teto de RAM ou de fila cheia, a página avisa antes do worker parar o job (SPEC-049).
LIMIAR_RAM = 0.85
LIMIAR_FILA = 0.85
# Uma falha mais antiga que isto continua na lista, mas recolhida: não chama a atenção para o que já passou.
FALHA_RECENTE = timedelta(hours=24)


def _metricas(situacao, indexados: int) -> None:
    """Os cinco números do topo: índice, execução, fila, RAM e CPU do worker."""
    ram = situacao.memoria_mb
    with st.container(horizontal=True):
        st.metric(
            "No índice", f"{indexados} de {len(inventario)}" if inventario else str(indexados), border=True,
            help="Repositórios que o chat já consulta, do total levantado na organização.",
        )
        st.metric(
            "Em execução", f"{situacao.executando} de {situacao.simultaneas}", border=True,
            help="Jobs que o worker executa agora, de quantos podem rodar juntos (RAG_INGESTOES_SIMULTANEAS).",
        )
        st.metric(
            "Na fila", f"{situacao.pendentes} de {situacao.fila_maxima}", border=True,
            help="Pedidos esperando o worker, de quantos a fila aceita somando os em execução (RAG_FILA_MAXIMA).",
        )
        st.metric(
            "RAM do worker", f"{ram:,} MB".replace(",", ".") if ram else "—", border=True,
            help=(
                f"Teto de {situacao.memoria_maxima_mb} MB (RAG_WORKER_MEMORIA_MAX_MB): acima dele o job para com erro."
                if situacao.memoria_maxima_mb
                else "Sem teto: defina RAG_WORKER_MEMORIA_MAX_MB para o worker parar o job antes do kernel."
            ),
        )
        st.metric("CPU do worker", cpu_do_worker(situacao), border=True, help=ajuda_da_cpu(situacao))



def _avisos_de_capacidade(situacao) -> None:
    """Os avisos de RAM e de fila perto do limite, antes de o worker parar o job."""
    ram, teto = situacao.memoria_mb, situacao.memoria_maxima_mb
    if ram and teto and ram >= LIMIAR_RAM * teto:
        st.warning(
            f"O worker usa {ram} MB, perto do teto de {teto} MB. Acima dele o job para com erro; "
            "ingira este repositório sozinho ou suba o teto.",
            title="Memória perto do teto",
        )
    ocupacao = situacao.pendentes + situacao.executando
    if ocupacao >= LIMIAR_FILA * situacao.fila_maxima:
        st.warning(
            f"A fila tem {ocupacao} de {situacao.fila_maxima} pedidos. Acima disso, novos pedidos são recusados "
            "até o worker esvaziá-la.",
            title="Fila quase cheia",
        )
    if dica := dica_de_threads(situacao):
        st.caption(dica)


def _job_em_execucao(execucao) -> None:
    """O cartão de um job que o worker executa agora: progresso, tempo, RAM, CPU e falta de sinal."""
    job = execucao.job
    nome = job.parametros.get("repositorio") or acao_do_job(job)
    with st.container(border=True):
        if job.progresso:
            hora = job.progresso_em.astimezone(FUSO).strftime("%H:%M:%S") if job.progresso_em else "?"
            st.progress(
                job.progresso.fracao or 0.0,
                text=f"{nome}: {job.progresso.descricao} (atualizado às {hora})",
            )
        else:
            st.progress(0.0, text=f"{nome}: iniciando")
        detalhes = [f"job {job.id}", f"há {duracao(execucao.decorrido)}"]
        if job.progresso and job.progresso.memoria_mb:
            detalhes.append(f"RAM {job.progresso.memoria_mb:,} MB".replace(",", "."))
        if job.progresso and job.progresso.cpu_pct is not None:
            detalhes.append(f"CPU {job.progresso.cpu_pct}%")
        st.caption(" · ".join(detalhes))
        if execucao.sem_sinal:
            st.error(
                f"O job {job.id} não grava progresso há {duracao(execucao.sem_sinal)}. O worker pode ter sido "
                "encerrado por falta de memória (OOM) ou estar numa etapa longa. Veja `docker compose logs worker` "
                "e, se ele reiniciou, o job vira erro sozinho.",
                title="Sem sinal do worker",
                icon=ICONES["erro"],
            )


@st.fragment(run_every="5s")
def painel_ingestao() -> None:
    """A fila, a RAM, a CPU e os jobs do worker ao vivo; o que parou e por quê fica à vista."""
    situacao = casos.painel_da_ingestao(usuario)
    indexados = sum(1 for e in casos.estado_dos_repositorios(usuario) if e.indexado)
    _metricas(situacao, indexados)
    _avisos_de_capacidade(situacao)
    if not (situacao.pendentes + situacao.executando) and not situacao.falhas:
        st.caption("Worker ocioso: nenhum pedido na fila.")
    for execucao in situacao.em_execucao:
        _job_em_execucao(execucao)
    if situacao.pendentes and not situacao.executando:
        st.caption(
            f"{situacao.pendentes} pedido(s) esperando. O worker pega o próximo em segundos; "
            "se a fila não andar, o worker não está rodando."
        )


painel_ingestao()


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


def _ingerir(nomes: list[str]) -> None:
    jobs = casos.solicitar_ingestao(usuario, [Repositorio.de_nome_completo(n) for n in nomes])
    pulados = len(nomes) - len(jobs)
    aviso = f"; {pulados} ignorado(s): pausados ou já na fila" if pulados else ""
    st.session_state.aviso_repositorio = ("toast", f"{len(jobs)} pedido(s) de ingestão gravado(s){aviso}.")


def _remover(repositorio: Repositorio) -> None:
    _pedir(lambda: casos.solicitar_remocao(usuario, repositorio), f"Remoção de {repositorio.nome} na fila do worker.")
    st.session_state["confirmar-repositorio"] = False


# As ações da página: levantar a organização e baixar o levantamento.
with st.container(horizontal=True, vertical_alignment="bottom"):
    if st.button("Atualizar inventário", icon=ICONES["reindexar"], key="atualizar", disabled=not casos.org):
        try:
            casos.solicitar_inventario(usuario)
        except FilaCheia as erro:
            st.session_state.fila_cheia = str(erro)
        else:
            st.toast("Pedido gravado. O worker atualiza o inventário em segundo plano.", icon=ICONES["na_fila"])
    st.download_button(
        "Baixar CSV",
        data=casos.exportar_inventario_csv(usuario),
        file_name="inventario.csv",
        mime="text/csv",
        icon=ICONES["baixar"],
        disabled=not inventario,
        help="O levantamento completo, com as issues e os PRs discutidos e a atividade por semestre e por ano.",
    )
    st.download_button(
        "Baixar CSV dos ramos",
        data=casos.exportar_ramos_csv(usuario),
        file_name="inventario_ramos.csv",
        mime="text/csv",
        icon=":material/account_tree:",
        disabled=not inventario,
        help="A ponta de cada ramo no levantamento, para refazer as contagens de commits.",
    )
# Fora da linha de botões, para o aviso não ficar espremido entre eles.
if recusa := st.session_state.pop("fila_cheia", None):
    st.warning(recusa, title="Fila cheia")


@st.fragment(run_every="5s")
def painel_falhas() -> None:
    """As falhas recentes, com a mensagem inteira, no fim da página (SPEC-049)."""
    situacao = casos.painel_da_ingestao(usuario)
    if situacao.falhas:
        agora = datetime.now(UTC)
        recente = any(j.concluido_em and agora - j.concluido_em < FALHA_RECENTE for j in situacao.falhas)
        with st.expander(f"Falhas recentes ({len(situacao.falhas)})", icon=ICONES["erro"], expanded=recente):
            for job in situacao.falhas:
                nome = job.parametros.get("repositorio") or acao_do_job(job)
                quando = job.concluido_em.astimezone(FUSO).strftime("%d/%m %H:%M") if job.concluido_em else "?"
                st.error(job.erro or "sem mensagem", title=nome, icon=ICONES["erro"])
                st.caption(f"job {job.id} · {acao_do_job(job)} · {quando}")



@st.fragment(run_every="5s")
def painel_jobs() -> None:
    st.subheader("Pedidos ao worker", anchor=False)
    jobs = casos.listar_jobs(usuario, limite=10)
    if jobs:
        st.dataframe(
            **tabela(tabela_jobs(jobs), "Criado em", "Concluído em"),
            alt="Pedidos recentes ao worker e seus status",
        )
    else:
        st.caption("Nenhum pedido ainda.")


if not inventario and not estados:
    estado_vazio(
        "Nada levantado",
        "O inventário da organização ainda não foi levantado. Clique em Atualizar inventário com o worker "
        "rodando (`uv run rag-worker executar`).",
    )
    painel_jobs()
    painel_falhas()
    st.stop()

por_nome = {e.repositorio.nome_completo: e for e in estados}
levantamento = {l.repositorio.nome_completo: l for l in inventario}
nomes = [linha["Repositório"] for linha in tabela_da_organizacao(inventario, estados)]
nome = st.selectbox(
    rotulo("repositorio", "Repositório"), nomes, key="repositorio", placeholder=ESCOLHA,
    help="Escolha um repositório para ingerir, sincronizar, reindexar, pausar ou remover no cartão abaixo. "
    "Na tabela, verde está no índice, amarelo está disponível para ingerir e cinza ficou fora (erro no levantamento).",
)



repositorio = Repositorio.de_nome_completo(nome)
estado = por_nome.get(nome) or EstadoRepositorio(repositorio)
job = estado.ultimo_job

with st.container(border=True):
    st.subheader(nome, anchor=False)
    # O motivo do bloqueio vem antes dos botões desabilitados.
    erro_levantamento = levantamento[nome].erro if nome in levantamento else None
    if estado.pausado:
        st.badge("Pausado", icon=ICONES["pausar"], color="orange")
        st.caption("Pausado, o worker não sincroniza nem reindexa este repositório. Retome para pedir de novo.")
    elif estado.ocupado and job:
        st.caption(
            f"Há um pedido em andamento ({acao_do_job(job)}, {job.status.value}). "
            "As ações voltam quando o worker terminar."
        )
    elif not estado.indexado and erro_levantamento:
        st.caption(f"O levantamento não conseguiu ler este repositório: {resumo_do_erro(erro_levantamento)}")

    bloqueado = estado.pausado or estado.ocupado
    if not estado.indexado:
        st.caption("Fora do índice: o chat ainda não consulta este repositório.")
        st.button(
            "Ingerir", type="primary", icon=ICONES["ingerir"], key="ingerir-um",
            disabled=bloqueado or bool(erro_levantamento),
            help="Coleta o repositório no GitHub e o põe no índice.",
            on_click=_ingerir, args=([nome],),
        )
    else:
        with st.container(horizontal=True, vertical_alignment="bottom"):
            st.button(
                "Sincronizar", type="primary", icon=ICONES["sincronizar"], key="sincronizar", disabled=bloqueado,
                help="Busca o remoto no GitHub; só o que mudou vai ao embedding.",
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

        ramos = estado.indexado.ramos
        with st.expander(titulo_dos_ramos(ramos), icon=":material/account_tree:"):
            st.dataframe(
                **tabela(tabela_ramos(ramos), "Último commit"),
                alt=f"Ramos de {nome} com a classe, se estão no índice e o SHA da ponta na última ingestão",
            )
            st.caption(
                "Entram no índice o principal, a integração e os 5 ramos em andamento de commit mais recente."
            )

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

@st.fragment(run_every="5s")
def painel_estado() -> None:
    atuais = casos.estado_dos_repositorios(usuario)
    st.dataframe(
        **colorir_situacao(tabela(tabela_da_organizacao(inventario, atuais), "Ingerido em", "Último commit")),
        alt="Repositórios da organização com a situação no índice, o tamanho, a contagem por classe e o último job",
    )


painel_estado()

painel_jobs()


painel_falhas()
