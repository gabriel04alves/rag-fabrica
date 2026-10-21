"""Lançador do app: `uv run streamlit run src/rag_fabrica/app/servidor.py`.

O `st.login` lê a seção `[auth]` dos segredos do Streamlit. Em vez de um
`secrets.toml` em disco, a composição monta essa seção a partir do `.env`, e o
`st.App` a entrega ao Streamlit em memória: o segredo do OAuth fica só no `.env`
(RNF05, SPEC-014). A interface em si continua no `main.py`.
"""

import streamlit as st

from rag_fabrica import composicao


def _segredos() -> dict:
    try:
        return composicao.segredos_do_login(composicao.carregar_configuracao())
    except composicao.ConfiguracaoInvalida:
        # Sobe sem login; o `main.py` monta os serviços de novo e mostra o que falta.
        return {}


app = st.App("main.py", secrets=_segredos())
