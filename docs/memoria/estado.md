# Estado do projeto

**Atualizado em:** 2026-10-18

## Agora

- Fase: especificação concluída; nenhum código escrito.
- O repositório tem só documentação, a configuração do agente (`.claude/`) e o `.python-version` (3.13). Está no GitHub (privado), com `main` e `dev`.
- A especificação de 2026-10-04 foi distribuída em `docs/` (arquitetura, requisitos, ADRs) e o original está em `docs/contexto/`.
- O fluxo de entrega está definido: commands em `.claude/commands/` e guias em `docs/processo/` (ADR-0014 proposto).
- Roadmap na `dev` (PR #1): 21 specs `Rascunho` em `docs/specs/backlog/`, nos marcos Fatia vertical, Núcleo, Avaliação, Complementos e Bônus. A escolha dos projetos para ingestão fica na interface (SPEC-002).
- Branch `docs/decisoes-2026-10-18`: fecha as três pendências que bloqueavam a SPEC-001. Os ADRs 0007 a 0012 foram aceitos. O ADR-0015 define os nomes das classes no `Enum`, e o ADR-0016 cria a permissão por projeto (aberto ou restrito, atribuída pelo admin).

## Próximo passo

1. `/pr` e `/merge` da branch `docs/decisoes-2026-10-18`.
2. `/plano 001`: fatia vertical, já sem bloqueio.
3. `/roadmap`: criar a spec de permissão por projeto, depois da SPEC-014 e no marco Complementos, e tirar "permissão por projeto" do "Fora do escopo" das SPEC-002 e SPEC-014 (ADR-0016).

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
| 2026-10-18 | Pendências da primeira indexação fechadas: ADRs 0007 a 0012 aceitos; ADR-0015 (nomes da taxonomia) e ADR-0016 (permissão por projeto) |
