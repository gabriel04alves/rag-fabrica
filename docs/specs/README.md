# Specs (SDD)

Cada entrega do desenvolvimento tem uma spec: o contrato entre o humano e o agente sobre o que fazer, o que não fazer e quando está pronto. Uma entrega é uma spec, uma branch e um PR, e percorre os commands descritos em [`processo/fluxo-de-entrega.md`](../processo/fluxo-de-entrega.md).

## Pastas

| Pasta | Significa | Status possíveis |
| --- | --- | --- |
| [`backlog/`](backlog/) | Planejada, ainda sem branch | Rascunho, Aprovada |
| [`ativas/`](ativas/) | Com branch e PR em rascunho abertos | Rascunho, Aprovada, Em andamento |
| [`travadas/`](travadas/) | Pausada por decisão do humano, com branch e PR em rascunho abertos; retoma pelo `/implementar` | Em andamento (pausada) |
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

A coluna Natureza separa o ajuste na ferramenta do método de avaliação (roadmap de 2026-10-22):

| Natureza | O que é | Relação com a avaliação |
| --- | --- | --- |
| F1 | Ferramenta, qualidade da resposta: índice, recuperação ou prompt | Muda as respostas avaliadas; entra antes do congelamento (SPEC-010) ou depois da avaliação, nunca durante |
| F2 | Ferramenta, operação e admin: telas, provedores, sincronização, refatoração | Não muda as respostas avaliadas, se vier depois da rodada |
| M | Método de avaliação: golden, rodada congelada, métricas sem juiz, RAGAS, métricas por CBB | É a medição; o RAGAS é só a SPEC-011 |

| Ordem | Spec | Título | Natureza | Requisitos | CBBs | Depende de | Marco | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | [001](finalizadas/001-fatia-vertical.md) | Fatia vertical: scaffold, um repositório e uma pergunta com citação | F1 | RF06 (parcial), RF12, RF16 (parcial), RNF01, RNF05, RNF08 | B2, Suporte | — | Fatia vertical (2026-10-18) | Concluída |
| 2 | [003](finalizadas/003-ingestao-completa.md) | Ingestão completa: issues, PRs e commits de todos os ramos, classificação e filtro de segredos | F1 | RF15, RF18, RF12, RNF02 | C1, C2 | SPEC-001 | Fatia vertical (2026-10-21) | Concluída |
| 3 | [002](finalizadas/002-inventario-projetos.md) | Inventário da organização e projetos na interface | F2 | RF01, RNF02, RNF05 | C1, B3 | SPEC-001 | Núcleo (2026-10-25) | Concluída |
| 4 | [024](finalizadas/024-todos-os-ramos.md) | Ingestão de todos os ramos: blobs deduplicados, ramo como metadado e SHA citável | F1 | RF12, RF15, RNF03, RF02 (parcial), RNF02 | C1, C2 | SPEC-002, SPEC-003 | Núcleo (2026-10-25) | Concluída |
| 5 | [005](finalizadas/005-gestao-repositorios.md) | Gestão dos repositórios: estado e ações por `jobs` | F2 | RF02, RNF02 | C1, C2 | SPEC-002, SPEC-003, SPEC-024 | Núcleo (2026-10-25) | Concluída |
| 6 | [028](finalizadas/028-gestao-projetos.md) | Gestão dos projetos: renomear, editar repositórios e remover | F2 | RF01, RF11 | B3, C1 | SPEC-002 | Núcleo (2026-10-25) | Concluída |
| 7 | [006](finalizadas/006-perfil-consultas.md) | Perfil versionado e registro de consultas | F2 | RF16, RF09 (só a versão do perfil), RNF03, RNF04, RNF09 | C4, Suporte | SPEC-001 | Núcleo (2026-10-25) | Concluída |
| 8 | [007](finalizadas/007-chat-conversacional.md) | Chat conversacional com escopo e abstenção | F1 | RF06, RF14, RF10 (regras fixas), RNF06 | B2, B3 | SPEC-002, SPEC-006 | Núcleo (2026-10-25) | Concluída |
| 9 | [008](finalizadas/008-autoria.md) | Autoria na resposta (arquivos, commits, PRs e revisões, pelo handle) e "quem sabe sobre X" | F1 | RF13, RNF04 (e a sugestão de autores na abstenção do RF14) | B4 | SPEC-007 | Núcleo (2026-10-25) | Concluída |
| 10 | [009](finalizadas/009-docker-compose.md) | Entrega com Docker Compose | F2 | RNF07 | Suporte | SPEC-002 | Núcleo (2026-10-25) | Concluída |
| 11 | [013](finalizadas/013-painel-uso.md) | Painel de uso | F2 | RF16 (painel) | C4 | SPEC-002, SPEC-006 | Avaliação (2026-11-01) | Concluída |
| 12 | [014](finalizadas/014-acesso-bolsistas.md) | Acesso dos bolsistas: login Google, papéis e HTTPS | F2 | RF11, RNF04, RNF05, RNF10, RF18 | Suporte | SPEC-002, SPEC-009 | Avaliação (2026-11-01) | Concluída |
| 13 | [029](finalizadas/029-progresso-indexacao.md) | Acompanhamento da indexação em tempo real | F2 | RF02, RNF02 | C1, Suporte | SPEC-005 | Complementos | Concluída |
| 14 | [030](finalizadas/030-usabilidade-interface.md) | Revisão de estilo e usabilidade da interface | F2 | RF06, RF12, RF13, RF14, RF02, RF16, RF17, RF04, RNF06 | B2, Suporte | SPEC-007, SPEC-008, SPEC-013, SPEC-029 | Complementos | Concluída (2026-10-22) |
| 15 | [016](finalizadas/016-documentos-upload.md) | Documentos técnicos por upload | F1 | RF04, RF12, RF15 | C1, C2 | SPEC-002, SPEC-007, `pendência: RF04` (fechada: ADR-0022) | Complementos | Concluída |
| 16 | [018](finalizadas/018-feedback.md) | Feedback nas respostas | F2 | RF17 | C4 | SPEC-007 | Complementos | Concluída |
| 17 | [019](finalizadas/019-mermaid.md) | Diagramas mermaid nas respostas | F1 | RF07 | B2 | SPEC-007 | Complementos | Concluída |
| 18 | [022](finalizadas/022-permissao-projeto.md) | Permissão por projeto | F2 | RF11 (ADR-0016), RF01, RF06, RF13 | Suporte, B3 | SPEC-002, SPEC-007, SPEC-008, SPEC-014 | Complementos | Concluída |
| 19 | [038](finalizadas/038-mapa-repositorio.md) | Mapa do repositório na ingestão: estrutura do projeto como ativo A1 citável | F1 | RF07, RF06, RF12, RF15, RF18, RNF03 | B2, C2 | SPEC-024, SPEC-019 | Melhoria das respostas (2026-10-26) | Concluída |
| 20 | [032](finalizadas/032-embedder-local.md) | Embedder local: EmbeddingGemma 2 em CPU, Harrier-0.6b como alternativa e reindexação | F1 | RF09, RF02, RNF02, RNF03, RNF05, RNF07 | Suporte, B2 | ADR-0023 (aceito) | Melhoria das respostas (2026-10-26) | Concluída |
| 21 | [025](finalizadas/025-linha-do-tempo.md) | Linha do tempo e perguntas de histórico | F1 | RF15, RF12, RF06, RF08 (perguntas da classe A3) | B2, C2 | SPEC-003, SPEC-007 | Melhoria das respostas (2026-10-26) | Concluída |
| 22 | [020](backlog/020-busca-hibrida.md) | Busca híbrida (BM25 com vetorial), atrás da flag `BUSCA_HIBRIDA` | F1 | Bônus dos requisitos funcionais; toca RF06 e RF09 (peso entre busca léxica e vetorial) | B2 | SPEC-007 | Melhoria das respostas (2026-10-26) | Rascunho |
| 23 | [004](backlog/004-golden.md) | Golden: formato, validador, teste do A3 e primeiras perguntas | M | RF08 | B2, Avaliação | SPEC-002, SPEC-003, SPEC-024, `pendência: Golden` | Avaliação (2026-11-01) | Rascunho |
| 24 | [033](backlog/033-nao-regressao-embedder.md) | Checagem de não regressão do embedder local contra o Gemini | M | RF19, RF08, RNF03 | B2, Avaliação | SPEC-004, SPEC-032, `pendência: Validação do embedder sem vazamento` | Avaliação (2026-11-01) | Rascunho |
| 25 | [010](backlog/010-modo-avaliacao.md) | Modo avaliação: rodada congelada nas quatro configurações | M | RF19, RNF03 | B2, B3, Avaliação | SPEC-004, SPEC-006, SPEC-007, SPEC-008, SPEC-032, SPEC-033, SPEC-038, SPEC-025, SPEC-020 (ou o adiamento registrado), `pendência: Gerador`, `pendência: Calibração do limiar sem vazamento` | Avaliação (2026-11-01) | Rascunho |
| 26 | [031](backlog/031-metricas-recuperacao.md) | Métricas sem juiz: recuperação, abstenção, latência e reprodutibilidade | M | RF19, RF08, RNF03, RNF09 | B2, B3, Avaliação | SPEC-010, `pendência: RF08` | Avaliação (2026-11-01) | Rascunho |
| 27 | [011](backlog/011-metricas-juiz.md) | Métricas com juiz (RAGAS) | M | RF19, RNF03 | B2, Avaliação | SPEC-010, `pendência: Juiz do RAGAS` | Avaliação (2026-11-01) | Rascunho |
| 28 | [012](backlog/012-metricas-cbb.md) | Métricas descritivas por CBB e recall do índice | M | RF15 (acurácia), RF13, RF16 | C1, C2, B4, C4 | SPEC-010, SPEC-031 | Avaliação (2026-11-01) | Rascunho |
| 29 | [026](backlog/026-gestao-modelos.md) | Gestão dos modelos: provedores, Groq e ordem de fallback no Admin | F2 | RF09, RF11, RF19, RNF02, RNF03, RNF05 | Suporte | SPEC-002, SPEC-006, `pendência: ADR-0018` | Complementos | Rascunho |
| 30 | [027](backlog/027-provedor-embeddings.md) | Embedder trocável pelo admin (EmbeddingGemma 2, Harrier, Gemini): perfil de indexação e reindexação | F2 | RF09, RF02, RF11, RF19, RNF02, RNF03 | Suporte, B2 | SPEC-026, SPEC-032, `pendência: ADR-0019` | Complementos | Rascunho |
| 31 | [017](backlog/017-perfis-politica.md) | Perfis editáveis e política de resposta | F2 | RF09, RF10 | Suporte | SPEC-002, SPEC-006, SPEC-026 | Complementos | Rascunho |
| 32 | [015](backlog/015-sincronizacao-incremental.md) | Sincronização incremental e agendada | F2 | RF03 | C1 | SPEC-005, SPEC-024 | Complementos | Rascunho |
| 33 | [023](backlog/023-chunking-configuravel.md) | Chunking configurável pelo admin e guia de chunking | F2 | RF09, RF02, RF11, RF19 | B3, Suporte | SPEC-005, SPEC-006, SPEC-014, SPEC-027 | Complementos | Rascunho |
| 34 | [034](backlog/034-revisao-arquitetura.md) | Revisão da arquitetura: módulos por responsabilidade, acoplamento e dependências | F2 | RNF01, RNF08 | Suporte | SPEC-032 | Complementos | Rascunho |
| 35 | [021](backlog/021-mcp.md) | Exposição via MCP | F2 | Bônus dos requisitos funcionais | B2 | SPEC-007 | Bônus | Rascunho |
| 36 | [035](backlog/035-api-fastapi.md) | Núcleo exposto por FastAPI, com o Streamlit como consumidor | F2 | Bônus (mais uma entrada do núcleo); toca RNF01, RNF05, RNF07, RF11 | B2, Suporte | SPEC-032, SPEC-034, `pendência: ADR-0024` | Bônus | Rascunho |
| 37 | [039](finalizadas/039-modo-multiagente.md) | Modo multiagente: orquestrador e agentes especializados compondo a resposta, atrás da flag `MODO_MULTIAGENTE` (spin-off) | F1 | Bônus; toca RF06, RF07, RF09, RF12, RF13, RF14, RF16, RF19, RNF01, RNF03, RNF05, RNF06, RNF09 | B2, B4, C4 | Dependências dispensadas pelo humano (spin-off, 2026-10-25); ADR-0025 Proposto | Bônus | Concluída (2026-10-25) |
| 38 | [037](backlog/037-ablacao-multiagente.md) | Ablação do modo multiagente: RAGAS, métricas sem juiz, classes por pergunta, custo e relatório | M | RF19, RF08, RNF03, RNF09 | B2, C4, Avaliação | SPEC-039, SPEC-004, SPEC-011, SPEC-031 | Bônus | Rascunho |
| 39 | [040](backlog/040-persona-usuario.md) | Persona do usuário: resposta didática para o aluno e técnica para o professor, definida pelo admin | F2 | RF09, RF11, RF06; toca RNF03, RNF04, RF19 | B2, Suporte | SPEC-039 | Bônus | Rascunho |
| 40 | [041](backlog/041-busca-web.md) | Agente de referência externa: busca na internet com fonte marcada (`[web n]`), opt-in e desligada na avaliação | F1 | Bônus; toca RF12, RF18, RF19, RNF04, RNF05 | B2 | SPEC-039, `pendência: Provedores gratuitos e projetos restritos` | Bônus | Rascunho |
| 41 | [042](backlog/042-modelos-por-agente.md) | Análise e otimização dos modelos por tarefa e por agente, com fallback na sobrecarga do provedor | F1 | RNF02, RNF03, RNF09; toca RF06, RF12, RF14, RF19, RNF05 | B2, C4, Suporte | SPEC-039 | Lapidação do RAG agêntico | Rascunho |
| 42 | [043](backlog/043-ramos-principais-e-em-andamento.md) | Ramos principais sempre ingeridos, ramos em andamento limitados a 5 e expurgo automático | F1 | RF02, RF12, RF14, RF15, RNF02, RNF03; toca RF06, RF13 | C1, C2, B2 | SPEC-024, SPEC-039, ADR-0027 (Proposto) | A definir | Rascunho |

Marcos:

| Marco | Data | Fecha com |
| --- | --- | --- |
| Fatia vertical | 2026-10-21 (era 2026-10-18) | Uma pergunta de "por quê" respondida com citação e o catálogo com contagem por classe |
| Núcleo | 2026-10-25 | Os requisitos Must no chat, consulta registrada em `consultas` e a entrega com Docker Compose; o golden foi para Avaliação (revisão de 2026-10-20) |
| Melhoria das respostas | 2026-10-26 | As entregas F1 que entram no índice avaliado (SPEC-038, 032, 025 e 020). O que não fechar até a data vai para depois da avaliação e entra como limitação |
| Avaliação | 2026-11-01 | O golden validado, a tabela de resultados das quatro configurações e uma métrica por CBB |
| Complementos | Sem data | Requisitos Should e Could; só entram se os Must fecharem |
| Bônus | Sem data | MCP (a busca híbrida foi para Melhoria das respostas no roadmap de 2026-10-22); a API FastAPI (SPEC-035) e o modo multiagente (SPEC-039 e 037, no lugar do roteamento de consultas desde o roadmap de 2026-10-25), de prioridade baixa, por último, a pedido do humano |

Se atrasar, corte nesta ordem: primeiro o modo multiagente (SPEC-039 e 037), registrado como trabalho futuro; depois a API (SPEC-035); a busca híbrida (SPEC-020) volta ao Bônus se não fechar até 2026-10-26, e a linha do tempo (SPEC-025) vai para depois da avaliação; depois a revisão de usabilidade (SPEC-030), que só entra antes da avaliação se ela começar até 2026-10-27. O acompanhamento da indexação (SPEC-029) foi para Complementos na revisão de 2026-10-19, e as SPEC-026 e 027 na de 2026-10-20: a avaliação usa os modelos configurados no `.env`. As SPEC-024 e 008 saíram da ordem de corte: foram entregues inteiras. No roadmap de 2026-10-21, a SPEC-033 (não regressão do embedder) pode se reduzir a um só projeto, e a revisão da arquitetura (SPEC-034) espera o marco Avaliação.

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

Revisão de 2026-10-22, a pedido do humano: o roadmap separa o ajuste na ferramenta (F1 e F2) do método de avaliação (M). Primeiro vêm as melhorias das respostas (F1), no marco novo Melhoria das respostas (2026-10-26): SPEC-038 (mapa do repositório), 032 (embedder local), 025 (linha do tempo, que veio de Complementos) e 020 (busca híbrida, que veio do Bônus, atrás da flag `BUSCA_HIBRIDA`). O golden (SPEC-004) é escrito em paralelo, porque as referências ficam no nível do ativo e não dependem das melhorias. Depois do marco, o índice é congelado e o método roda: 033, 010, 031, 011 (RAGAS) e 012. As entregas F2 ficam em Complementos e o roteamento (036 e 037) no Bônus, depois da avaliação. As melhorias F1 não são medidas uma a uma: entram no artefato avaliado como iteração de construção da DSR; a exceção é a busca híbrida, que a SPEC-031 compara com a flag desligada e ligada. Risco: com quatro entregas antes do congelamento, a SPEC-010 começa por volta de 2026-10-26 ou 27, no limite do prazo da pendência "Avaliação no fim".

Decisão do humano de 2026-10-25, depois do uso: o spin-off do modo multiagente (SPEC-039) foi um sucesso. O projeto volta o rumo para o formato de RAG agêntico: a SPEC-039 é lapidada e vai para a `dev`, e o modo deixa de ser Bônus e o primeiro corte. A SPEC-042 (modelos por agente) abre a lapidação, porque a Gemini já responde sobrecarregada. A ordem das outras entregas e o enquadramento no texto ficam para o próximo `/roadmap` e para o orientador.

Revisão de 2026-10-25, a pedido do humano: o roteamento de consultas por tipo de fonte (SPEC-036) foi avaliado e trocado por um modo multiagente (SPEC-039): um orquestrador aciona agentes especializados, cada um responsável por uma parte da resposta (código, documentação, o porquê, autoria), e um compositor junta as partes com citações, atrás da flag `MODO_MULTIAGENTE`. A SPEC-036 foi para `finalizadas/` como Abandonada, a SPEC-037 passou a ser a ablação do modo multiagente, e a coluna `fonte_esperada` saiu da SPEC-004. O modo contraria duas decisões que a skill `tcc-rag-fabrica` marcava como fechadas ("RAG, não agente" e "nenhuma comparação entre RAG e agentes"); o humano aprovou a mudança, e a SPEC-039 inclui a atualização da skill. O enquadramento no texto segue com o orientador. A prioridade continua baixa e o lugar no corte continua o primeiro. Risco: se o modo entrar como objetivo específico, os objetivos precisam ser revistos antes do Cap. 4.

### Fora do roadmap

Requisitos vigentes que nenhuma spec cobre, com o motivo. Preenchido pelo `/roadmap`.

- **RF05 (base técnica externa, livros):** prioridade Won't e listado em "Fora do escopo" dos requisitos; não é memória organizacional, competiria com a classe A3 na recuperação e levanta questão de direito autoral. A confirmação ainda está em `memoria/pendencias.md`.
- **Roteamento de consultas por tipo de fonte ([SPEC-036](finalizadas/036-roteamento-consultas.md)):** substituído pelo modo multiagente (SPEC-039) a pedido do humano no roadmap de 2026-10-25.
