"""Minha conta › Sair: encerra a sessão do login Google (SPEC-014, SPEC-030).

Só entra na navegação no modo Google; no modo local não há sessão a encerrar.
"""

import streamlit as st

st.logout()
