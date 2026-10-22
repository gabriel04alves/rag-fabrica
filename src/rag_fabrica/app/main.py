"""Ponto de entrada do app: entrada e navegação por papel (RF11, ADR-0002).

Rodar com `uv run streamlit run src/rag_fabrica/app/servidor.py`, que entrega a
configuração do login ao Streamlit. A interface só chama casos de uso, montados
pela composição (RNF01). Esconder as páginas de admin não é a barreira: o núcleo
confere o papel em cada caso de uso, e a entrada é conferida a cada execução.
"""

import streamlit as st

from rag_fabrica import composicao
from rag_fabrica.app import sessao
from rag_fabrica.app.interface import aviso_modo_local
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
        st.Page("app_pages/chat.py", title="Chat", icon=":material/forum:", default=True),
        # Fora do menu: a citação de documento leva a ela (RF12, SPEC-016).
        st.Page(
            "app_pages/documento.py",
            title="Documento",
            icon=":material/description:",
            url_path=ROTA_DOCUMENTO,
            visibility="hidden",
        ),
    ],
    # Um menu, como o Admin: o perfil e, com login Google, a saída (SPEC-030).
    "Minha conta": [st.Page("app_pages/conta.py", title="Perfil", icon=":material/account_circle:")],
}
if casos.modo_login is composicao.ModoLogin.GOOGLE:
    paginas["Minha conta"].append(st.Page("app_pages/sair.py", title="Sair", icon=":material/logout:"))
if usuario.e_admin:
    # Na ordem em que o admin monta o acervo; o Painel, de acompanhamento, no fim (SPEC-030).
    paginas["Admin"] = [
        st.Page("app_pages/inventario.py", title="Inventário", icon=":material/inventory_2:"),
        st.Page("app_pages/repositorios.py", title="Repositórios", icon=":material/database:"),
        st.Page("app_pages/projetos.py", title="Projetos", icon=":material/folder:"),
        st.Page("app_pages/documentos.py", title="Documentos", icon=":material/description:"),
        st.Page("app_pages/usuarios.py", title="Usuários", icon=":material/group:"),
        st.Page("app_pages/painel.py", title="Painel", icon=":material/monitoring:"),
    ]

st.navigation(paginas, position="top").run()
