"""Página de chat mínima da fatia vertical (RF06 parcial, RF12).

Rodar com `uv run streamlit run src/rag_fabrica/app/main.py`. A interface só
chama casos de uso, montados pela composição (RNF01).
"""

import streamlit as st

from rag_fabrica import composicao
from rag_fabrica.dominio import Resposta


@st.cache_resource(max_entries=1)
def servicos() -> composicao.ServicosApp:
    return composicao.montar_app(composicao.carregar_configuracao())


def fontes_em_markdown(resposta: Resposta) -> str:
    linhas = [
        f"{n}. [{f.repositorio.nome_completo} · `{f.caminho}` "
        f"L{f.linha_inicial}–L{f.linha_final}]({f.permalink()})"
        for n, f in enumerate(resposta.fontes, start=1)
    ]
    return "\n".join(linhas)


def mostrar(mensagem: dict) -> None:
    with st.chat_message(mensagem["papel"]):
        st.markdown(mensagem["texto"])
        resposta = mensagem.get("resposta")
        if resposta and resposta.fontes:
            if not resposta.fontes_citadas:
                st.caption("O modelo não citou trechos; estas são as fontes consultadas.")
            st.markdown(fontes_em_markdown(resposta))


st.set_page_config(page_title="RAG da Fábrica", page_icon=":material/forum:")
st.title("RAG da Fábrica")

try:
    casos = servicos()
except composicao.ConfiguracaoInvalida as erro:
    st.error(str(erro), title="Configuração incompleta")
    st.stop()

repositorios = casos.listar_repositorios()
if not repositorios:
    st.info(
        "Nenhum repositório ingerido. Rode `uv run rag-worker ingerir owner/repo` e recarregue.",
        title="Índice vazio",
    )
    st.stop()

por_nome = {r.repositorio.nome_completo: r for r in repositorios}
escolhidos = st.multiselect("Repositórios", list(por_nome), default=list(por_nome))

if "mensagens" not in st.session_state:
    st.session_state.mensagens = []

for mensagem in st.session_state.mensagens:
    mostrar(mensagem)

if pergunta := st.chat_input("Pergunte sobre os repositórios", disabled=not escolhidos):
    pedido = {"papel": "user", "texto": pergunta}
    st.session_state.mensagens.append(pedido)
    mostrar(pedido)
    with st.spinner("Buscando nos repositórios..."):
        resposta = casos.responder(pergunta, [por_nome[n] for n in escolhidos])
    retorno = {"papel": "assistant", "texto": resposta.texto, "resposta": resposta}
    st.session_state.mensagens.append(retorno)
    mostrar(retorno)
