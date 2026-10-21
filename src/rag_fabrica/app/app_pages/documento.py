"""Página da citação de documento: o texto mascarado da parte citada (RF12, RF18).

Fora do menu; o link da fonte traz `id` e `parte`. O original, sem máscara,
só o admin baixa.
"""

import streamlit as st

from rag_fabrica.app import sessao
from rag_fabrica.app.servicos import servicos
from rag_fabrica.app.tabelas import ROTULO_CLASSE_DOCUMENTO
from rag_fabrica.dominio import AcessoNegado

casos = servicos()
usuario = sessao.usuario_atual()

try:
    documento_id = int(st.query_params.get("id", ""))
    pedida = int(st.query_params.get("parte", "1"))
except ValueError:
    st.error("O link do documento está incompleto.", icon=":material/error:")
    st.stop()

try:
    documento, partes = casos.abrir_documento(usuario, documento_id)
except (ValueError, AcessoNegado) as erro:
    st.error(str(erro), icon=":material/error:")
    st.stop()

st.title(documento.nome)
st.caption(
    f"{ROTULO_CLASSE_DOCUMENTO.get(documento.classe, documento.classe.value)} · "
    f"{documento.formato.value} · versão {documento.versao}"
)
if documento.descricao:
    st.text(documento.descricao)
if usuario.e_admin:
    st.download_button(
        "Baixar o original",
        data=lambda: casos.baixar_original(usuario, documento.id),
        file_name=documento.nome,
        icon=":material/download:",
        help="O original não passa pelo filtro de segredos.",
    )

if not partes:
    st.info("O documento ainda não foi indexado pelo worker.", icon=":material/hourglass_empty:")
    st.stop()

numeros = [p.numero for p in partes]
por_numero = {p.numero: p for p in partes}
numero = st.selectbox(
    "Parte",
    numeros,
    index=numeros.index(pedida) if pedida in por_numero else 0,
    format_func=lambda n: por_numero[n].rotulo or f"parte {n}",
)
with st.container(border=True):
    # Texto do documento como dado: sem renderizar markdown nem links dele.
    st.text(por_numero[numero].texto or "(parte sem texto)")
