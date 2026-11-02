"""Admin › Resposta: temperatura, top-k, limiar e política de resposta, no perfil versionado (SPEC-017).

Salvar cria a versão seguinte do perfil; cada consulta registra a versão que a respondeu
(RF09, RNF03). As regras fixas (fonte clicável, abstenção sem evidência, segredos, português)
continuam no código e prevalecem sobre a política (RF10). A chave de cada provedor fica no
`.env`, e a página só diz se ela existe (RNF05). Quem confere o papel é o núcleo (RF11).
"""

import streamlit as st

from rag_fabrica.app import sessao
from rag_fabrica.app.components import ICONES, rotulo, tabela
from rag_fabrica.app.servicos import servicos
from rag_fabrica.app.formatters import tabela_provedores
from rag_fabrica.dominio import AcessoNegado
from rag_fabrica.dominio.perfil.parametros import DISTANCIA_MAXIMA, POLITICA_MAXIMO

casos = servicos()
usuario = sessao.usuario_atual()

st.title("Resposta")
st.caption(
    "Os parâmetros da busca e da geração e a política de resposta. Salvar cria uma versão nova do "
    "perfil, e cada consulta registra a versão que a respondeu."
)

try:
    visao = casos.configuracao_da_resposta(usuario)
except AcessoNegado as erro:
    st.error(str(erro), title="Acesso negado")
    st.stop()

if salvo := st.session_state.pop("resposta-salvo", None):
    st.toast(f"Versão {salvo} do perfil criada.", icon=ICONES["feito"])

st.subheader("Provedores", anchor=False)
st.dataframe(
    **tabela(tabela_provedores(visao.provedores)),
    alt="Provedores de geração, a variável da chave no .env e se ela está definida",
)

st.subheader("Perfil", anchor=False)
st.caption(f"Versão {visao.versao}. O modelo do perfil é {visao.modelo_perfil}; quem o escolhe é a página Modelos.")
st.page_link("app_pages/modelos.py", label="Modelos", icon=ICONES["ir"])

chave = f"resposta-{visao.versao}"  # a versão na chave: depois de salvar, os campos voltam com a gravada
with st.form(chave, border=False):
    st.number_input(
        rotulo("temperatura", "Temperatura"), min_value=0.0, max_value=2.0, step=0.1, format="%.1f",
        value=visao.temperatura, key=f"{chave}-temperatura",
        help="Quanto maior, mais variada a resposta. De 0 a 2.",
    )
    st.number_input(
        rotulo("top_k", "Top-k por collection"), min_value=1, max_value=50, step=1,
        value=visao.top_k, key=f"{chave}-top_k",
        help="Quantos trechos a busca traz de cada collection, antes de aplicar o limiar.",
    )
    st.number_input(
        rotulo("limiar", "Limiar de abstenção"), min_value=0.0, max_value=DISTANCIA_MAXIMA, step=0.01,
        format="%.2f", value=visao.limiar, key=f"{chave}-limiar",
        help="Distância máxima de um trecho para valer como evidência; acima dela, o sistema se abstém. "
        "Menor é mais exigente.",
    )
    st.text_area(
        rotulo("politica", "Política de resposta"), value=visao.politica, key=f"{chave}-politica",
        max_chars=POLITICA_MAXIMO, height=160,
        help="Texto livre, anexado às instruções depois das regras fixas. Uma pergunta sobre um tema "
        "que a política proíbe é recusada, sem fontes.",
    )
    st.caption(
        "As regras fixas prevalecem sobre a política: cada resposta cita ao menos uma fonte, o sistema "
        "se abstém sem evidência, segredos não aparecem e a resposta sai em português."
    )
    salvar = st.form_submit_button(f"Salvar como versão {visao.versao + 1}", icon=ICONES["salvar"])

if salvar:
    try:
        nova = casos.definir_configuracao(
            usuario,
            round(st.session_state[f"{chave}-temperatura"], 1),
            int(st.session_state[f"{chave}-top_k"]),
            round(st.session_state[f"{chave}-limiar"], 2),
            st.session_state[f"{chave}-politica"],
        )
    except ValueError as erro:
        st.error(str(erro), icon=ICONES["erro"])
    else:
        st.session_state["resposta-salvo"] = nova.versao
        st.rerun()
