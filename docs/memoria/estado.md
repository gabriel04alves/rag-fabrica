# Estado do projeto

**Atualizado em:** 2026-10-18

## Agora

- Fase: implementação.
- **SPEC-002** (inventário da organização e projetos): verificada e revisada em 2026-10-18, na branch `feat/002-inventario-projetos` ([PR #5](https://github.com/gabriel04alves/rag-fabrica/pull/5), em rascunho).
  - Inventário real: 46 repositórios da `fabricadesoftware-ifc`; só 2 issues e 25 PRs com 3 ou mais comentários (classe A3 fraca, a levar ao orientador).
  - As tarefas das duas revisões estão concluídas: commits de todos os ramos, SHA medido, mensagem para repositório vazio e ponta de cada ramo (migrações 003 a 005). 179 testes e 6 contratos passam.
  - A revisão também propôs o [ADR-0017](../adr/0017-ingerir-todos-os-ramos.md): ingerir todos os ramos e commits, a pedido do humano.
- **SPEC-001** (fatia vertical) foi concluída e integrada à `dev` (PR #3), assim como o roadmap revisado (PR #4).
- O código fica em `src/rag_fabrica/`: domínio, portas, aplicação (`ingerir`, `responder`), adaptadores (git, Chroma, Gemini, SQLite), composição, app Streamlit e o worker `rag-worker`.

## Próximo passo

1. `/pr` da SPEC-002: verificada (commit `83ebdbc`) e revisada três vezes, sem ajustes pendentes.
2. Antes da SPEC-004 (golden): escolher os três projetos com o inventário, fazer o teste decisivo da classe A3 e levar o resultado ao orientador.
3. Decidir o ADR-0017 e criar a spec de ingestão de todos os ramos com o `/roadmap`, antes ou junto da SPEC-003.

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
| 2026-10-18 | SPEC-002: tarefas concluídas (domínio, SQLite, portas, casos de uso, GitHub, worker, páginas de admin) |
| 2026-10-18 | SPEC-002 verificada (inventário real de 46 repositórios) e revisada; ADR-0017 (todos os ramos) proposto |
| 2026-10-18 | SPEC-002: tarefas da revisão concluídas (ramos, SHA, repositório vazio) |
| 2026-10-18 | SPEC-002: segunda verificação (ramos e SHA no inventário real) e segunda revisão, com uma tarefa nova (ponta de cada ramo) |
| 2026-10-18 | SPEC-002: tarefa da segunda revisão concluída (ponta de cada ramo e CSV dos ramos) |
| 2026-10-18 | SPEC-002: terceira verificação (pontas dos ramos reproduzem as contagens) e terceira revisão, sem ajustes |
