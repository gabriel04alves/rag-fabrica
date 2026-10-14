# ADR-0008: Usar SQLite em modo WAL para catálogo, conversas e log

- **Status:** Proposto (assumido, confirmar)
- **Data:** 2026-10-04
- **Requisitos:** RF01, RF02, RF06, RF09, RF16, RF17
- **Origem:** [especificação](../contexto/2026-10-04-especificacao-artefato-rag.md)

## Contexto

App, worker e CLI precisam compartilhar catálogo, fila de jobs, conversas e log sem um servidor de banco.

## Decisão

SQLite em modo WAL, num arquivo único compartilhado pelos três processos.

## Consequências

- Arquivo único, sem servidor; aguenta o app e o worker juntos.
- Permite a busca híbrida com FTS5 no mesmo banco, se o bônus entrar.
