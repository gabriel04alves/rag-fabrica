"""Admin › Modelos: o modelo de cada papel e a cadeia de fallback, no perfil versionado (SPEC-026).

Salvar cria a versão seguinte do perfil; cada consulta registra a versão que a
respondeu (RNF03). A chave de cada provedor fica no `.env`, e a página só diz
se ela existe (RNF05). Quem confere o papel e o provedor é o núcleo (RF11).
"""

import streamlit as st

from rag_fabrica.app import sessao
from rag_fabrica.app.components import ICONES, rotulo, tabela
from rag_fabrica.app.servicos import servicos
from rag_fabrica.app.formatters import NOME_PAPEL_AGENTE, tabela_provedores
from rag_fabrica.dominio import AcessoNegado

casos = servicos()
usuario = sessao.usuario_atual()

st.title("Modelos")
st.caption(
    "O modelo de cada etapa da resposta e, separados por vírgula, os que entram se o anterior "
    "estiver sobrecarregado, na ordem de tentativa. Salvar cria uma versão nova do perfil; o .env "
    "só serviu de semente para a primeira, e mudá-lo agora não muda nada."
)

try:
    visao = casos.mapa_de_modelos(usuario)
except AcessoNegado as erro:
    st.error(str(erro), title="Acesso negado")
    st.stop()

if salvo := st.session_state.pop("modelos-salvo", None):
    st.toast(f"Versão {salvo} do perfil criada.", icon=ICONES["feito"])

st.subheader("Provedores", anchor=False)
st.dataframe(
    **tabela(tabela_provedores(visao.provedores)),
    alt="Provedores de geração, a variável da chave no .env e se ela está definida",
)

st.subheader("Modelo de cada papel", anchor=False)
st.caption(
    f"Perfil na versão {visao.versao}. Cada modelo é provedor:modelo; o campo vazio usa o modelo do "
    f"perfil, {visao.modelo_perfil}."
)
with st.form(f"modelos-{visao.versao}", border=False):
    for papel, cadeia in visao.papeis:
        # A chave leva a versão: depois de salvar, os campos voltam com o mapa gravado.
        st.text_input(
            rotulo("modelo", NOME_PAPEL_AGENTE[papel]),
            value=", ".join(cadeia),
            key=f"modelos-{visao.versao}-{papel.value}",
            placeholder=f"vazio: {visao.modelo_perfil}",
        )
    salvar = st.form_submit_button(f"Salvar como versão {visao.versao + 1}", icon=ICONES["salvar"])

if salvar:
    cadeias = {
        papel: [m.strip() for m in st.session_state[f"modelos-{visao.versao}-{papel.value}"].split(",") if m.strip()]
        for papel, _ in visao.papeis
    }
    try:
        nova = casos.definir_modelos(usuario, cadeias)
    except ValueError as erro:
        st.error(str(erro), icon=ICONES["erro"])
    else:
        st.session_state["modelos-salvo"] = nova.versao
        st.rerun()
