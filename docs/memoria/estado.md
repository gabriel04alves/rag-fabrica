# Estado do projeto

**Atualizado em:** 2026-10-18

## Agora

- Fase: implementação.
- **SPEC-001** (fatia vertical): as 13 tarefas estão concluídas na branch `feat/001-fatia-vertical` ([PR #3](https://github.com/gabriel04alves/rag-fabrica/pull/3), em rascunho).
  - Há 103 testes sem rede, e os 5 contratos do import-linter passam.
  - Falta a verificação: o CI no PR e o passo manual com um repositório real.
- O código fica em `src/rag_fabrica/`: domínio, portas, aplicação (`ingerir`, `responder`), adaptadores (git, Chroma, Gemini, SQLite), composição, app Streamlit e o worker `rag-worker`.
- Pendências da primeira indexação fechadas: ADRs 0007 a 0012 aceitos; ADR-0015 (nomes da taxonomia) e ADR-0016 (permissão por projeto).

## Próximo passo

1. Criar o `.env` (`GEMINI_API_KEY`, `GEMINI_MODELO_GERADOR`, e `GITHUB_TOKEN` se o repositório for privado) e escolher um repositório pequeno e sem credenciais.
2. `/verificar` da SPEC-001: CI verde no PR, ingestão real e pergunta no app com fonte clicável e linha em `consultas`.
3. Depois da fatia: `/roadmap` para criar a spec de permissão por projeto (ADR-0016).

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
| 2026-10-18 | SPEC-001 (fatia vertical) planejada e aprovada |
| 2026-10-18 | SPEC-001: tarefas concluídas (scaffold, fronteiras, CI, ingestão, `responder`, chat) |
