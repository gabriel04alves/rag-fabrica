"""O corpo de uma mensagem do chat, igual na conversa e na conversa compartilhada (RF07, RF12, RF14, RF20)."""

import streamlit as st

from rag_fabrica.app.components.icones import com_selos
from rag_fabrica.app.formatters import NOME_CLASSE
from rag_fabrica.dominio import Fonte, PapelMensagem, Resposta, separar_diagramas

# Ícones no tom do tema, no lugar do vermelho e do laranja padrão (SPEC-030).
AVATAR = {PapelMensagem.USUARIO.value: ":material/person:", PapelMensagem.ASSISTENTE.value: ":material/smart_toy:"}


def _origem(fonte: Fonte) -> str:
    # A organização é uma só: o nome do repositório basta e encurta o link.
    return fonte.repositorio.nome if fonte.repositorio else fonte.origem


def fontes_em_markdown(resposta: Resposta) -> str:
    # A autoria vem pelo handle do GitHub, nunca pelo nome do git (RF13, RNF04).
    linhas = [
        f"{n}. [{_origem(f)} · {f.rotulo()}]({f.permalink()}) · {NOME_CLASSE[f.classe]}"
        + (f" · por {', '.join(f.autores)}" if f.autores else "")
        for n, f in enumerate(resposta.fontes, start=1)
    ]
    return "\n".join(linhas)


def texto_com_diagramas(texto: str) -> None:
    """Texto em markdown e diagramas mermaid; o inválido aparece como código (RF07)."""
    for segmento in separar_diagramas(texto):
        if not segmento.diagrama:
            if segmento.texto.strip():
                st.markdown(com_selos(segmento.texto))
        elif segmento.valido:
            st.mermaid_chart(segmento.texto, alt="Diagrama da resposta")
        else:
            st.caption("O diagrama veio com erro de sintaxe; este é o código dele.")
            st.code(segmento.texto, language="text")


def corpo_da_mensagem(texto: str, resposta: Resposta | None = None) -> None:
    """O texto, a abstenção ou as fontes recolhidas; sem voto nem depurador."""
    if resposta and resposta.abstencao:
        # A abstenção não é resposta: aviso próprio, sem fontes (RF14).
        # No modo multiagente, ela pode ensinar o conceito geral, com o selo (ADR-0026).
        st.info(com_selos(texto), icon=":material/search_off:")
        return
    texto_com_diagramas(texto)
    if resposta and resposta.fontes:
        # Recolhidas, sem pesar mais que a resposta; os links seguem clicáveis (RF12, SPEC-030).
        with st.expander(f"Fontes ({len(resposta.fontes)})", icon=":material/link:"):
            if not resposta.fontes_citadas:
                st.caption("O modelo não citou trechos; estas são as fontes consultadas.")
            st.markdown(fontes_em_markdown(resposta))
