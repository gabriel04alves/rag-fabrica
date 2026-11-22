"""Conversa compartilhada: o link só leitura e a continuação numa conversa própria (RF20, ADR-0034).

Fora do menu; o link traz `t`, o token. O núcleo confere o link e a permissão no
projeto a cada abertura; a página só mostra a conversa, sem votos nem depurador,
e não diz quem a compartilhou (RNF04).
"""

import streamlit as st

from rag_fabrica.app import sessao
from rag_fabrica.app.components import AVATAR, CHAT, ICONES, corpo_da_mensagem
from rag_fabrica.app.servicos import servicos
from rag_fabrica.composicao import FUSO
from rag_fabrica.dominio import AcessoNegado

casos = servicos()
usuario = sessao.usuario_atual()

token = st.query_params.get("t", "")
if not token:
    st.error("O link da conversa está incompleto. Peça o endereço de novo a quem o enviou.", icon=ICONES["erro"])
    st.stop()

try:
    vista = casos.abrir_compartilhada(usuario, token)
except (ValueError, AcessoNegado) as erro:
    st.error(str(erro), icon=ICONES["erro"])
    st.stop()

st.title(vista.titulo)
st.caption(
    f":material/folder: {vista.projeto} · {', '.join(r.nome_completo for r in vista.repositorios)} · "
    f"compartilhada em {vista.compartilhada_em.astimezone(FUSO):%d/%m/%Y %H:%M}"
)
st.info("Conversa compartilhada, só para leitura. Para perguntar, continue numa conversa sua.", icon=":material/visibility:")

for mensagem in vista.mensagens:
    with st.chat_message(mensagem.papel.value, avatar=AVATAR[mensagem.papel.value]):
        corpo_da_mensagem(mensagem.texto, mensagem.resposta)

if st.button("Continuar numa conversa minha", icon=":material/add_comment:", type="primary"):
    try:
        nova = casos.continuar_compartilhada(usuario, token)
    except (ValueError, AcessoNegado) as erro:
        st.error(str(erro), icon=ICONES["erro"])
        st.stop()
    st.session_state.conversa_id = nova.id
    st.query_params.clear()
    st.switch_page(CHAT)
