# Estado do projeto

**Atualizado em:** 2026-10-18

## Agora

- Fase: implementação.
- **SPEC-001** (fatia vertical) foi concluída em 2026-10-18 e está em [`finalizadas/`](../specs/finalizadas/001-fatia-vertical.md). O [PR #3](https://github.com/gabriel04alves/rag-fabrica/pull/3) está pronto para revisão.
  - Está verificada: 103 testes, 5 contratos do import-linter, CI verde e ingestão real de `fabricadesoftware-ifc/fabricaTransparencia`.
  - Está revisada, sem ajustes.
- O código fica em `src/rag_fabrica/`: domínio, portas, aplicação (`ingerir`, `responder`), adaptadores (git, Chroma, Gemini, SQLite), composição, app Streamlit e o worker `rag-worker`.
- Roadmap revisado em 2026-10-18 (branch `docs/roadmap-2026-10-18`):
  - a SPEC-003 vem antes da 002, e o marco Fatia vertical passa para 2026-10-21;
  - SPEC-022 (permissão por projeto) e SPEC-023 (chunking configurável pelo admin, com guia) entram em Complementos.

## Próximo passo

1. `/pr` e `/merge` do roadmap revisado (`docs/roadmap-2026-10-18`).
2. `/plano 003`: ingestão completa (classe A3, classificação e segredos), que fecha o marco Fatia vertical em 2026-10-21.

## Prazos conhecidos

- 2026-10-21 (era 2026-10-18): marco Fatia vertical (uma pergunta de "por quê" respondida com citação; catálogo com contagem por classe).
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
| 2026-10-18 | SPEC-001 (fatia vertical) planejada e aprovada |
| 2026-10-18 | SPEC-001: tarefas concluídas (scaffold, fronteiras, CI, ingestão, `responder`, chat) |
| 2026-10-18 | SPEC-001 concluída |
| 2026-10-18 | Roadmap revisado: SPEC-003 antes da 002, Fatia vertical em 2026-10-21, SPEC-022 e 023 novas |
