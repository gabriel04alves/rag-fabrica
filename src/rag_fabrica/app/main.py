"""Ponto de entrada do app: navegação por papel (RF11, parcial).

Rodar com `uv run streamlit run src/rag_fabrica/app/main.py`. A interface só
chama casos de uso, montados pela composição (RNF01). Esconder as páginas de
admin não é a barreira: o núcleo confere o papel em cada caso de uso.
"""

import streamlit as st

from rag_fabrica import composicao
from rag_fabrica.app.servicos import servicos

st.set_page_config(page_title="RAG da Fábrica", page_icon=":material/forum:")

try:
    casos = servicos()
except composicao.ConfiguracaoInvalida as erro:
    st.error(str(erro), title="Configuração incompleta")
    st.stop()

paginas = {"": [st.Page("app_pages/chat.py", title="Chat", icon=":material/forum:", default=True)]}
if casos.usuario.e_admin:
    paginas["Admin"] = [
        st.Page("app_pages/inventario.py", title="Inventário", icon=":material/inventory_2:"),
        st.Page("app_pages/projetos.py", title="Projetos", icon=":material/folder:"),
        st.Page("app_pages/repositorios.py", title="Repositórios", icon=":material/database:"),
        st.Page("app_pages/painel.py", title="Painel", icon=":material/monitoring:"),
    ]

st.navigation(paginas, position="top").run()
