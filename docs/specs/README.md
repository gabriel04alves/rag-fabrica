# Specs (SDD)

Cada entrega do desenvolvimento tem uma spec: o contrato entre o humano e o agente sobre o que fazer, o que não fazer e quando está pronto. Uma entrega é uma spec, uma branch e um PR, e percorre os commands descritos em [`processo/fluxo-de-entrega.md`](../processo/fluxo-de-entrega.md).

## Pastas

| Pasta | Significa | Status possíveis |
| --- | --- | --- |
| [`backlog/`](backlog/) | Planejada, ainda sem branch | Rascunho, Aprovada |
| [`ativas/`](ativas/) | Com branch e PR em rascunho abertos | Rascunho, Aprovada, Em andamento |
| [`finalizadas/`](finalizadas/) | Verificada, revisada e encerrada | Concluída, Abandonada |

- As specs só mudam de pasta pelos commands, com `git mv`.
- Na `dev` só aparecem `backlog/` e `finalizadas/`; a entrega ativa está na branch dela.
- O nome é `NNN-slug.md`, com número sequencial que nunca é reaproveitado e slug sem acento. O NNN liga spec, branch e PR.

## Ciclo de uma spec

1. **Rascunho** (`backlog/`): o `/roadmap` cria a spec a partir de [`template.md`](template.md), com objetivo, requisitos, CBBs, critérios e tarefas preliminares.
2. **Plano** (`ativas/`): o `/plano` abre a branch, move a spec e preenche Plano e Tarefas.
3. **Aprovada:** o humano aprova no fim do `/plano`. O agente só implementa specs aprovadas.
4. **Em andamento:** o `/implementar` executa as tarefas, marcando cada uma e registrando desvios na própria spec.
5. **Verificada e revisada:** o `/verificar` registra a evidência de cada critério, e o `/revisar` confere a entrega contra a tese com o humano.
6. **Concluída** (`finalizadas/`): o `/pr` encerra a spec quando todos os critérios passam e a revisão acadêmica está feita. O merge leva a spec à `dev`.

**Abandonada** (`finalizadas/`): a entrega saiu do roadmap ou foi interrompida, com o motivo no Status.

Uma decisão de arquitetura que surge durante a spec vira ADR; a spec só aponta para ele.

## Regras

- Um critério de aceite é verificável: um teste, um comando ou uma checagem manual descrita passo a passo.
- Os critérios vêm do "Aceite" dos requisitos em [`requisitos/funcionais.md`](../requisitos/funcionais.md), refinados se preciso.
- Uma spec pequena é melhor que uma grande. Se passar de uns dez critérios, divida.
- "Fora do escopo" é obrigatório; é o que impede o agente de expandir a entrega.
- Toda spec cita os requisitos e os CBBs que atende: é o rastreio CBB → requisito → funcionalidade → métrica do TCC.

## Roadmap

Ordem das entregas, mantida pelos commands. O link aponta para a pasta onde a spec está.

| Ordem | Spec | Título | Requisitos | CBBs | Depende de | Marco | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | [001](finalizadas/001-fatia-vertical.md) | Fatia vertical: scaffold, um repositório e uma pergunta com citação | RF06 (parcial), RF12, RF16 (parcial), RNF01, RNF05, RNF08 | B2, Suporte | — | Fatia vertical (2026-10-18) | Concluída |
| 2 | [003](finalizadas/003-ingestao-completa.md) | Ingestão completa: issues, PRs e commits de todos os ramos, classificação e filtro de segredos | RF15, RF18, RF12, RNF02 | C1, C2 | SPEC-001 | Fatia vertical (2026-10-21) | Concluída |
| 3 | [002](finalizadas/002-inventario-projetos.md) | Inventário da organização e projetos na interface | RF01, RNF02, RNF05 | C1, B3 | SPEC-001 | Núcleo (2026-10-25) | Concluída |
| 4 | [024](finalizadas/024-todos-os-ramos.md) | Ingestão de todos os ramos: blobs deduplicados, ramo como metadado e SHA citável | RF12, RF15, RNF03, RF02 (parcial), RNF02 | C1, C2 | SPEC-002, SPEC-003 | Núcleo (2026-10-25) | Concluída |
| 5 | [005](finalizadas/005-gestao-repositorios.md) | Gestão dos repositórios: estado e ações por `jobs` | RF02, RNF02 | C1, C2 | SPEC-002, SPEC-003, SPEC-024 | Núcleo (2026-10-25) | Concluída |
| 6 | [028](finalizadas/028-gestao-projetos.md) | Gestão dos projetos: renomear, editar repositórios e remover | RF01, RF11 | B3, C1 | SPEC-002 | Núcleo (2026-10-25) | Concluída |
| 7 | [006](finalizadas/006-perfil-consultas.md) | Perfil versionado e registro de consultas | RF16, RF09 (só a versão do perfil), RNF03, RNF04, RNF09 | C4, Suporte | SPEC-001 | Núcleo (2026-10-25) | Concluída |
| 8 | [007](finalizadas/007-chat-conversacional.md) | Chat conversacional com escopo e abstenção | RF06, RF14, RF10 (regras fixas), RNF06 | B2, B3 | SPEC-002, SPEC-006 | Núcleo (2026-10-25) | Concluída |
| 9 | [008](finalizadas/008-autoria.md) | Autoria na resposta (arquivos, commits, PRs e revisões, pelo handle) e "quem sabe sobre X" | RF13, RNF04 (e a sugestão de autores na abstenção do RF14) | B4 | SPEC-007 | Núcleo (2026-10-25) | Concluída |
| 10 | [009](finalizadas/009-docker-compose.md) | Entrega com Docker Compose | RNF07 | Suporte | SPEC-002 | Núcleo (2026-10-25) | Concluída |
| 11 | [004](backlog/004-golden.md) | Golden: formato, validador, teste do A3 e primeiras perguntas | RF08 | B2, Avaliação | SPEC-002, SPEC-003, SPEC-024, `pendência: Golden` | Avaliação (2026-11-01) | Rascunho |
| 12 | [032](backlog/032-embedder-local.md) | Embedder local: EmbeddingGemma 2 em CPU, Harrier-0.6b como alternativa e reindexação | RF09, RF02, RNF02, RNF03, RNF05, RNF07 | Suporte, B2 | `pendência: ADR-0023` | Avaliação (2026-11-01) | Rascunho |
| 13 | [033](backlog/033-nao-regressao-embedder.md) | Checagem de não regressão do embedder local contra o Gemini | RF19, RF08, RNF03 | B2, Avaliação | SPEC-004, SPEC-032, `pendência: Validação do embedder sem vazamento` | Avaliação (2026-11-01) | Rascunho |
| 14 | [038](backlog/038-mapa-repositorio.md) | Mapa do repositório na ingestão: estrutura do projeto como ativo A1 citável | RF07, RF06, RF12, RF15, RF18, RNF03 | B2, C2 | SPEC-024, SPEC-019 | Avaliação (2026-11-01) | Rascunho |
| 15 | [010](backlog/010-modo-avaliacao.md) | Modo avaliação: rodada congelada nas quatro configurações | RF19, RNF03 | B2, B3, Avaliação | SPEC-004, SPEC-006, SPEC-007, SPEC-008, SPEC-032, SPEC-033, SPEC-038, `pendência: Gerador`, `pendência: Calibração do limiar sem vazamento` | Avaliação (2026-11-01) | Rascunho |
| 16 | [031](backlog/031-metricas-recuperacao.md) | Métricas sem juiz: recuperação, abstenção, latência e reprodutibilidade | RF19, RF08, RNF03, RNF09 | B2, B3, Avaliação | SPEC-010, `pendência: RF08` | Avaliação (2026-11-01) | Rascunho |
| 17 | [011](backlog/011-metricas-juiz.md) | Métricas com juiz (RAGAS) | RF19, RNF03 | B2, Avaliação | SPEC-010, `pendência: Juiz do RAGAS` | Avaliação (2026-11-01) | Rascunho |
| 18 | [012](backlog/012-metricas-cbb.md) | Métricas descritivas por CBB e recall do índice | RF15 (acurácia), RF13, RF16 | C1, C2, B4, C4 | SPEC-010, SPEC-031 | Avaliação (2026-11-01) | Rascunho |
| 19 | [013](finalizadas/013-painel-uso.md) | Painel de uso | RF16 (painel) | C4 | SPEC-002, SPEC-006 | Avaliação (2026-11-01) | Concluída |
| 20 | [014](finalizadas/014-acesso-bolsistas.md) | Acesso dos bolsistas: login Google, papéis e HTTPS | RF11, RNF04, RNF05, RNF10, RF18 | Suporte | SPEC-002, SPEC-009 | Avaliação (2026-11-01) | Concluída |
| 21 | [029](finalizadas/029-progresso-indexacao.md) | Acompanhamento da indexação em tempo real | RF02, RNF02 | C1, Suporte | SPEC-005 | Complementos | Concluída |
| 22 | [030](finalizadas/030-usabilidade-interface.md) | Revisão de estilo e usabilidade da interface | RF06, RF12, RF13, RF14, RF02, RF16, RF17, RF04, RNF06 | B2, Suporte | SPEC-007, SPEC-008, SPEC-013, SPEC-029 | Complementos | Concluída (2026-10-22) |
| 23 | [026](backlog/026-gestao-modelos.md) | Gestão dos modelos: provedores, Groq e ordem de fallback no Admin | RF09, RF11, RF19, RNF02, RNF03, RNF05 | Suporte | SPEC-002, SPEC-006, `pendência: ADR-0018` | Complementos | Rascunho |
| 24 | [027](backlog/027-provedor-embeddings.md) | Embedder trocável pelo admin (EmbeddingGemma 2, Harrier, Gemini): perfil de indexação e reindexação | RF09, RF02, RF11, RF19, RNF02, RNF03 | Suporte, B2 | SPEC-026, SPEC-032, `pendência: ADR-0019` | Complementos | Rascunho |
| 25 | [025](backlog/025-linha-do-tempo.md) | Linha do tempo e perguntas de histórico | RF15, RF12, RF06, RF08 (perguntas da classe A3) | B2, C2 | SPEC-003, SPEC-007 | Complementos | Rascunho |
| 26 | [015](backlog/015-sincronizacao-incremental.md) | Sincronização incremental e agendada | RF03 | C1 | SPEC-005, SPEC-024 | Complementos | Rascunho |
| 27 | [016](finalizadas/016-documentos-upload.md) | Documentos técnicos por upload | RF04, RF12, RF15 | C1, C2 | SPEC-002, SPEC-007, `pendência: RF04` (fechada: ADR-0022) | Complementos | Concluída |
| 28 | [017](backlog/017-perfis-politica.md) | Perfis editáveis e política de resposta | RF09, RF10 | Suporte | SPEC-002, SPEC-006, SPEC-026 | Complementos | Rascunho |
| 29 | [018](finalizadas/018-feedback.md) | Feedback nas respostas | RF17 | C4 | SPEC-007 | Complementos | Concluída |
| 30 | [019](finalizadas/019-mermaid.md) | Diagramas mermaid nas respostas | RF07 | B2 | SPEC-007 | Complementos | Concluída |
| 31 | [022](finalizadas/022-permissao-projeto.md) | Permissão por projeto | RF11 (ADR-0016), RF01, RF06, RF13 | Suporte, B3 | SPEC-002, SPEC-007, SPEC-008, SPEC-014 | Complementos | Concluída |
| 32 | [023](backlog/023-chunking-configuravel.md) | Chunking configurável pelo admin e guia de chunking | RF09, RF02, RF11, RF19 | B3, Suporte | SPEC-005, SPEC-006, SPEC-014, SPEC-027 | Complementos | Rascunho |
| 33 | [034](backlog/034-revisao-arquitetura.md) | Revisão da arquitetura: módulos por responsabilidade, acoplamento e dependências | RNF01, RNF08 | Suporte | SPEC-032 | Complementos | Rascunho |
| 34 | [020](backlog/020-busca-hibrida.md) | Busca híbrida (BM25 com vetorial) | Bônus dos requisitos funcionais; toca RF06 e RF09 (peso entre busca léxica e vetorial) | B2 | SPEC-007, SPEC-010, SPEC-031 | Bônus | Rascunho |
| 35 | [021](backlog/021-mcp.md) | Exposição via MCP | Bônus dos requisitos funcionais | B2 | SPEC-007 | Bônus | Rascunho |
| 36 | [035](backlog/035-api-fastapi.md) | Núcleo exposto por FastAPI, com o Streamlit como consumidor | Bônus (mais uma entrada do núcleo); toca RNF01, RNF05, RNF07, RF11 | B2, Suporte | SPEC-032, SPEC-034, `pendência: ADR-0024` | Bônus | Rascunho |
| 37 | [036](backlog/036-roteamento-consultas.md) | Roteamento de consultas por tipo de fonte: seletor, três rotas, RRF e flag `ROTEAMENTO_ATIVO` | Bônus; toca RF06, RF09, RF19, RNF03 | B2 | SPEC-010, SPEC-011, SPEC-031, `pendência: ADR-0025`, `pendência: mapa das rotas`, `pendência: Roteamento com o orientador` | Bônus | Rascunho |
| 38 | [037](backlog/037-ablacao-roteamento.md) | Ablação do roteamento: acurácia do roteador, RAGAS, latência e relatório | RF19, RF08, RNF03 | B2, Avaliação | SPEC-036, SPEC-004 | Bônus | Rascunho |

Marcos:

| Marco | Data | Fecha com |
| --- | --- | --- |
| Fatia vertical | 2026-10-21 (era 2026-10-18) | Uma pergunta de "por quê" respondida com citação e o catálogo com contagem por classe |
| Núcleo | 2026-10-25 | Os requisitos Must no chat, consulta registrada em `consultas` e a entrega com Docker Compose; o golden foi para Avaliação (revisão de 2026-10-20) |
| Avaliação | 2026-11-01 | O golden validado, a tabela de resultados das quatro configurações e uma métrica por CBB |
| Complementos | Sem data | Requisitos Should e Could; só entram se os Must fecharem |
| Bônus | Sem data | Na ordem da skill `tcc-rag-fabrica`: busca híbrida, depois MCP; a API FastAPI (SPEC-035) e o roteamento de consultas (SPEC-036 e 037), de prioridade baixa, por último, a pedido do humano |

Se atrasar, corte nesta ordem: primeiro o roteamento de consultas (SPEC-036 e 037), registrado como trabalho futuro; depois a API (SPEC-035) e a busca híbrida (SPEC-020); depois a revisão de usabilidade (SPEC-030), que só entra antes da avaliação se ela começar até 2026-10-27. O acompanhamento da indexação (SPEC-029) foi para Complementos na revisão de 2026-10-19, e as SPEC-026 e 027 na de 2026-10-20: a avaliação usa os modelos configurados no `.env`. As SPEC-024 e 008 saíram da ordem de corte: foram entregues inteiras. No roadmap de 2026-10-21, a SPEC-033 (não regressão do embedder) pode se reduzir a um só projeto, e a revisão da arquitetura (SPEC-034) espera o marco Avaliação.

### Ordem de execução

Decidido pelo humano na revisão da SPEC-029 (2026-10-20). A tabela acima registra dependências e marcos, não a ordem em que as entregas são feitas. A próxima entrega sai por estes critérios:

| Critério | Na prática |
| --- | --- |
| Ambiente disponível | Na máquina do trabalho, com mais limite de recursos, entram entregas generalistas que o humano julgar razoáveis |
| Aplicabilidade | A entrega precisa ser executável e verificável no ambiente da sessão |
| Avaliação no fim | O fluxo crítico de avaliação (SPEC-004, 010, 031, 011 e 012) exige acompanhamento e fica para o fim |

A [SPEC-013](finalizadas/013-painel-uso.md) (painel de uso) foi concluída em 2026-10-20. Revisão de 2026-10-20: a ordem recomendada é a [SPEC-009](finalizadas/009-docker-compose.md), que fecha o Núcleo, a [SPEC-030](finalizadas/030-usabilidade-interface.md) (usabilidade) e o fluxo de avaliação, que precisa começar até 2026-10-27. Risco: o marco Avaliação (2026-11-01) só se mantém se as pendências Gerador, Juiz do RAGAS, RF08, Golden e classe A3 fraca fecharem até cerca de 2026-10-25; está em [`pendencias.md`](../memoria/pendencias.md).

Revisão de 2026-10-21, a pedido do humano: o embedder passa a ser local (SPEC-032, EmbeddingGemma 2 em CPU, Harrier-0.6b como alternativa, [ADR-0023](../adr/0023-embedder-local-embeddinggemma-2.md) Proposto), com uma checagem de não regressão contra o Gemini (SPEC-033) antes de congelar o índice da SPEC-010. A checagem não é resultado da tese: a comparação de embeddings segue fora do escopo dos requisitos. A SPEC-027 foi reescrita para os embedders locais, a revisão da arquitetura (SPEC-034) entra em Complementos, recomendada depois do marco Avaliação, e a API FastAPI do núcleo (SPEC-035) fica por último, no Bônus. Risco: com a 032 e a 033 no caminho crítico, o marco Avaliação (2026-11-01) fica muito difícil; rever a data com o orientador.

Revisão de 2026-10-21 (segunda), a pedido do humano: o roteamento de consultas por tipo de fonte entra no Bônus como SPEC-036 (implementação atrás da flag `ROTEAMENTO_ATIVO`) e SPEC-037 (ablação no golden). A prioridade é baixa: só começa com o baseline avaliado, os capítulos no prazo e o orientador de acordo. A SPEC-004 ganha a coluna opcional `fonte_esperada`. O metadado `tipo_fonte` já está em todos os chunks.

Revisão de 2026-10-21 (terceira), a pedido do humano: a pendência "Mapa do repositório" (revisão da SPEC-019) vira a SPEC-038, no marco Avaliação, antes da SPEC-010. A ingestão gera um ativo A1 por repositório com a árvore de pastas, os arquivos-chave e as extensões, para que perguntas sobre o projeto inteiro achem a estrutura. Ela mexe no índice avaliado e por isso vem antes do congelamento; a SPEC-010 passa a depender dela. Risco: mais uma entrega no caminho crítico do marco Avaliação. Se apertar, a SPEC-038 vai para depois da avaliação, e a consulta 12 fica como limitação no Cap. 5.

### Fora do roadmap

Requisitos vigentes que nenhuma spec cobre, com o motivo. Preenchido pelo `/roadmap`.

- **RF05 (base técnica externa, livros):** prioridade Won't e listado em "Fora do escopo" dos requisitos; não é memória organizacional, competiria com a classe A3 na recuperação e levanta questão de direito autoral. A confirmação ainda está em `memoria/pendencias.md`.
