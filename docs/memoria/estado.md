# Estado do projeto

**Atualizado em:** 2026-10-14

## Agora

- Fase: especificação concluída; nenhum código escrito.
- O repositório tem só documentação, a configuração do agente (`.claude/`) e o `.python-version` (3.13). Está no GitHub (privado), por enquanto só com a `main`.
- A especificação de 2026-10-04 foi distribuída em `docs/` (arquitetura, requisitos, ADRs) e o original está em `docs/contexto/`.
- O fluxo de entrega está definido: commands em `.claude/commands/` e guias em `docs/processo/` (ADR-0014 proposto). O roadmap ainda não foi planejado.

## Próximo passo

1. Criar a `dev` a partir da `main` e publicá-la (passo 3 da [configuração inicial](../processo/gitflow.md#configuração-inicial)).
2. Fechar as escolhas assumidas (ADRs 0007 a 0012) e as pendências que bloqueiam a primeira indexação (ver `pendencias.md`).
3. Rodar `/roadmap` para planejar as entregas. A primeira é a fatia vertical: scaffold do projeto (uv, import-linter, testes, CI), ingestão de um repositório e uma pergunta respondida com citação.

## Prazos conhecidos

- 2026-10-25: data-limite para o núcleo fechar e a busca híbrida entrar como bônus.

## Histórico

| Data | Marco |
| --- | --- |
| 2026-10-04 | Especificação do artefato escrita |
| 2026-10-14 | Estrutura `docs/` criada para o desenvolvimento com agentes |
| 2026-10-14 | Guia de uso das skills de `.claude/skills/` adicionado ao `AGENTS.md` |
| 2026-10-14 | Codex retirado dos documentos; ADR-0013 proposto para substituir o 0006 |
| 2026-10-14 | Repositório publicado no GitHub (privado) |
| 2026-10-14 | Fluxo de entrega por commands, GitFlow e revisão acadêmica documentados; ADR-0014 proposto |
