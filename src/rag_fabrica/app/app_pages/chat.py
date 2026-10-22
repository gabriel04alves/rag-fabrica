"""Chat com conversas salvas e escopo fixo por conversa (RF06, RF12, RF14, RF17, B3)."""

import streamlit as st

from rag_fabrica.app import sessao
from rag_fabrica.app.servicos import servicos
from rag_fabrica.dominio import (
    TAMANHO_COMENTARIO,
    AcessoNegado,
    Feedback,
    PapelMensagem,
    Resposta,
    Voto,
    separar_diagramas,
)

casos = servicos()
usuario = sessao.usuario_atual()

if "conversa_id" not in st.session_state:
    st.session_state.conversa_id = None  # None: o escopo ainda vai ser escolhido


def fontes_em_markdown(resposta: Resposta) -> str:
    # A autoria vem pelo handle do GitHub, nunca pelo nome do git (RF13, RNF04).
    linhas = [
        f"{n}. [{f.origem} · {f.rotulo()}]({f.permalink()})"
        + (f" — por {', '.join(f.autores)}" if f.autores else "")
        for n, f in enumerate(resposta.fontes, start=1)
    ]
    return "\n".join(linhas)


def avaliar(consulta_id: int, voto: Voto | None, comentario: str) -> None:
    try:
        casos.avaliar_resposta(usuario, consulta_id, voto, comentario)
    except (ValueError, AcessoNegado) as erro:
        st.toast(str(erro), icon=":material/error:")
        return
    st.toast("Avaliação registrada." if voto is not None else "Avaliação retirada.", icon=":material/check:")


def votar(consulta_id: int, comentario: str) -> None:
    # Votar de novo troca o voto e mantém o comentário; desmarcar retira os dois (RF17).
    avaliar(consulta_id, st.session_state[f"feedback-{consulta_id}"], comentario)


def avaliacao(consulta_id: int, feedback: Feedback | None) -> None:
    """Voto e comentário opcional da resposta, ligados à consulta (RF17)."""
    with st.container(horizontal=True, vertical_alignment="center"):
        st.feedback(
            "thumbs",
            key=f"feedback-{consulta_id}",
            default=feedback.voto if feedback else None,
            on_change=votar,
            args=(consulta_id, feedback.comentario if feedback else ""),
        )
        if feedback is None:
            return
        with st.popover("Comentar", icon=":material/chat:", type="tertiary"):
            with st.form(f"comentario-{consulta_id}", border=False):
                comentario = st.text_area(
                    "Comentário (opcional)",
                    value=feedback.comentario,
                    max_chars=TAMANHO_COMENTARIO,
                    placeholder="O que faltou ou ajudou nesta resposta?",
                )
                if st.form_submit_button("Enviar", icon=":material/send:"):
                    avaliar(consulta_id, feedback.voto, comentario)
                    st.rerun()


def texto_com_diagramas(texto: str) -> None:
    """Texto em markdown e diagramas mermaid; o inválido aparece como código (RF07)."""
    for segmento in separar_diagramas(texto):
        if not segmento.diagrama:
            if segmento.texto.strip():
                st.markdown(segmento.texto)
        elif segmento.valido:
            st.mermaid_chart(segmento.texto, alt="Diagrama da resposta")
        else:
            st.caption("O diagrama veio com erro de sintaxe; este é o código dele.")
            st.code(segmento.texto, language="text")


def mostrar(
    papel: str, texto: str, resposta: Resposta | None = None, feedback: Feedback | None = None
) -> None:
    with st.chat_message(papel):
        if resposta and resposta.abstencao:
            # A abstenção não é resposta: aviso próprio, sem fontes (RF14).
            st.info(texto, icon=":material/search_off:")
        else:
            texto_com_diagramas(texto)
            if resposta and resposta.fontes:
                if not resposta.fontes_citadas:
                    st.caption("O modelo não citou trechos; estas são as fontes consultadas.")
                st.markdown(fontes_em_markdown(resposta))
        # A abstenção também se avalia; as respostas de antes da SPEC-018 não têm consulta.
        if resposta and resposta.consulta_id is not None:
            avaliacao(resposta.consulta_id, feedback)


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
    votos = casos.feedback_da_conversa(usuario, conversa.id)
    for mensagem in mensagens:
        consulta_id = mensagem.resposta.consulta_id if mensagem.resposta else None
        mostrar(mensagem.papel.value, mensagem.texto, mensagem.resposta, votos.get(consulta_id))
    if pergunta := st.chat_input("Pergunte sobre o projeto"):
        mostrar(PapelMensagem.USUARIO.value, pergunta)
        perguntar(conversa.id, pergunta)
    st.stop()

projetos = {p.nome: p for p in casos.listar_projetos(usuario)}
if not projetos:
    st.info("Nenhum projeto criado. Um admin cria projetos em Admin › Projetos.", title="Sem projetos")
    st.stop()

projeto = projetos[st.selectbox("Projeto", list(projetos))]
por_nome = {r.repositorio.nome_completo: r for r in casos.escopo_do_projeto(usuario, projeto)}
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
