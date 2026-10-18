"""Casos de uso do app, montados uma vez pela composição (RNF01)."""

import streamlit as st

from rag_fabrica import composicao


@st.cache_resource(max_entries=1)
def servicos() -> composicao.ServicosApp:
    return composicao.montar_app(composicao.carregar_configuracao())
