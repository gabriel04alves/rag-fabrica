"""Ponto de entrada do app: entrada e navegação por papel (RF11, ADR-0002).

Rodar com `uv run streamlit run src/rag_fabrica/app/servidor.py`, que entrega a
configuração do login ao Streamlit. A interface só chama casos de uso, montados
pela composição (RNF01). Esconder as páginas de admin não é a barreira: o núcleo
confere o papel em cada caso de uso, e a entrada é conferida a cada execução.
"""

import streamlit as st

from rag_fabrica import composicao
from rag_fabrica.app import sessao
from rag_fabrica.app.interface import CHAT, PAGINAS_ADMIN, PERFIL, aviso_modo_local, menus_da_barra
from rag_fabrica.app.servicos import servicos
from rag_fabrica.dominio import ROTA_DOCUMENTO

# Centrado por padrão a cada execução; as páginas de tabela larga pedem o largo (SPEC-030).
st.set_page_config(page_title="RAG da Fábrica", page_icon=":material/forum:", layout="centered")

try:
    casos = servicos()
except composicao.ConfiguracaoInvalida as erro:
    st.error(str(erro), title="Configuração incompleta")
    st.stop()

usuario = sessao.entrar(casos)

if casos.modo_login is composicao.ModoLogin.LOCAL:
    aviso_modo_local()

paginas = {
    "": [
        st.Page(CHAT, title="Chat", icon=":material/forum:", default=True),
        # Fora do menu: a citação de documento leva a ela (RF12, SPEC-016).
        st.Page(
            "app_pages/documento.py",
            title="Documento",
            icon=":material/description:",
            url_path=ROTA_DOCUMENTO,
        ),
    ],
    "Minha conta": [st.Page(PERFIL, title="Perfil", icon=":material/account_circle:")],
}
if usuario.e_admin:
    # Na ordem em que o admin monta o acervo (o inventário fica em Repositórios); o Painel no fim.
    paginas["Admin"] = [st.Page(c, title=titulo, icon=icone) for c, titulo, icone in PAGINAS_ADMIN]

# A navegação é a da barra lateral, como nas interfaces de chat conhecidas (SPEC-030):
# o chat desenha as conversas e os menus; nas outras páginas, o main desenha a volta e os menus.
pagina = st.navigation(paginas, position="hidden")
if pagina.title != "Chat":
    with st.sidebar:
        st.page_link(CHAT, label="Voltar ao chat", icon=":material/forum:")
        menus_da_barra(
            sessao.nome_atual(), usuario.e_admin, casos.modo_login is composicao.ModoLogin.GOOGLE
        )
pagina.run()
