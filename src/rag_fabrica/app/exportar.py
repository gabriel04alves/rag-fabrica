"""Exportar a conversa em JSON, com as mensagens e as fontes clicáveis (RF20).

A seção do diálogo "Opções da conversa" (`menu_conversa.py`). O arquivo só é montado no clique:
`abrir_conversa` confere o dono no núcleo, e o JSON sai sem o pseudônimo nem os votos (RNF04).
"""

from datetime import datetime

import streamlit as st

from rag_fabrica import composicao
from rag_fabrica.app.formatters import conversa_em_json, nome_do_arquivo
from rag_fabrica.composicao import FUSO
from rag_fabrica.dominio import Conversa, Usuario


def secao(casos: composicao.ServicosApp, usuario: Usuario, conversa: Conversa) -> None:
    """O botão que baixa a conversa em `.json`."""
    st.markdown(":material/download: **Exportar**")
    st.caption("Baixa a conversa inteira, com as fontes de cada resposta, num arquivo JSON.")
    url = st.context.url  # lido agora: o arquivo é montado fora do rerun

    def montar() -> str:
        _, mensagens = casos.abrir_conversa(usuario, conversa.id)
        return conversa_em_json(conversa, mensagens, url, datetime.now(FUSO))

    st.download_button(
        "Exportar .json", data=montar, file_name=nome_do_arquivo(conversa), mime="application/json",
        icon=":material/download:", on_click="ignore",
    )
