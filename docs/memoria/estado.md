# Estado do projeto

**Atualizado em:** 2026-10-14

## Agora

- Fase: especificação concluída; nenhum código escrito.
- O repositório tem só documentação, a configuração do agente (`.claude/`) e o `.python-version` (3.13). Está no GitHub (privado), com `main` e `dev`.
- A especificação de 2026-10-04 foi distribuída em `docs/` (arquitetura, requisitos, ADRs) e o original está em `docs/contexto/`.
- O fluxo de entrega está definido: commands em `.claude/commands/` e guias em `docs/processo/` (ADR-0014 proposto).
- Roadmap planejado na branch `docs/roadmap-2026-10-14`: 21 specs `Rascunho` em `docs/specs/backlog/`, nos marcos Fatia vertical, Núcleo, Avaliação, Complementos e Bônus. A escolha dos projetos para ingestão fica na interface (SPEC-002).

## Próximo passo

1. `/pr` e `/merge` do roadmap (`docs/roadmap-2026-10-14`).
2. Fechar as três pendências que bloqueiam a SPEC-001 (ver `pendencias.md`): escolhas assumidas (aceitar ou ajustar os ADRs 0007 a 0012), nome das classes da taxonomia e repositórios privados.
3. `/plano 001`: fatia vertical.

## Prazos conhecidos

- 2026-10-18: marco Fatia vertical (uma pergunta de "por quê" respondida com citação; catálogo com contagem por classe).
- 2026-10-25: data-limite para o núcleo fechar e a busca híbrida entrar como bônus.
- 2026-11-01: marco Avaliação (tabela de resultados das quatro configurações).
- Meados de novembro de 2026: texto final com o orientador.

## Histórico

| Data | Marco |
| --- | --- |
| 2026-10-04 | Especificação do artefato escrita |
| 2026-10-14 | Estrutura `docs/` criada para o desenvolvimento com agentes |
| 2026-10-14 | Guia de uso das skills de `.claude/skills/` adicionado ao `AGENTS.md` |
| 2026-10-14 | Codex retirado dos documentos; ADR-0013 proposto para substituir o 0006 |
| 2026-10-14 | Repositório publicado no GitHub (privado) |
| 2026-10-14 | Fluxo de entrega por commands, GitFlow e revisão acadêmica documentados; ADR-0014 proposto |
| 2026-10-14 | Roadmap planejado: 21 entregas, da fatia vertical (SPEC-001) ao bônus (SPEC-021) |
