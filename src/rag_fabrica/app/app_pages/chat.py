"""Chat com escopo de projeto (RF01, RF06 parcial, RF12)."""

import streamlit as st

from rag_fabrica.app.servicos import servicos
from rag_fabrica.dominio import Resposta

casos = servicos()


def fontes_em_markdown(resposta: Resposta) -> str:
    linhas = [
        f"{n}. [{f.repositorio.nome_completo} · {f.rotulo()}]({f.permalink()})"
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


st.title("RAG da Fábrica")

projetos = {p.nome: p for p in casos.listar_projetos()}
if not projetos:
    st.info("Nenhum projeto criado. Um admin cria projetos em Admin › Projetos.", title="Sem projetos")
    st.stop()

projeto = projetos[st.selectbox("Projeto", list(projetos))]
por_nome = {r.repositorio.nome_completo: r for r in casos.escopo_do_projeto(projeto)}
if not por_nome:
    st.info(
        "Nenhum repositório deste projeto foi ingerido. Peça a ingestão em Admin › Inventário.",
        title="Projeto sem índice",
    )
    st.stop()

escolhidos = st.multiselect(
    "Repositórios", list(por_nome), default=list(por_nome), key=f"escopo-{projeto.id}"
)

if "mensagens" not in st.session_state:
    st.session_state.mensagens = []

for mensagem in st.session_state.mensagens:
    mostrar(mensagem)

if pergunta := st.chat_input("Pergunte sobre o projeto", disabled=not escolhidos):
    pedido = {"papel": "user", "texto": pergunta}
    st.session_state.mensagens.append(pedido)
    mostrar(pedido)
    try:
        with st.spinner("Buscando nos repositórios..."):
            resposta = casos.responder(casos.usuario, pergunta, [por_nome[n] for n in escolhidos])
    except ValueError as erro:
        # Recusa do núcleo, como índice de outro embedder: a mensagem orienta.
        st.error(str(erro), icon=":material/error:")
        st.stop()
    except Exception as erro:
        # A falha já ficou em `consultas`; o tipo basta para o usuário (SPEC-006).
        st.error(
            f"Não consegui responder agora ({type(erro).__name__}). Tente de novo em instantes.",
            icon=":material/error:",
        )
        st.stop()
    retorno = {"papel": "assistant", "texto": resposta.texto, "resposta": resposta}
    st.session_state.mensagens.append(retorno)
    mostrar(retorno)
