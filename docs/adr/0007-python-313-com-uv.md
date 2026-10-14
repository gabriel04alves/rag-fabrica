# ADR-0007: Usar Python 3.13, fixado com uv

- **Status:** Proposto (assumido, confirmar)
- **Data:** 2026-10-04
- **Requisitos:** RNF08
- **Origem:** [especificação](../contexto/2026-10-04-especificacao-artefato-rag.md)

## Contexto

A 3.15 só sai em 9/10 ([python.org](https://www.python.org/downloads/release/python-3150rc3/)) e a 3.14 quebra o import do ChromaDB ([issue](https://github.com/chroma-core/chroma/issues/5996)).

## Decisão

Python 3.13, declarado em `.python-version`, com dependências fixadas no `uv.lock`.

## Consequências

- Subir de versão exige confirmar que o ChromaDB importa.
