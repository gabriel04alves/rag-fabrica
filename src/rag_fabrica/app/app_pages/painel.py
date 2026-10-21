"""Admin › Painel: uso do assistente, avaliações das respostas e consultas sem resposta (RF16, RF17, C4).

As abstenções apontam lacunas de documentação da Fábrica. O texto da pergunta não aparece.
"""

import streamlit as st

from rag_fabrica.app import sessao
from rag_fabrica.app.servicos import servicos
from rag_fabrica.app.tabelas import series_do_painel, tabela_sem_resposta
from rag_fabrica.dominio import AcessoNegado

PERIODOS = {"7 dias": 7, "30 dias": 30, "90 dias": 90, "Tudo": None}

casos = servicos()
usuario = sessao.usuario_atual()

st.title("Painel")

periodo = st.segmented_control("Período", list(PERIODOS), default="30 dias", required=True, key="periodo")

try:
    painel = casos.painel_de_uso(usuario, PERIODOS[periodo])
except AcessoNegado as erro:
    st.error(str(erro), title="Acesso negado")
    st.stop()


def _decimal(valor: float, casas: int = 0) -> str:
    return f"{valor:.{casas}f}".replace(".", ",")


with st.container(horizontal=True):
    st.metric("Consultas", painel.total, border=True)
    st.metric(
        "Taxa de abstenção",
        "–" if painel.taxa_abstencao is None else f"{_decimal(painel.taxa_abstencao * 100)}%",
        help="Sobre as consultas sem erro. Consultas da fatia vertical não registravam a abstenção.",
        border=True,
    )
    st.metric("Erros", painel.erros, border=True)
    st.metric(
        "Latência mediana",
        "–" if painel.mediana_latencia_ms is None else f"{_decimal(painel.mediana_latencia_ms / 1000, 1)} s",
        border=True,
    )
    st.metric(
        "Tokens medianos",
        "–"
        if painel.mediana_tokens_entrada is None
        else f"{_decimal(painel.mediana_tokens_entrada)} / {_decimal(painel.mediana_tokens_saida or 0)}",
        help="Entrada / saída do gerador, por consulta.",
        border=True,
    )

if not painel.total:
    st.info("Nenhuma consulta no período.", title="Sem dados")
    st.stop()

with st.container(horizontal=True):
    st.metric("Respostas avaliadas", painel.avaliadas, border=True)
    st.metric(
        "Votos positivos",
        "–" if painel.taxa_positiva is None else f"{_decimal(painel.taxa_positiva * 100)}%",
        help="Sobre as respostas avaliadas: utilidade percebida, não corretude.",
        border=True,
    )
    st.metric(
        "Com comentário",
        painel.comentadas,
        help="O texto dos comentários e quem votou não aparecem no painel.",
        border=True,
    )

series = series_do_painel(painel)
with st.container(border=True):
    st.subheader("Consultas por dia")
    st.bar_chart(series["dia"], x="Dia", y="Consultas", alt="Consultas por dia no período")
with st.container(horizontal=True):
    with st.container(border=True):
        st.subheader("Por projeto")
        st.bar_chart(
            series["projeto"], x="Projeto", y="Consultas", horizontal=True, sort="-Consultas",
            alt="Consultas por projeto",
        )
    with st.container(border=True):
        st.subheader("Por classe recuperada")
        st.bar_chart(
            series["classe"], x="Classe", y="Consultas", sort=False,
            alt="Consultas que recuperaram ao menos um trecho de cada classe, de A1 a A5",
        )

st.subheader("Consultas sem resposta")
st.caption(
    "Abstenções do período, da mais recente. Cada uma aponta uma lacuna de documentação no "
    "projeto e no escopo consultados. O texto da pergunta não é exibido."
)
if painel.sem_resposta:
    st.dataframe(
        tabela_sem_resposta(painel.sem_resposta),
        hide_index=True,
        column_config={"Data": st.column_config.DatetimeColumn(format="DD/MM/YYYY HH:mm")},
        alt="Consultas que terminaram em abstenção, com data, projeto, escopo, classes recuperadas e via",
    )
else:
    st.caption("Nenhuma abstenção no período.")
