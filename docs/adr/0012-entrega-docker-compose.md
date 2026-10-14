# ADR-0012: Entregar via Docker Compose

- **Status:** Proposto (assumido, confirmar)
- **Data:** 2026-10-04
- **Requisitos:** RNF07, RNF10
- **Origem:** [especificação](../contexto/2026-10-04-especificacao-artefato-rag.md)

## Contexto

O artefato precisa subir numa máquina da Fábrica, sem nuvem própria. tept e AWS foram removidos.

## Decisão

App e worker sobem por Docker Compose, com volumes para ChromaDB, SQLite e a camada bruta.

## Consequências

- Sobe numa máquina limpa com um comando.
- Com bolsistas, ainda falta resolver HTTPS no endereço público (RNF10).
