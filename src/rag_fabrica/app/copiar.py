"""Controle de cópia local da resposta, sem enviar eventos ao servidor."""

import streamlit as st

_COPIAR = st.components.v2.component(
    "copiar_resposta",
    html='''<div><button type="button" aria-label="Copiar resposta" title="Copiar resposta">
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor"
    stroke-width="1.7" aria-hidden="true"><rect x="8" y="8" width="12" height="13" rx="2"/>
    <path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3"/></svg>
    </button><span role="status" aria-live="polite"></span></div>''',
    css="""
    :host { color: var(--st-text-color); }
    div { display: flex; justify-content: flex-end; align-items: center; gap: 4px; }
    button { display: inline-flex; align-items: center; justify-content: center;
      width: 36px; height: 36px; border: 0; border-radius: 8px;
      color: inherit; background: transparent; cursor: pointer; }
    button:hover { background: var(--st-secondary-background-color); }
    button:focus-visible { outline: 2px solid var(--st-primary-color); }
    span { font: inherit; font-size: 0.8rem; }
    """,
    js="""
    export default function ({data, parentElement}) {
      const button = parentElement.querySelector('button');
      const status = parentElement.querySelector('[role="status"]');
      button.onclick = async () => {
        try {
          await navigator.clipboard.writeText(data.texto);
          status.textContent = 'Copiado!';
        } catch {
          status.textContent = 'Não foi possível copiar. Selecione e copie o texto.';
        }
      };
    }
    """,
)


def copiar_resposta(texto: str, *, key: str) -> None:
    """Copia o Markdown original por ação explícita no navegador."""
    _COPIAR(data={"texto": texto}, key=key, width="stretch", height="content")
