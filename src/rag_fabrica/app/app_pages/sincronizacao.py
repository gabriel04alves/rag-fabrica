"""Admin › Sincronização: a agenda e a sincronização na hora de todos os repositórios (SPEC-015, RF03).

A página só enfileira: a agenda fica numa linha do SQLite que o worker lê a cada volta, e o
botão grava um job por repositório indexado. Só o que mudou vai ao embedding, e a tabela
mostra o que cada sincronização fez no índice (RNF02). As gravações rodam em callbacks, antes
do script, para a página já mostrar o estado depois do pedido. Quem confere o papel é o núcleo (RF11).
"""

import streamlit as st

from rag_fabrica.app import sessao
from rag_fabrica.app.components import ICONES, VAZIO, estado_vazio, rotulo, tabela
from rag_fabrica.app.servicos import servicos
from rag_fabrica.app.formatters import tabela_sincronizacoes
from rag_fabrica.composicao import FUSO
from rag_fabrica.dominio import INTERVALOS_HORAS, AcessoNegado

FREQUENCIAS = {1: "A cada hora", 6: "A cada 6 horas", 12: "A cada 12 horas", 24: "Diária", 168: "Semanal"}
assert set(FREQUENCIAS) == set(INTERVALOS_HORAS)

st.set_page_config(layout="wide")

casos = servicos()
usuario = sessao.usuario_atual()

st.title("Sincronização")
st.caption(
    "O worker traz o que mudou no GitHub e embedda só os textos novos; sem mudança, o índice nem é tocado. "
    "A agenda vale para todos os repositórios indexados e não pausados, e o intervalo conta da última execução. "
    "O worker precisa estar rodando (`uv run rag-worker executar`)."
)

try:
    agenda = casos.ver_agenda(usuario)
except AcessoNegado as erro:
    st.error(str(erro), title="Acesso negado")
    st.stop()


def _salvar_agenda() -> None:
    """Callback: grava a agenda com o que os dois campos mostram."""
    try:
        casos.configurar_agenda(usuario, st.session_state["agenda-ativa"], st.session_state["agenda-intervalo"])
    except (AcessoNegado, ValueError) as erro:
        st.session_state["aviso-sincronizacao"] = ("error", str(erro))
    else:
        st.session_state["aviso-sincronizacao"] = ("toast", "Agenda salva.")


def _sincronizar_agora() -> None:
    try:
        resultado = casos.sincronizar_agora(usuario)
    except AcessoNegado as erro:
        st.session_state["aviso-sincronizacao"] = ("error", str(erro))
        return
    texto = f"{len(resultado.jobs)} sincronização(ões) na fila do worker"
    if resultado.pulados:
        texto += f"; {len(resultado.pulados)} repositório(s) ignorado(s): pausados ou já com pedido em andamento"
    st.session_state["aviso-sincronizacao"] = ("toast" if resultado.jobs else "warning", texto + ".")


def _data(quando) -> str:
    return f"{quando.astimezone(FUSO):%d/%m/%Y %H:%M}" if quando else VAZIO


st.subheader("Agenda", anchor=False)
with st.container(horizontal=True, vertical_alignment="bottom"):
    st.toggle(
        "Sincronizar por agenda", value=agenda.ativa, key="agenda-ativa", on_change=_salvar_agenda,
        help="Ligada, o worker enfileira uma sincronização por repositório quando o intervalo vence.",
    )
    st.selectbox(
        rotulo("frequencia", "Frequência"),
        list(FREQUENCIAS),
        index=list(FREQUENCIAS).index(agenda.intervalo_horas),
        format_func=FREQUENCIAS.get,
        key="agenda-intervalo",
        on_change=_salvar_agenda,
    )
with st.container(horizontal=True):
    st.metric("Última execução", _data(agenda.ultima_em), border=True)
    st.metric("Próxima execução", _data(agenda.proxima_em) if agenda.ativa else "Desligada", border=True)
if agenda.alterada_em:
    st.caption(f"Agenda alterada em {_data(agenda.alterada_em)}.")

st.subheader("Agora", anchor=False)
st.button(
    "Sincronizar agora", type="primary", icon=ICONES["sincronizar"], key="sincronizar-agora",
    on_click=_sincronizar_agora,
    help="Grava na hora uma sincronização por repositório indexado. Pausados e os que já têm pedido em andamento ficam de fora.",
)

if aviso := st.session_state.pop("aviso-sincronizacao", None):
    tipo, texto = aviso
    if tipo == "toast":
        st.toast(texto, icon=ICONES["na_fila"])
    elif tipo == "warning":
        st.warning(texto, title="Nada enfileirado")
    else:
        st.error(texto, title="Acesso negado")


@st.fragment(run_every="5s")
def historico() -> None:
    st.subheader("Últimas sincronizações", anchor=False)
    jobs = casos.ultimas_sincronizacoes(usuario, limite=20)
    if not jobs:
        estado_vazio(
            "Nenhuma sincronização ainda",
            "Ligue a agenda ou clique em Sincronizar agora, com o worker rodando.",
        )
        return
    st.dataframe(
        **tabela(tabela_sincronizacoes(jobs), "Criado em"),
        alt="Últimas sincronizações com o repositório, quem pediu, o status e os chunks novos, atualizados e removidos",
    )
    st.caption(
        "Novos, atualizados e removidos contam chunks do índice. Uma issue ou um PR apagado no GitHub "
        "continua no índice: a coleta por data de atualização não vê a remoção."
    )


historico()
