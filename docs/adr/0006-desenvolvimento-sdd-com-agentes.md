# ADR-0006: Desenvolver com Claude Code e Codex guiados por specs (SDD)

- **Status:** Aceito
- **Data:** 2026-10-04
- **Requisitos:** todos
- **Origem:** [especificação](../contexto/2026-10-04-especificacao-artefato-rag.md)

## Contexto

O desenvolvimento é feito com agentes de código. Sem um contrato escrito, o agente escolhe escopo e critério de pronto por conta própria.

## Decisão

Cada entrega tem uma spec em `docs/specs/`, com os requisitos cobertos e um critério de aceite verificável. O agente lê o `AGENTS.md`, a memória e a spec antes de codar, e atualiza a memória ao terminar.

## Consequências

- O critério de aceite de cada RF vira o "pronto quando" da spec.
- Decisões tomadas durante a implementação viram ADR, não ficam só na conversa.
- Manter `docs/memoria/` em dia passa a fazer parte do trabalho.
