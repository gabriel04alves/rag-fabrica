# Estado do projeto

**Atualizado em:** 2026-10-18

## Agora

- Fase: implementação.
- **SPEC-002** (inventário da organização e projetos) está aprovada desde 2026-10-18, na branch `feat/002-inventario-projetos`, com o PR em rascunho.
  - Saiu antes da SPEC-003, a pedido do humano: não depende dela e passa a criar a tabela `jobs`.
  - No plano, os commits e contribuidores são contados por semestre e por ano, porque a Fábrica também tem bolsistas do ensino médio.
- **SPEC-001** (fatia vertical) foi concluída e integrada à `dev` (PR #3), assim como o roadmap revisado (PR #4).
- O código fica em `src/rag_fabrica/`: domínio, portas, aplicação (`ingerir`, `responder`), adaptadores (git, Chroma, Gemini, SQLite), composição, app Streamlit e o worker `rag-worker`.

## Próximo passo

1. `/implementar` da SPEC-002.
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
| 2026-10-18 | SPEC-002 (inventário e projetos) planejada e aprovada, antes da SPEC-003 |
