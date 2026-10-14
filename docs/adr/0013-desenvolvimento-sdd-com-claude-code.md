# ADR-0013: Desenvolver só com Claude Code, guiado por specs (SDD)

- **Status:** Proposto
- **Data:** 2026-10-14
- **Requisitos:** todos
- **Origem:** conversa de 2026-10-14 sobre as skills do repositório; substitui o [ADR-0006](0006-desenvolvimento-sdd-com-agentes.md)

## Contexto

O ADR-0006 previa desenvolver com Claude Code e Codex. Na prática, o projeto usa só o Claude Code. As skills ficam em `.claude/skills/`, pasta que o Codex não lê. Manter os dois agentes exigiria duplicar ou espelhar a configuração sem ganho para o TCC.

## Decisão

O desenvolvimento usa só o Claude Code, guiado por specs. O resto do ADR-0006 continua valendo: cada entrega tem uma spec em `docs/specs/`, com os requisitos cobertos e um critério de aceite verificável. O agente lê o `AGENTS.md`, a memória e a spec antes de codar, e atualiza a memória ao terminar.

## Alternativas consideradas

- **Manter Claude Code e Codex:** pede espelhar as skills em `.agents/skills/` e conferir que os dois seguem as mesmas regras. Custo sem uso real.

## Consequências

- As skills e a configuração de agente ficam só em `.claude/`.
- O `AGENTS.md` continua sendo o arquivo de instruções; o nome não muda.
- Se outro agente entrar no projeto, isso pede um ADR novo.
- Ao aceitar este ADR, o ADR-0006 passa a **Substituído por ADR-0013**.
