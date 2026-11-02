"""Admin › Painel: uso do assistente, avaliações das respostas e consultas sem resposta (RF16, RF17, KM B4).

As abstenções apontam lacunas de documentação da Fábrica. O texto da pergunta não aparece.
"""

import altair
import pandas
import streamlit as st

from rag_fabrica.app import sessao
from rag_fabrica.app.components import estado_vazio, rotulo, tabela
from rag_fabrica.app.servicos import servicos
from rag_fabrica.app.formatters import series_do_painel, tabela_sem_resposta
from rag_fabrica.dominio import AcessoNegado

PERIODOS = {"7 dias": 7, "30 dias": 30, "90 dias": 90, "Tudo": None}

st.set_page_config(layout="wide")

casos = servicos()
usuario = sessao.usuario_atual()

st.title("Painel")

periodo = st.segmented_control(rotulo("periodo", "Período"), list(PERIODOS), default="30 dias", required=True, key="periodo")

try:
    painel = casos.painel_de_uso(usuario, PERIODOS[periodo])
except AcessoNegado as erro:
    st.error(str(erro), title="Acesso negado")
    st.stop()

# Sem consultas, as métricas seriam só traços: o aviso vem antes delas.
if not painel.total:
    estado_vazio(
        "Sem consultas no período",
        "Ninguém perguntou nada no chat neste período. Escolha um período maior acima.",
    )
    st.stop()


def _decimal(valor: float, casas: int = 0) -> str:
    return f"{valor:.{casas}f}".replace(".", ",")


# Colunas, e não um contêiner horizontal: os cartões de cada linha ficam com a mesma largura e altura.
uso = st.columns(5)
uso[0].metric("Consultas", painel.total, border=True, height="stretch")
uso[1].metric(
    "Taxa de abstenção",
    "–" if painel.taxa_abstencao is None else f"{_decimal(painel.taxa_abstencao * 100)}%",
    help="Sobre as consultas sem erro. Consultas da fatia vertical não registravam a abstenção.",
    border=True,
    height="stretch",
)
uso[2].metric("Erros", painel.erros, border=True, height="stretch")
uso[3].metric(
    "Latência mediana",
    "–" if painel.mediana_latencia_ms is None else f"{_decimal(painel.mediana_latencia_ms / 1000, 1)} s",
    border=True,
    height="stretch",
)
uso[4].metric(
    "Tokens medianos",
    "–"
    if painel.mediana_tokens_entrada is None
    else f"{_decimal(painel.mediana_tokens_entrada)} / {_decimal(painel.mediana_tokens_saida or 0)}",
    help="Entrada / saída do gerador, por consulta.",
    border=True,
    height="stretch",
)

avaliacao = st.columns(3)
avaliacao[0].metric("Respostas avaliadas", painel.avaliadas, border=True, height="stretch")
avaliacao[1].metric(
    "Votos positivos",
    "–" if painel.taxa_positiva is None else f"{_decimal(painel.taxa_positiva * 100)}%",
    help="Sobre as respostas avaliadas: utilidade percebida, não corretude.",
    border=True,
    height="stretch",
)
avaliacao[2].metric(
    "Com comentário",
    painel.comentadas,
    help="O texto dos comentários e quem votou não aparecem no painel.",
    border=True,
    height="stretch",
)

series = series_do_painel(painel)
with st.container(border=True):
    st.subheader("Consultas por dia", anchor=False)
    # O eixo de data do `st.bar_chart` sai em inglês ("Wed 23", "October"); em dd/mm não há nome (RNF06).
    dias = pandas.DataFrame(series["dia"]).astype({"Dia": "datetime64[ns]"})
    por_dia = altair.Chart(dias).mark_bar().encode(
        x=altair.X("Dia:T", title="Dia", axis=altair.Axis(format="%d/%m")),
        y=altair.Y("Consultas:Q", title="Consultas"),
        tooltip=[altair.Tooltip("Dia:T", title="Dia", format="%d/%m/%Y"), altair.Tooltip("Consultas:Q")],
    )
    st.altair_chart(por_dia, alt="Consultas por dia no período")
por_projeto, por_classe = st.columns(2, border=True)
with por_projeto:
    st.subheader("Por projeto", anchor=False)
    st.bar_chart(
        series["projeto"], x="Projeto", y="Consultas", horizontal=True, sort="-Consultas",
        alt="Consultas por projeto",
    )
with por_classe:
    st.subheader("Por classe recuperada", anchor=False)
    st.bar_chart(
        series["classe"], x="Classe", y="Consultas", sort=False,
        alt="Consultas que recuperaram ao menos um trecho de cada classe, de A1 a A5",
    )

st.subheader("Consultas sem resposta", anchor=False)
st.caption(
    "Abstenções do período, da mais recente. Cada uma aponta uma lacuna de documentação no "
    "projeto e no escopo consultados. O texto da pergunta não é exibido."
)
if painel.sem_resposta:
    st.dataframe(
        **tabela(tabela_sem_resposta(painel.sem_resposta), "Data"),
        alt="Consultas que terminaram em abstenção, com data, projeto, escopo, classes recuperadas e via",
    )
else:
    st.caption("Nenhuma abstenção no período.")
