"""Chat com conversas salvas e escopo fixo por conversa (RF06, RF12, RF14, B3)."""

import streamlit as st

from rag_fabrica.app import sessao
from rag_fabrica.app.servicos import servicos
from rag_fabrica.dominio import AcessoNegado, PapelMensagem, Resposta

casos = servicos()
usuario = sessao.usuario_atual()

if "conversa_id" not in st.session_state:
    st.session_state.conversa_id = None  # None: o escopo ainda vai ser escolhido


def fontes_em_markdown(resposta: Resposta) -> str:
    # A autoria vem pelo handle do GitHub, nunca pelo nome do git (RF13, RNF04).
    linhas = [
        f"{n}. [{f.repositorio.nome_completo} · {f.rotulo()}]({f.permalink()})"
        + (f" — por {', '.join(f.autores)}" if f.autores else "")
        for n, f in enumerate(resposta.fontes, start=1)
    ]
    return "\n".join(linhas)


def mostrar(papel: str, texto: str, resposta: Resposta | None = None) -> None:
    with st.chat_message(papel):
        if resposta and resposta.abstencao:
            # A abstenção não é resposta: aviso próprio, sem fontes (RF14).
            st.info(texto, icon=":material/search_off:")
            return
        st.markdown(texto)
        if resposta and resposta.fontes:
            if not resposta.fontes_citadas:
                st.caption("O modelo não citou trechos; estas são as fontes consultadas.")
            st.markdown(fontes_em_markdown(resposta))


def abrir(conversa_id: int | None) -> None:
    st.session_state.conversa_id = conversa_id


def perguntar(conversa_id: int, pergunta: str) -> None:
    """Responde e recarrega a página, que redesenha o histórico a partir do banco."""
    try:
        with st.spinner("Buscando nos repositórios..."):
            casos.perguntar(usuario, conversa_id, pergunta)
    except (ValueError, AcessoNegado) as erro:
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
    st.rerun()


with st.sidebar:
    st.button(
        "Nova conversa",
        icon=":material/add_comment:",
        on_click=abrir,
        args=(None,),
        width="stretch",
        type="primary" if st.session_state.conversa_id is None else "secondary",
    )
    conversas = casos.listar_conversas(usuario)
    if conversas:
        st.caption("Conversas")
    for conversa in conversas:
        st.button(
            conversa.titulo,
            key=f"conversa-{conversa.id}",
            help=f"{conversa.projeto} · {conversa.criada_em:%d/%m/%Y %H:%M}",
            on_click=abrir,
            args=(conversa.id,),
            width="stretch",
            type="tertiary" if conversa.id != st.session_state.conversa_id else "secondary",
        )

st.title("RAG da Fábrica")

if st.session_state.conversa_id is not None:
    try:
        conversa, mensagens = casos.abrir_conversa(usuario, st.session_state.conversa_id)
    except (ValueError, AcessoNegado) as erro:
        st.session_state.conversa_id = None
        st.error(str(erro), icon=":material/error:")
        st.stop()
    # O escopo é fixo: para trocar, abre-se outra conversa (B3).
    st.caption(
        f":material/folder: {conversa.projeto} · "
        + ", ".join(r.nome_completo for r in conversa.repositorios)
    )
    for mensagem in mensagens:
        mostrar(mensagem.papel.value, mensagem.texto, mensagem.resposta)
    if pergunta := st.chat_input("Pergunte sobre o projeto"):
        mostrar(PapelMensagem.USUARIO.value, pergunta)
        perguntar(conversa.id, pergunta)
    st.stop()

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
st.caption("O escopo fica fixo na conversa; para trocá-lo, abra uma conversa nova.")

if pergunta := st.chat_input("Pergunte sobre o projeto", disabled=not escolhidos):
    mostrar(PapelMensagem.USUARIO.value, pergunta)
    try:
        nova = casos.iniciar_conversa(
            usuario, projeto.id, [por_nome[n].repositorio for n in escolhidos], pergunta
        )
    except ValueError as erro:
        st.error(str(erro), icon=":material/error:")
        st.stop()
    st.session_state.conversa_id = nova.id
    perguntar(nova.id, pergunta)
