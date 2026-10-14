# ADR-0001: Usar Streamlit 1.59 ou superior como interface

- **Status:** Aceito
- **Data:** 2026-10-04
- **Requisitos:** RF06, RF07, RF11, RNF08
- **Origem:** [especificação](../contexto/2026-10-04-especificacao-artefato-rag.md)

## Contexto

O artefato precisa de chat com histórico, renderização de markdown com mermaid, login e páginas de administração, feitos por uma pessoa dentro do prazo do TCC.

## Decisão

A interface é um app Streamlit 1.59 ou superior. Chat usa `st.chat_message` e `st.chat_input`; mermaid sai pelo `st.markdown`; login usa `st.login`; páginas por papel usam `st.navigation`.

## Alternativas consideradas

- **Gradio, Django com DRF, Vue, Astro:** avaliados no guia de stack; pedem mais esforço para o mesmo resultado.

## Consequências

- Menor esforço: chat, mermaid e login são nativos ([notas da 1.59](https://github.com/streamlit/docs/pull/1498)).
- O modelo de reexecução do Streamlit não serve para trabalho longo; por isso a ingestão vai para o worker (ADR-0005).
- A interface não pode conter regra de negócio; ela só chama casos de uso (ADR-0005).
