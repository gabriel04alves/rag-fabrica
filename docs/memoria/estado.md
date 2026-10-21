# Estado do projeto

**Atualizado em:** 2026-10-21

## Agora

- Fase: implementação.
- **SPEC-018** (feedback nas respostas): tarefas concluídas em 2026-10-21 na branch `feat/018-feedback` ([`ativas/`](../specs/ativas/018-feedback.md), [PR #26](https://github.com/gabriel04alves/rag-fabrica/pull/26) em rascunho). 747 testes e 6 contratos passam.
  - Verificada em `e3858ad`, com o passo manual feito pelo humano. A revisão acadêmica (`49cacc0`) pediu a tarefa 7: o Admin › Painel mostra as respostas avaliadas, a taxa de votos positivos e quantas têm comentário, sem o texto do comentário nem quem votou. Feita em `aefc1f9`; falta verificar de novo.
  - O comentário livre, só com segredos mascarados, foi aceito como delimitação.
  - Migração 15 (`feedback`): o app local pede de novo o aceite do termo, que agora está na versão 2.
  - Plano: `st.feedback` com polegar e comentário opcional em cada resposta, inclusive na abstenção. A tabela `feedback` tem o `consulta_id` como chave (migração 15), e votar de novo atualiza a linha. A porta `Feedbacks` e os casos de uso `AvaliarResposta` e `FeedbackDaConversa` conferem o dono no núcleo e mascaram o comentário. O `registrar_consulta` passa a devolver o id, e a `Resposta` guarda o `consulta_id`.
  - Decisão do humano: o termo de consentimento passa a citar as avaliações e os comentários, na versão 2. Todos aceitam de novo no próximo acesso.
- **Roadmap revisado em 2026-10-21** (branch `docs/roadmap-2026-10-21`), a pedido do humano: SPEC-032 (embedder local, EmbeddingGemma 2 em CPU, Harrier-0.6b como alternativa; [ADR-0023](../adr/0023-embedder-local-embeddinggemma-2.md) Proposto), SPEC-033 (não regressão contra o Gemini, antes da SPEC-010), SPEC-034 (revisão da arquitetura, Complementos) e SPEC-035 (núcleo por FastAPI, por último no Bônus). A SPEC-027 foi reescrita para os embedders locais, e a SPEC-010 passa a depender das 032 e 033.
- **SPEC-016** (documentos técnicos por upload) foi concluída em 2026-10-21 e está em [`finalizadas/`](../specs/finalizadas/016-documentos-upload.md). O [PR #25](https://github.com/gabriel04alves/rag-fabrica/pull/25) está pronto para revisão.
  - Verificada duas vezes (`dd05829` e `53ce5c7`): 711 testes, 6 contratos e os passos manuais de envio, citação, vários arquivos, versão nova e remoção.
  - O admin envia PDF com texto, DOCX e Markdown, com classe A2 ou A4 ([ADR-0022](../adr/0022-classe-a4-pelo-upload.md), Proposto) e descrição opcional. O worker indexa e remove por job; Admin › Documentos edita, envia versão nova e remove. Dependência nova: `pypdf`, só no adaptador.
  - Revisada: três pendências novas (documentos fora do congelamento da avaliação, permissão por projeto nos documentos e cota de embedding) e a classe A4 levada ao orientador.
  - A pendência do RF04 foi fechada pelo humano: o upload aceita as classes A2 e A4, e a classe A4 só entra por ele ([ADR-0022](../adr/0022-classe-a4-pelo-upload.md), Proposto). A skill e a delimitação do Cap. 3 precisam acompanhar.
  - Plano: tabelas `documentos` e `documentos_projetos` (migração 13), uma collection de documentos filtrada pelo `documento_id`, portas `Documentos`, `ArmazemDocumentos` e `Extrator`, job `documento` no worker e a citação com nome e página (PDF) ou seção (DOCX e Markdown), com link para uma página oculta do app.
  - O app passa a gravar o original em `bruto/documentos/`; o Chroma continua só com o worker. Dependência nova: `pypdf`, só no adaptador.
- **SPEC-014** (acesso: login Google, papéis e consentimento) foi concluída em 2026-10-21 e está em [`finalizadas/`](../specs/finalizadas/014-acesso-bolsistas.md). O [PR #24](https://github.com/gabriel04alves/rag-fabrica/pull/24) está pronto para revisão.
  - Verificada em `07b0259` e `36a96e7`: 594 testes, 6 contratos, Compose com `RAG_LOGIN=google` e os passos manuais de login e papéis em `localhost`. O login no endereço público com HTTPS (RNF10) segue pendente até haver servidor.
  - Revisada duas vezes: a skill passou a tratar o RF11 como incondicional (tarefa 11), e o termo de consentimento provisório foi levado ao orientador (nenhum bolsista usa o app antes de validá-lo).
  - Plano: `st.login` com Google pelo lançador `app/servidor.py` (`st.App` com a seção `[auth]` em memória, segredo só no `.env`), tabela `usuarios` (migração 12), `Entrar` conferido no núcleo a cada rerun, termo de consentimento versionado, Admin › Usuários, Minha conta, modo local explícito (`RAG_LOGIN=local`) e segredos mascarados antes de gravar pergunta, erro e mensagens.
  - O HTTPS no endereço público fica como passo manual documentado até o servidor ser conhecido. O e-mail fica em `jobs.solicitado_por` como auditoria das ações de admin.
  - As skills `agent-browser`, `impeccable` e `skill-creator` foram versionadas nesta branch, a pedido do humano.
  - **Atenção:** sem `RAG_LOGIN` no `.env`, o app agora exige o login com Google. O `.env` desta máquina precisa de `RAG_LOGIN=local` ou das credenciais do Google, e o app sobe por `uv run streamlit run src/rag_fabrica/app/servidor.py`.
- **SPEC-009** (entrega com Docker Compose) foi concluída em 2026-10-20 e está em [`finalizadas/`](../specs/finalizadas/009-docker-compose.md). O [PR #22](https://github.com/gabriel04alves/rag-fabrica/pull/22) está pronto para revisão. Fecha o marco Núcleo.
  - Arquivos em `docker/`: imagem única para app e worker (base fixada por digest, `uv sync --locked --no-dev`, `git`, `PYTHONUNBUFFERED=1`), `.env` montado só para leitura em `/app/.env` e volume nomeado `dados`. Sobe com `docker compose -f docker/compose.yaml up --build -d`; o app fica em `127.0.0.1`, porta configurável com `RAG_PORTA`.
  - Verificada em `64af8f5`, com todos os critérios. As tarefas 8 e 9 da revisão vieram depois; por decisão do humano, o encerramento foi feito sem novo `/verificar` completo (no `b6f48da`: 516 testes, 6 contratos, CI verde, health e `docker inspect` sem chaves).
  - Revisada em duas rodadas; a skill `tcc-rag-fabrica` foi atualizada (seção 9 da arquitetura).
  - O volume `rag-fabrica_dados` desta máquina tem o inventário real e três projetos de teste (`verificacao-009`, `-009b` e `-009c`).
- **SPEC-013** (painel de uso) foi concluída em 2026-10-20 e está em [`finalizadas/`](../specs/finalizadas/013-painel-uso.md). O [PR #20](https://github.com/gabriel04alves/rag-fabrica/pull/20) está pronto para revisão. Página Admin › Painel com números do período, gráficos por dia, projeto e classe recuperada, e as consultas sem resposta sem o texto da pergunta.
  - Verificada duas vezes: a segunda, em `55aaf7d`, depois de tirar o texto da pergunta a pedido do humano. 510 testes e 6 contratos passam.
  - Revisada sem ajustes; três pendências novas: lacunas sem o texto (com o orientador), trechos da abstenção pelo limiar e RF16 na skill.
- **SPEC-029** (acompanhamento da indexação em tempo real) foi concluída em 2026-10-20 e está em [`finalizadas/`](../specs/finalizadas/029-progresso-indexacao.md). O [PR #19](https://github.com/gabriel04alves/rag-fabrica/pull/19) está pronto para revisão. O worker grava a etapa e os textos embeddados em `jobs` (migração 11); a página Admin › Repositórios mostra a coluna e a barra, e o `rag-worker ingerir` imprime o progresso no stderr.
  - Encerrada por decisão do humano com três critérios desmarcados. Revisada sem ajustes, com quatro pontos: pendências da suíte em `/mnt/c`, dos passos manuais e do checkpoint na skill, e a ordem de execução registrada no roadmap.
  - Verificação: 492 de 493 testes em `/mnt/c` (um `AppTest` estourou o tempo-limite) e 493 de 493 em 21 s em disco Linux, no mesmo commit; 6 contratos. Os passos manuais foram adiados para [`testes-manuais/`](../testes-manuais/README.md), pasta nova para os testes manuais pendentes.
- **SPEC-008** (autoria na resposta e "quem sabe sobre X") foi concluída em 2026-10-20 e está em [`finalizadas/`](../specs/finalizadas/008-autoria.md). O [PR #18](https://github.com/gabriel04alves/rag-fabrica/pull/18) está pronto para revisão.
  - Verificada: 461 testes, 6 contratos e o `fabricaTransparencia` real (30 ativos A5; 39 de 121 commits sem conta no GitHub). Encerrada por decisão do humano com o passo manual "quem trabalhou em X?" pendente.
  - Revisada sem ajustes: e-mail no texto ingerido e sugestão fora do domínio aceitos como delimitação; pendências novas para a SPEC-010 (classes em cada configuração), a skill (tabela `autoria`) e o português do ativo A5.
  - Os dados locais desta cópia estão desatualizados (catálogo antes da migração 9, só o `fabricaNeeds_backEnd` indexado).
- **SPEC-007** (chat conversacional com escopo e abstenção) foi concluída em 2026-10-19 e está em [`finalizadas/`](../specs/finalizadas/007-chat-conversacional.md). O [PR #16](https://github.com/gabriel04alves/rag-fabrica/pull/16) está pronto para revisão.
  - Verificada em três rodadas. A primeira falhou na abstenção real: a distância cosseno não separa a pergunta sobre projeto inexistente (0,365) das legítimas (até 0,371). A correção pôs duas vias, o limiar 0,40 e o marcador `SEM_EVIDENCIA` do modelo, com a origem em `consultas.origem_abstencao`. 429 testes e 6 contratos passam.
  - Revisada duas vezes: citação em lista corrigida, e três pendências novas (calibração do limiar sem vazamento para o golden, registro do comportamento fixo do prompt e o RF14 desatualizado na skill).
  - O banco local está na migração 10 e no perfil v2 (limiar 0,40).
- **SPEC-006** (perfil versionado e registro de consultas) foi concluída em 2026-10-19 e está em [`finalizadas/`](../specs/finalizadas/006-perfil-consultas.md). O [PR #15](https://github.com/gabriel04alves/rag-fabrica/pull/15) está pronto para revisão.
  - Verificada: 374 testes, 6 contratos e o passo manual de Sincronizar e Reindexar herdado da SPEC-005, com o `fabricaNeeds_backEnd`. Uma consulta real gravou perfil, modelo, embedder, tokens (2.084 e 316), 15,1 s e o usuário pseudônimo.
  - Revisada sem ajustes; quatro pendências novas: perfil fixo na avaliação (SPEC-010), campos que faltam em `consultas` (SPEC-007, 010 e 013), segredo na pergunta e no erro (SPEC-007 ou 014) e id cru em `jobs` (SPEC-014).
  - O app agora exige `RAG_SAL_PSEUDONIMO` no `.env`.
- **SPEC-005** (gestão dos repositórios: estado e ações por `jobs`) foi concluída em 2026-10-18 e está em [`finalizadas/`](../specs/finalizadas/005-gestao-repositorios.md). O [PR #12](https://github.com/gabriel04alves/rag-fabrica/pull/12) está pronto para revisão.
  - Encerrada por decisão do humano com dois critérios sem o passo manual (Reindexar e Sincronizar), que parou na cota diária de embedding. 321 testes e 6 contratos passam. O passo manual ficou como pendência herdada na SPEC-006.
  - Revisada: pausa insuficiente para congelar o índice da avaliação (pendência da SPEC-010) e a tela de progresso da indexação (virou a SPEC-029).
- **SPEC-028** (gestão dos projetos: renomear, editar repositórios e remover) foi concluída em 2026-10-18 e está em [`finalizadas/`](../specs/finalizadas/028-gestao-projetos.md). O [PR #14](https://github.com/gabriel04alves/rag-fabrica/pull/14) está pronto para revisão.
  - Verificada: 286 testes, 6 contratos e o passo manual no app.
  - Revisada sem ajustes; a pendência "Escopo do golden e da rodada" vai para as SPEC-004 e 010.
- **SPEC-024** (arquivos de todos os ramos) foi concluída em 2026-10-18 e está em [`finalizadas/`](../specs/finalizadas/024-todos-os-ramos.md). O [PR #10](https://github.com/gabriel04alves/rag-fabrica/pull/10) está pronto para revisão.
  - Verificada em três rodadas. A primeira parou na cota diária do `gemini-embedding-001`, o que levou à troca para o `gemini-embedding-2` (ADRs 0020 e 0021, aceitos). A segunda e a terceira passaram em todos os critérios: 274 testes, 6 contratos e o `FabricaAD_backend` real com 281 chunks de código, nenhum no `main`.
  - Revisada duas vezes. A primeira deixou a tarefa 13 (arquivos distintos para a métrica C1); as demais decisões viraram pendências para a SPEC-007 e critérios nas SPEC-004, 006 e 012.
- A `v0.1.0` foi publicada na `main` (PR #9), com o marco Fatia vertical.
- **SPEC-003** (ingestão completa: classe A3, classificação e segredos) foi concluída em 2026-10-18 e está em [`finalizadas/`](../specs/finalizadas/003-ingestao-completa.md). O [PR #7](https://github.com/gabriel04alves/rag-fabrica/pull/7) está pronto para revisão.
  - Verificada em três rodadas. A terceira passou em todos os critérios: 251 testes, 6 contratos e o `fabricaTransparencia` real com 195 chunks, 155 deles da classe A3. A pergunta de "por quê" foi respondida citando commit, issue e PR.
  - Revisada sem ajustes. As decisões abriram pendências (data de coleta e cota diária de embeddings), uma lacuna na skill e o dado da classe A3 para o orientador.
- O roadmap revisado (PR #8, SPEC-025 nova) foi integrado à `dev`.
- **SPEC-002** (inventário da organização e projetos) foi concluída em 2026-10-18 e está em [`finalizadas/`](../specs/finalizadas/002-inventario-projetos.md). O [PR #5](https://github.com/gabriel04alves/rag-fabrica/pull/5) está pronto para revisão.
  - Verificada: 179 testes, 6 contratos do import-linter e o inventário real dos 46 repositórios da `fabricadesoftware-ifc`, com as pontas de 576 ramos.
  - Revisada três vezes; as decisões abriram pendências para o orientador (classe A3 fraca), para o ADR-0017 (todos os ramos) e para o acesso do token aos privados.
- **SPEC-001** (fatia vertical) foi concluída e integrada à `dev` (PR #3), assim como o roadmap revisado (PR #4).
- O código fica em `src/rag_fabrica/`: domínio, portas, aplicação (`ingerir`, `responder`), adaptadores (git, GitHub, Chroma, Gemini, SQLite), composição, app Streamlit e o worker `rag-worker`.

## Próximo passo

O roadmap de 2026-10-21 foi integrado à `dev` (PR #27) e trazido para a `feat/018-feedback`.

A ordem de execução segue o ambiente e a aplicabilidade, com a avaliação no fim ([`specs/README.md`](../specs/README.md), "Ordem de execução").

1. `/verificar` da SPEC-018 (de novo, pela tarefa 7), depois `/revisar` e `/pr`.
2. Revisão do PR #25 (e do #24, se ainda aberto) e `/merge`.
3. Aceitar o ADR-0023 e `/plano 032` (embedder local), que vem antes do congelamento do índice avaliado (SPEC-010).
4. `/plano 030` (revisão de estilo e usabilidade), pedido do humano. Cede a vez se a avaliação não puder começar até 2026-10-27.
5. Levar ao orientador a pendência das lacunas sem o texto da pergunta (objetivo 6).
6. Em paralelo, com o humano e o orientador: escolher os três projetos, fechar Gerador, Juiz do RAGAS, RF08, Golden e classe A3 fraca até cerca de 2026-10-25, e começar a escrever as perguntas do golden.
7. Passos manuais pendentes em [`testes-manuais/`](../testes-manuais/README.md), quando o ambiente permitir. O da SPEC-008 precisa fechar antes da SPEC-012.
8. O fluxo de avaliação: SPEC-004 (golden), 010 (rodada congelada), 031 (métricas sem juiz), 011 e 012, a começar até 2026-10-27. Se não começar, rever o marco de 2026-11-01.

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
| 2026-10-18 | SPEC-002 concluída |
| 2026-10-18 | Roadmap revisado: ADR-0017 aceito, SPEC-024 (todos os ramos) depois da 003; ajustes nas 003, 004, 005 e 015 |
| 2026-10-18 | SPEC-003 (ingestão completa) planejada e aprovada |
| 2026-10-18 | SPEC-003: tarefas concluídas (domínio, segredos, classificação, commits, issues e PRs, prata, citação, worker) |
| 2026-10-18 | SPEC-003 verificada: oito critérios passaram; a ingestão real falhou na cota de embeddings |
| 2026-10-18 | SPEC-003: segunda verificação, mesma falha (cota de embeddings); índice do `fabricaTransparencia` ainda é anterior à SPEC-003 |
| 2026-10-18 | SPEC-003: tarefa 11 concluída (espera da cota de embeddings no 429) |
| 2026-10-18 | SPEC-003 verificada: todos os critérios passaram (terceira rodada, `fabricaTransparencia` com 155 chunks da classe A3) |
| 2026-10-18 | SPEC-003 revisada: sem ajustes; pendências novas (data de coleta, cota diária) e dado da classe A3 levado ao orientador |
| 2026-10-18 | Roadmap revisado: SPEC-025 (linha do tempo e perguntas de histórico) nova; SPEC-008 com a autoria de commits, PRs e revisões pelo handle |
| 2026-10-18 | SPEC-003 concluída |
| 2026-10-18 | Roadmap revisado: SPEC-026 (modelos de geração com fallback para a Groq) e SPEC-027 (provedor de embeddings trocável: Mistral e Ollama) novas, depois da 006; ADRs 0018 e 0019 propostos; o modelo sai da SPEC-017, e a SPEC-023 reaproveita o perfil de indexação |
| 2026-10-18 | Tag `v0.1.0` na `main` (PR #9): marco Fatia vertical |
| 2026-10-18 | SPEC-024 (arquivos de todos os ramos) planejada e aprovada |
| 2026-10-18 | SPEC-024: tarefas concluídas (domínio, leitura por ramo, prata, embedding deduplicado, Chroma, SQLite, worker, docs e custo medido) |
| 2026-10-18 | SPEC-024: troca para o `gemini-embedding-2` (ADRs 0020 e 0021 aceitos), segunda verificação com todos os critérios e revisão acadêmica com a tarefa 13 |
| 2026-10-18 | SPEC-024 concluída |
| 2026-10-18 | Roadmap revisado: SPEC-028 (gestão dos projetos) e SPEC-029 (acompanhamento da indexação) novas, no Núcleo |
| 2026-10-18 | SPEC-028 (gestão dos projetos) planejada e aprovada |
| 2026-10-18 | SPEC-028: tarefas concluídas (porta, SQLite, casos de uso, página de admin, docs) |
| 2026-10-18 | SPEC-028 verificada e revisada, sem ajustes |
| 2026-10-18 | SPEC-028 concluída |
| 2026-10-18 | SPEC-005 (gestão dos repositórios) planejada e aprovada |
| 2026-10-18 | SPEC-005: tarefas concluídas (domínio, SQLite, Chroma, portas, casos de uso, worker, composição, página Admin › Repositórios e docs) |
| 2026-10-18 | SPEC-005 concluída, com o passo manual de Reindexar e Sincronizar herdado pela SPEC-006 |
| 2026-10-19 | SPEC-006 (perfil versionado e registro de consultas) planejada e aprovada |
| 2026-10-19 | SPEC-006: tarefas 1 a 9 concluídas (perfil, portas, SQLite, casos de uso, `responder`, pseudônimo, composição, chat e docs) |
| 2026-10-19 | SPEC-006 verificada (374 testes, passo manual da SPEC-005 com o `fabricaNeeds_backEnd`) e revisada, sem ajustes; quatro pendências novas |
| 2026-10-19 | SPEC-006 concluída |
| 2026-10-19 | SPEC-007 concluída |
| 2026-10-19 | Roadmap revisado: SPEC-029 para Complementos, SPEC-026 e 027 para Avaliação, critérios de calibração e de registro nas SPEC-004 e 010 |
| 2026-10-20 | SPEC-008 verificada (passo manual pendente) e revisada, sem ajustes |
| 2026-10-20 | SPEC-008 concluída |
| 2026-10-20 | SPEC-029 (acompanhamento da indexação) planejada e aprovada, com o progresso também na CLI |
| 2026-10-20 | SPEC-029: tarefas concluídas (domínio, fila e migração 11, `Ingerir`, execução, fronteira, CLI, página e docs) |
| 2026-10-20 | SPEC-029 concluída: verificada (493 testes em disco Linux), revisada sem ajustes e encerrada com os passos manuais em `testes-manuais/` |
| 2026-10-20 | SPEC-013 concluída: verificada duas vezes (a segunda sem o texto da pergunta no painel), revisada sem ajustes e com a decisão do objetivo 6 levada ao orientador |
| 2026-10-20 | Roadmap revisado: SPEC-030 (revisão de estilo e usabilidade) nova; SPEC-010 dividida, com a SPEC-031 (métricas sem juiz); SPEC-004 para Avaliação; SPEC-026 e 027 para Complementos |
| 2026-10-20 | SPEC-009 concluída: entrega com Docker Compose; marco Núcleo fechado |
| 2026-10-20 | Tag `v0.2.0` na `main` (PR #23): marco Núcleo |
| 2026-10-20 | SPEC-014 (login Google, papéis e consentimento) planejada e aprovada, sem depender da pendência do CEP |
| 2026-10-20 | SPEC-014: tarefas concluídas (domínio, `usuarios`, `Entrar`, segredos mascarados, composição, lançador `st.App`, sessão, Usuários, Minha conta, Compose e docs) |
| 2026-10-21 | SPEC-014 concluída |
| 2026-10-21 | SPEC-016 (documentos por upload) planejada e aprovada; pendência do RF04 fechada com as classes A2 e A4 (ADR-0022 proposto) |
| 2026-10-21 | SPEC-016: tarefas concluídas (domínio, portas, SQLite, extrator, Chroma, casos de uso, worker, `responder`, composição, interface e docs) |
| 2026-10-21 | SPEC-016: mudanças do humano concluídas (vários documentos, descrição, versão nova, Admin › Documentos e remoção) |
| 2026-10-21 | SPEC-016 verificada duas vezes e revisada; pendências novas (congelamento, permissão e cota) e a classe A4 levada ao orientador |
| 2026-10-21 | SPEC-016 concluída |
| 2026-10-21 | SPEC-018 (feedback nas respostas) planejada e aprovada; termo de consentimento na versão 2 por decisão do humano |
| 2026-10-21 | Roadmap revisado: SPEC-032 (embedder local), 033 (não regressão), 034 (revisão da arquitetura) e 035 (FastAPI) novas; SPEC-027 reescrita; ADR-0023 proposto |
| 2026-10-21 | SPEC-018: tarefas concluídas (domínio, SQLite, casos de uso, chat, termo na versão 2 e docs) |
