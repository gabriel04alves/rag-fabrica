# Specs (SDD)

Cada entrega do desenvolvimento tem uma spec: o contrato entre o humano e o agente sobre o que fazer, o que não fazer e quando está pronto. Uma entrega é uma spec, uma branch e um PR, e percorre os commands descritos em [`processo/fluxo-de-entrega.md`](../processo/fluxo-de-entrega.md).

## Pastas

| Pasta | Significa | Status possíveis |
| --- | --- | --- |
| [`backlog/`](backlog/) | Planejada, ainda sem branch | Rascunho, Aprovada |
| [`ativas/`](ativas/) | Com branch e PR em rascunho abertos | Rascunho, Aprovada, Em andamento |
| [`travadas/`](travadas/) | Pausada por decisão do humano, com branch e PR em rascunho abertos; retoma pelo `/implementar` | Em andamento (pausada) |
| [`finalizadas/`](finalizadas/) | Verificada, revisada e encerrada | Concluída |
| [`abandonadas/`](abandonadas/) | Saiu do roadmap ou foi interrompida (pasta criada no roadmap de 2026-10-30, segundo) | Abandonada |

- As specs só mudam de pasta pelos commands, com `git mv`.
- Na `dev` só aparecem `backlog/`, `finalizadas/` e `abandonadas/`; a entrega ativa está na branch dela.
- O nome é `NNN-slug.md`, com número sequencial que nunca é reaproveitado e slug sem acento. O NNN liga spec, branch e PR.

## Ciclo de uma spec

1. **Rascunho** (`backlog/`): o `/roadmap` cria a spec a partir de [`template.md`](template.md), com objetivo, requisitos, CBBs, critérios e tarefas preliminares.
2. **Plano** (`ativas/`): o `/plano` abre a branch, move a spec e preenche Plano e Tarefas.
3. **Aprovada:** o humano aprova no fim do `/plano`. O agente só implementa specs aprovadas.
4. **Em andamento:** o `/implementar` executa as tarefas, marcando cada uma e registrando desvios na própria spec.
5. **Verificada e revisada:** o `/verificar` registra a evidência de cada critério, e o `/revisar` confere a entrega contra a tese com o humano.
6. **Concluída** (`finalizadas/`): o `/pr` encerra a spec quando todos os critérios passam e a revisão acadêmica está feita. O merge leva a spec à `dev`.

**Abandonada** (`abandonadas/`): a entrega saiu do roadmap ou foi interrompida, com o motivo no Status.

Uma decisão de arquitetura que surge durante a spec vira ADR; a spec só aponta para ele.

## Regras

- Um critério de aceite é verificável: um teste, um comando ou uma checagem manual descrita passo a passo.
- Os critérios vêm do "Aceite" dos requisitos em [`requisitos/funcionais.md`](../requisitos/funcionais.md), refinados se preciso.
- Uma spec pequena é melhor que uma grande. Se passar de uns dez critérios, divida.
- "Fora do escopo" é obrigatório; é o que impede o agente de expandir a entrega.
- Toda spec cita os requisitos e os CBBs do KM que atende: é o rastreio CBB → requisito → funcionalidade → métrica do TCC. Desde 2026-10-31, a coluna CBBs do roadmap traz o KM em todas as linhas, inclusive as concluídas ([ADR-0030](../adr/0030-km-no-lugar-da-kam.md)); dentro das specs finalizadas e abandonadas fica o código da KAM, com a tradução em `.claude/skills/tcc-rag-fabrica/references/kam-e-km.md`, seção 3. "Avaliação" marca as specs do método, e "—", a entrega só de documentação.

## Roadmap

Ordem das entregas, mantida pelos commands. O link aponta para a pasta onde a spec está.

A coluna Natureza separa o ajuste na ferramenta do método de avaliação (roadmap de 2026-10-22):

| Natureza | O que é | Relação com a avaliação |
| --- | --- | --- |
| F1 | Ferramenta, qualidade da resposta: índice, recuperação ou prompt | Muda as respostas avaliadas; entra antes do congelamento (SPEC-010) ou depois da avaliação, nunca durante |
| F2 | Ferramenta, operação e admin: telas, provedores, sincronização, refatoração | Não muda as respostas avaliadas, se vier depois da rodada |
| M | Método de avaliação: golden, rodada congelada, métricas sem juiz, RAGAS, métricas por CBB | É a medição; o RAGAS é só a SPEC-011 |
| Docs | Documentação e skill, sem código (roadmap de 2026-10-25, segundo) | Não muda as respostas avaliadas |

| Ordem | Spec | Título | Natureza | Requisitos | CBBs (KM) | Depende de | Marco | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | [001](finalizadas/001-fatia-vertical.md) | Fatia vertical: scaffold, um repositório e uma pergunta com citação | F1 | RF06 (parcial), RF12, RF16 (parcial), RNF01, RNF05, RNF08 | A4, B5 | — | Fatia vertical (2026-10-18) | Concluída |
| 2 | [003](finalizadas/003-ingestao-completa.md) | Ingestão completa: issues, PRs e commits de todos os ramos, classificação e filtro de segredos | F1 | RF15, RF18, RF12, RNF02 | B2, B3 | SPEC-001 | Fatia vertical (2026-10-21) | Concluída |
| 3 | [002](finalizadas/002-inventario-projetos.md) | Inventário da organização e projetos na interface | F2 | RF01, RNF02, RNF05 | B2, B3 | SPEC-001 | Núcleo (2026-10-25) | Concluída |
| 4 | [024](finalizadas/024-todos-os-ramos.md) | Ingestão de todos os ramos: blobs deduplicados, ramo como metadado e SHA citável | F1 | RF12, RF15, RNF03, RF02 (parcial), RNF02 | B2, B3 | SPEC-002, SPEC-003 | Núcleo (2026-10-25) | Concluída |
| 5 | [005](finalizadas/005-gestao-repositorios.md) | Gestão dos repositórios: estado e ações por `jobs` | F2 | RF02, RNF02 | B2, B3 | SPEC-002, SPEC-003, SPEC-024 | Núcleo (2026-10-25) | Concluída |
| 6 | [028](finalizadas/028-gestao-projetos.md) | Gestão dos projetos: renomear, editar repositórios e remover | F2 | RF01, RF11 | B2, B3 | SPEC-002 | Núcleo (2026-10-25) | Concluída |
| 7 | [006](finalizadas/006-perfil-consultas.md) | Perfil versionado e registro de consultas | F2 | RF16, RF09 (só a versão do perfil), RNF03, RNF04, RNF09 | A4, B4 | SPEC-001 | Núcleo (2026-10-25) | Concluída |
| 8 | [007](finalizadas/007-chat-conversacional.md) | Chat conversacional com escopo e abstenção | F1 | RF06, RF14, RF10 (regras fixas), RNF06 | B3, B5 | SPEC-002, SPEC-006 | Núcleo (2026-10-25) | Concluída |
| 9 | [008](finalizadas/008-autoria.md) | Autoria na resposta (arquivos, commits, PRs e revisões, pelo handle) e "quem sabe sobre X" | F1 | RF13, RNF04 (e a sugestão de autores na abstenção do RF14) | A2 | SPEC-007 | Núcleo (2026-10-25) | Concluída |
| 10 | [009](finalizadas/009-docker-compose.md) | Entrega com Docker Compose | F2 | RNF07 | A4 | SPEC-002 | Núcleo (2026-10-25) | Concluída |
| 11 | [013](finalizadas/013-painel-uso.md) | Painel de uso | F2 | RF16 (painel) | B4 | SPEC-002, SPEC-006 | Avaliação (2026-11-01) | Concluída |
| 12 | [014](finalizadas/014-acesso-bolsistas.md) | Acesso dos bolsistas: login Google, papéis e HTTPS | F2 | RF11, RNF04, RNF05, RNF10, RF18 | A4 | SPEC-002, SPEC-009 | Avaliação (2026-11-01) | Concluída |
| 13 | [029](finalizadas/029-progresso-indexacao.md) | Acompanhamento da indexação em tempo real | F2 | RF02, RNF02 | A4, B2 | SPEC-005 | Complementos | Concluída |
| 14 | [030](finalizadas/030-usabilidade-interface.md) | Revisão de estilo e usabilidade da interface | F2 | RF06, RF12, RF13, RF14, RF02, RF16, RF17, RF04, RNF06 | A4, B5 | SPEC-007, SPEC-008, SPEC-013, SPEC-029 | Complementos | Concluída (2026-10-22) |
| 15 | [016](finalizadas/016-documentos-upload.md) | Documentos técnicos por upload | F1 | RF04, RF12, RF15 | B2, B3 | SPEC-002, SPEC-007, `pendência: RF04` (fechada: ADR-0022) | Complementos | Concluída |
| 16 | [018](finalizadas/018-feedback.md) | Feedback nas respostas | F2 | RF17 | B4 | SPEC-007 | Complementos | Concluída |
| 17 | [019](finalizadas/019-mermaid.md) | Diagramas mermaid nas respostas | F1 | RF07 | B5 | SPEC-007 | Complementos | Concluída |
| 18 | [022](finalizadas/022-permissao-projeto.md) | Permissão por projeto | F2 | RF11 (ADR-0016), RF01, RF06, RF13 | A4, B3 | SPEC-002, SPEC-007, SPEC-008, SPEC-014 | Complementos | Concluída |
| 19 | [038](finalizadas/038-mapa-repositorio.md) | Mapa do repositório na ingestão: estrutura do projeto como ativo A1 citável | F1 | RF07, RF06, RF12, RF15, RF18, RNF03 | B3, B5 | SPEC-024, SPEC-019 | Melhoria das respostas (2026-10-26) | Concluída |
| 20 | [032](finalizadas/032-embedder-local.md) | Embedder local: EmbeddingGemma 2 em CPU, Harrier-0.6b como alternativa e reindexação | F1 | RF09, RF02, RNF02, RNF03, RNF05, RNF07 | A4, B5 | ADR-0023 (aceito) | Melhoria das respostas (2026-10-26) | Concluída |
| 21 | [025](finalizadas/025-linha-do-tempo.md) | Linha do tempo e perguntas de histórico | F1 | RF15, RF12, RF06, RF08 (perguntas da classe A3) | B3, B5 | SPEC-003, SPEC-007 | Melhoria das respostas (2026-10-26) | Concluída |
| 22 | [039](finalizadas/039-modo-multiagente.md) | Modo multiagente: orquestrador e agentes especializados compondo a resposta, atrás da flag `MODO_MULTIAGENTE` (spin-off) | F1 | Bônus; toca RF06, RF07, RF09, RF12, RF13, RF14, RF16, RF19, RNF01, RNF03, RNF05, RNF06, RNF09 | A2, B4, B5 | Dependências dispensadas pelo humano (spin-off, 2026-10-25); ADR-0025 Proposto | Bônus (virou o rumo do projeto) | Concluída (2026-10-25) |
| 23 | [042](finalizadas/042-modelos-por-agente.md) | Modelos por papel no modo agêntico, fallback na sobrecarga e sem fallback na avaliação | F1 | RNF02, RNF03, RNF09, RF19; toca RF06, RF12, RF14, RNF05 | A4, B4, B5 | SPEC-039 | Lapidação do RAG agêntico (2026-10-28) | Concluída |
| 24 | [044](finalizadas/044-ramo-nomeado-na-pergunta.md) | Ramo nomeado na pergunta: busca restrita ao ramo e aviso de onde o conteúdo está | F1 | RF06, RF12, RF14, RNF03; toca RF07 | B5 | SPEC-024, SPEC-039 | Lapidação do RAG agêntico (2026-10-28) | Concluída |
| 25 | [043](finalizadas/043-ramos-principais-e-em-andamento.md) | Ramos principais sempre ingeridos, ramos em andamento limitados a 5, expurgo e ramo nos commits | F1 | RF02, RF12, RF15, RNF02, RNF03; toca RF06, RF13, RF14 | B2, B3, B5 | SPEC-024, SPEC-039, SPEC-044, ADR-0027 (Aceito) | Antecipada pelo humano (2026-10-26) | Concluída |
| 26 | [026](finalizadas/026-gestao-modelos.md) | Gestão dos modelos no Admin: mapa de modelos por papel no perfil versionado | F2 | RF09, RF11, RF19, RNF03, RNF05 | A4 | SPEC-042, `pendência: ADR-0018` (fechada) | Antecipada pelo humano (2026-10-27) | Concluída (2026-10-28) |
| 27 | [017](finalizadas/017-perfis-politica.md) | Perfis editáveis e política de resposta | F2 | RF09, RF10 | A4 | SPEC-002, SPEC-006, SPEC-026 | Complementos | Concluída (2026-10-30) |
| 28 | [015](finalizadas/015-sincronizacao-incremental.md) | Sincronização incremental e agendada | F2 | RF03 | B2 | SPEC-005, SPEC-024, SPEC-043 | Complementos | Concluída (2026-10-30) |
| 29 | [045](finalizadas/045-alinhamento-documentos-rag-agentico.md) | Skill e documentos alinhados ao RAG agêntico como núcleo | Docs | Rastreio CBB → requisito (objetivo 2); toca RF02, RF07, RF09, RF11, RF14, RF16 | — | — | Texto (meados de novembro) | Concluída |
| 30 | [047](abandonadas/047-explicabilidade-rag-agentico.md) | Explicabilidade do RAG agêntico: absorvida pela 049 (Parte B) em 2026-10-31 | Docs | Objetivos 2 e 4; toca RF06, RF12, RF13, RF14, RF16, RNF09 | A2, B4, B5 | — | Texto (meados de novembro) | Abandonada (absorvida pela 049) |
| 31 | [048](abandonadas/048-polimento-antes-do-congelamento.md) | Polimento antes do congelamento: citação dentro de código, linha do tempo e trechos da abstenção | F1 | RF12, RF14, RF16, RNF03 | B4, B5 | `pendência: Contagem de commits e link da linha do tempo` | Avaliação | Abandonada (o humano não congela as implementações, 2026-11-22) |
| 32 | [049](finalizadas/049-capacidade-ingestao.md) | Prontidão para o deploy: travas da ingestão, armazenamento, capacidade e explicabilidade (absorveu a 047) | F2 | RNF02, RNF07, RNF09; objetivos 2 e 4; toca RF02, RF03, RF06, RF12, RF13, RF14, RF16 | A2, A4, B2, B4, B5 | SPEC-048 (antecipada pelo humano em 2026-10-31) | Avaliação (cerca de 2026-11-08) | Concluída (2026-11-01) |
| 33 | [004](abandonadas/004-golden.md) | Golden: formato, validador, ingestão final e importação do golden do humano | M | RF08 | B5, Avaliação | — | Avaliação | Abandonada (absorvida pelas 057 e 058, 2026-11-22) |
| 34 | [010](abandonadas/010-modo-avaliacao.md) | Modo avaliação: rodada congelada e retomável nas quatro configurações | M | RF19, RNF03 | B3, B5, Avaliação | — | Avaliação | Abandonada (absorvida pelas 057 e 058, 2026-11-22) |
| 35 | [031](abandonadas/031-metricas-recuperacao.md) | Métricas sem juiz: recuperação, abstenção, custo, latência e reprodutibilidade | M | RF19, RF08, RNF03, RNF09 | B3, B4, B5, Avaliação | — | Avaliação | Abandonada (absorvida pelas 057 e 058, 2026-11-22) |
| 36 | [012](backlog/012-metricas-cbb.md) | Métricas descritivas por CBB (recall do HNSW opcional) | M | RF15 (acurácia), RF13, RF16 | A2, B2, B3, B4 | SPEC-058, `pendência: Passo manual da SPEC-008`, `pendência: Definição de KM B4` | Avaliação (cerca de 2026-12-05); primeiro corte | Rascunho |
| 37 | [011](abandonadas/011-metricas-juiz.md) | Métricas com juiz (RAGAS): fidelidade e correção factual | M | RF19, RNF03 | B5, Avaliação | — | Avaliação | Abandonada (absorvida pelas 057 e 058, 2026-11-22) |
| 38 | [034](finalizadas/034-revisao-arquitetura.md) | Revisão da arquitetura: módulos por responsabilidade, acoplamento e dependências | F2 | RNF01, RNF08 | A4 | SPEC-011 (dispensada: antecipada pelo humano em 2026-11-01, antes da SPEC-004) | Complementos; antecipada pelo humano | Concluída |
| 39 | [035](backlog/035-api-fastapi.md) | API FastAPI do núcleo e cliente de linha de comando para os alunos | F2 | Bônus; toca RF06, RF11, RF12, RF16, RNF01, RNF04, RNF05, RNF07 | A4, B5 | SPEC-034, `pendência: ADR-0024` | Bônus | Rascunho |
| 40 | [041](backlog/041-busca-web.md) | Agente de referência externa: busca na internet com fonte marcada (`[web n]`), opt-in e desligada na avaliação | F1 | Bônus; toca RF12, RF18, RF19, RNF04, RNF05 | B5 | SPEC-039, SPEC-035, `pendência: Provedores gratuitos e projetos restritos` | Bônus | Rascunho |
| 41 | [050](finalizadas/050-login-depurador.md) | Apresentação do login e disposição do depurador | F2 | RF06, RF11, RNF01, RNF06, RNF08 | A4, B5 | SPEC-014, SPEC-030, SPEC-039 | Complementos; antecipada pelo humano | Concluída (2026-10-30) |
| 42 | [052](backlog/052-revisao-consistencia-conceitos.md) | Revisão de consistência dos conceitos do TCC contra o guia de 2026-10-31: relatório classificado e correções aprovadas | Docs | — (objetivo: coerência do método e do constructo) | — | Guia `docs/memoria/conceitos.md`, `pendência: Definição de KM B4`, `pendência: Classe Processo (A4) sem categoria de pergunta` | Avaliação (cerca de 2026-11-08), antes do realinhamento da SPEC-012 e do Cap. 4 | Rascunho |
| 43 | [053](finalizadas/053-registro-armazenamento-dados.md) | Registro do armazenamento de dados: o que se guarda, onde, para quê e quem usa | Docs | RNF07, RNF04, RNF05, RF18; toca RF03, RF15, RF16, RF19 | — | — | Texto (meados de novembro) | Concluída |
| 44 | [054](finalizadas/054-implantacao-fabroku.md) | Implantação no Fabroku: Procfile, variáveis e operação | F2 | RNF07, RNF10, RNF05; toca RF02, RF11 | A4 | SPEC-014, SPEC-049, ADR-0033 (Proposto), `pendência: Configuração do Fabroku pelo admin` (só o passo manual) | Complementos; antecipada pelo humano (2026-11-03) | Concluída |
| 45 | [055](finalizadas/055-repositorios-indexados-no-projeto.md) | Só repositórios indexados no vínculo do projeto | F2 | RF01; toca RF11 | B2, B3 | — | Complementos; pedida pelo humano (2026-11-04) | Concluída |
| 46 | [056](finalizadas/056-compartilhamento-conversas.md) | Compartilhamento de conversas por link interno, só leitura, revogável e com continuação | F2 | RF20 (novo); toca RF06, RF11, RF12, RF16, RF18, RNF01, RNF04 | B5 | SPEC-007, SPEC-014, SPEC-022 | Complementos; antecipada pelo humano (2026-11-22) | Concluída (2026-11-22) |
| 47 | [057](backlog/057-avaliacao-implementada.md) | Avaliação implementada contra saídas falsas: golden, rodada congelada, métricas sem juiz e com juiz, relatório de uso | M | RF08, RF19, RNF03, RNF09; toca RF16, RF17 | A4, B3, B4 (provisório), B5, Avaliação | `pendência: Gerador final igual entre as configurações`, `pendência: Juiz do RAGAS` | Avaliação (cerca de 2026-12-05) | Rascunho |
| 48 | [058](backlog/058-rodada-e-resultados.md) | Rodada de avaliação e coleta dos resultados: cópia dos dados do teste, ingestão de Painel e Fabroku e relatório | M | RF19, RF08, RNF03, RNF09 | Avaliação | SPEC-057, fechamento do formulário (cerca de 2026-12-01) | Avaliação (cerca de 2026-12-05) | Rascunho |

Marcos:

| Marco | Data | Fecha com |
| --- | --- | --- |
| Fatia vertical | 2026-10-21 (era 2026-10-18) | Uma pergunta de "por quê" respondida com citação e o catálogo com contagem por classe |
| Núcleo | 2026-10-25 | Os requisitos Must no chat, consulta registrada em `consultas` e a entrega com Docker Compose; o golden foi para Avaliação (revisão de 2026-10-20) |
| Melhoria das respostas | 2026-10-26 | Fechado com as SPEC-038, 032 e 025. A busca híbrida (SPEC-020) não começou e voltou ao Bônus (roadmap de 2026-10-25, segundo) |
| Lapidação do RAG agêntico | 2026-10-28 | SPEC-042 e 044: o modo agêntico responde sem esbarrar na sobrecarga do provedor e acerta as perguntas que nomeiam um ramo. Depois disso, o índice, o perfil e o mapa de modelos congelam para a avaliação |
| Avaliação | Cerca de 2026-12-05 (era 2026-11-08; a confirmar com o orientador) | Dois resultados (roadmap de 2026-11-22, segundo). Naturalístico: o estudo com os membros da Fábrica na versão de teste em 12 projetos, medido pelo questionário e pelos registros de uso. Técnico: o golden de 50 perguntas em Painel e Fabroku, nas quatro configurações (SPEC-057 e 058), com o resultado central do RAG agêntico contra o sem A3 nas perguntas de A3; a SPEC-012 é o primeiro corte |
| Texto | Depois da avaliação (era meados de novembro; nova data com o orientador) | As SPEC-045 (skill) e 047 (explicabilidade do RAG agêntico, desde 2026-10-31 a Parte B da 049) e os Caps. 4 e 5 com os números, entregues ao orientador |
| Complementos | Depois da avaliação, salvo antecipação pelo humano | A revisão da arquitetura (SPEC-034), concluída antes da rodada em 2026-11-02, e a implantação no Fabroku (SPEC-054), antecipada em 2026-11-03; o compartilhamento de conversas (SPEC-056), antecipado em 2026-11-22 |
| Bônus | Sem data | API com a CLI dos alunos (SPEC-035) e busca na web (041), nesta ordem, só com sobra depois do núcleo |

Se atrasar, corte nesta ordem (roadmap de 2026-11-22, segundo):

1. A SPEC-012 (métricas por CBB), por decisão do humano. Sem ela, faltam as contagens do KM B2 e a acurácia da classificação do KM B3; o acerto nas perguntas de autoria já sai da SPEC-057.
2. O Bônus (SPEC-035 e 041), que não tem data e só entra com sobra.

Não se cortam as SPEC-057 e 058: o RAGAS da 057 carrega o resultado central. Histórico: as repetições da rodada, antes o item 3, saíram em 2026-11-22; a SPEC-034 saiu da ordem de corte entregue inteira (2026-11-02); a implantação no Fabroku (SPEC-054) não entrou no corte; a não regressão do embedder (SPEC-033) e a comparação entre os modos (SPEC-037) saíram no roadmap de 2026-10-30 (segundo); as SPEC-024, 008, 025, 042 e 044 saíram da ordem de corte entregues inteiras.

### Ordem de execução

Decidido pelo humano na revisão da SPEC-029 (2026-10-20). A tabela acima registra dependências e marcos, não a ordem em que as entregas são feitas. A próxima entrega sai por estes critérios:

| Critério | Na prática |
| --- | --- |
| Ambiente disponível | Na máquina do trabalho, com mais limite de recursos, entram entregas generalistas que o humano julgar razoáveis |
| Aplicabilidade | A entrega precisa ser executável e verificável no ambiente da sessão |
| Avaliação no fim | O fluxo crítico de avaliação (SPEC-057, 058 e 012, que absorveram as SPEC-004, 010, 031 e 011 em 2026-11-22) exige acompanhamento e fica para o fim |

A [SPEC-013](finalizadas/013-painel-uso.md) (painel de uso) foi concluída em 2026-10-20. Revisão de 2026-10-20: a ordem recomendada é a [SPEC-009](finalizadas/009-docker-compose.md), que fecha o Núcleo, a [SPEC-030](finalizadas/030-usabilidade-interface.md) (usabilidade) e o fluxo de avaliação, que precisa começar até 2026-10-27. Risco: o marco Avaliação (2026-11-01) só se mantém se as pendências Gerador, Juiz do RAGAS, RF08, Golden e classe A3 fraca fecharem até cerca de 2026-10-25; está em [`pendencias.md`](../memoria/pendencias.md).

Revisão de 2026-10-21, a pedido do humano: o embedder passa a ser local (SPEC-032, EmbeddingGemma 2 em CPU, Harrier-0.6b como alternativa, [ADR-0023](../adr/0023-embedder-local-embeddinggemma-2.md) Proposto), com uma checagem de não regressão contra o Gemini (SPEC-033) antes de congelar o índice da SPEC-010. A checagem não é resultado da tese: a comparação de embeddings segue fora do escopo dos requisitos. A SPEC-027 foi reescrita para os embedders locais, a revisão da arquitetura (SPEC-034) entra em Complementos, recomendada depois do marco Avaliação, e a API FastAPI do núcleo (SPEC-035) fica por último, no Bônus. Risco: com a 032 e a 033 no caminho crítico, o marco Avaliação (2026-11-01) fica muito difícil; rever a data com o orientador.

Revisão de 2026-10-21 (segunda), a pedido do humano: o roteamento de consultas por tipo de fonte entra no Bônus como SPEC-036 (implementação atrás da flag `ROTEAMENTO_ATIVO`) e SPEC-037 (ablação no golden). A prioridade é baixa: só começa com o baseline avaliado, os capítulos no prazo e o orientador de acordo. A SPEC-004 ganha a coluna opcional `fonte_esperada`. O metadado `tipo_fonte` já está em todos os chunks.

Revisão de 2026-10-21 (terceira), a pedido do humano: a pendência "Mapa do repositório" (revisão da SPEC-019) vira a SPEC-038, no marco Avaliação, antes da SPEC-010. A ingestão gera um ativo A1 por repositório com a árvore de pastas, os arquivos-chave e as extensões, para que perguntas sobre o projeto inteiro achem a estrutura. Ela mexe no índice avaliado e por isso vem antes do congelamento; a SPEC-010 passa a depender dela. Risco: mais uma entrega no caminho crítico do marco Avaliação. Se apertar, a SPEC-038 vai para depois da avaliação, e a consulta 12 fica como limitação no Cap. 5.

Revisão de 2026-10-22, a pedido do humano: o roadmap separa o ajuste na ferramenta (F1 e F2) do método de avaliação (M). Primeiro vêm as melhorias das respostas (F1), no marco novo Melhoria das respostas (2026-10-26): SPEC-038 (mapa do repositório), 032 (embedder local), 025 (linha do tempo, que veio de Complementos) e 020 (busca híbrida, que veio do Bônus, atrás da flag `BUSCA_HIBRIDA`). O golden (SPEC-004) é escrito em paralelo, porque as referências ficam no nível do ativo e não dependem das melhorias. Depois do marco, o índice é congelado e o método roda: 033, 010, 031, 011 (RAGAS) e 012. As entregas F2 ficam em Complementos e o roteamento (036 e 037) no Bônus, depois da avaliação. As melhorias F1 não são medidas uma a uma: entram no artefato avaliado como iteração de construção da DSR; a exceção é a busca híbrida, que a SPEC-031 compara com a flag desligada e ligada. Risco: com quatro entregas antes do congelamento, a SPEC-010 começa por volta de 2026-10-26 ou 27, no limite do prazo da pendência "Avaliação no fim".

Decisão do humano de 2026-10-25, depois do uso: o spin-off do modo multiagente (SPEC-039) foi um sucesso. O projeto volta o rumo para o formato de RAG agêntico: a SPEC-039 é lapidada e vai para a `dev`, e o modo deixa de ser Bônus e o primeiro corte. A SPEC-042 (modelos por agente) abre a lapidação, porque a Gemini já responde sobrecarregada. A ordem das outras entregas e o enquadramento no texto ficam para o próximo `/roadmap` e para o orientador.

Revisão de 2026-10-25 (segunda), a pedido do humano, para o RAG agêntico:

| Mudança | Motivo |
| --- | --- |
| O modo agêntico é o artefato avaliado; o modo simples vira a configuração RAG simples da rodada (SPEC-010), e a SPEC-037 compara os dois a partir dela, no marco Avaliação | O rumo do projeto mudou. Se o orientador preferir o simples como principal, a mesma rodada serve |
| A SPEC-042 (modelos por papel) entra no caminho crítico, antes do congelamento, com o marco novo Lapidação do RAG agêntico (2026-10-28) | Sem ela, a rodada de cerca de 2.000 chamadas não cabe na cota gratuita |
| A SPEC-043 se dividiu: a SPEC-044 (nova) trata o ramo nomeado na pergunta só na recuperação, antes do congelamento; a 043 fica com as classes de ramo e o expurgo, depois da avaliação | A 043 tinha 13 critérios e muda o índice e o ADR-0017 |
| A SPEC-010 tem cinco configurações, registra o mapa de modelos por papel e pode ser retomada | Reprodutibilidade (RNF03, RF19) com várias chamadas por pergunta |
| A SPEC-031 reporta o tamanho efetivo do conjunto recuperado no modo agêntico; a SPEC-011 trata `[geral]`, mermaid e contexto fixo; a SPEC-012 mostra os agentes acionados (KAM C4, KM B4) | Cada especialista tem k vagas, e a resposta aberta (ADR-0026) mexe na fidelidade |
| A SPEC-026 foi reescrita para o mapa por papel no perfil; a SPEC-015 depende da 043; a SPEC-020 voltou ao Bônus | O adaptador da Groq existe desde a SPEC-039, e a busca híbrida não começou até 2026-10-26 |
| A SPEC-045 (nova) alinha a skill e os documentos antes do Cap. 4 | Junta as pendências de skill desatualizada e o enquadramento que o orientador decidir |

A primeira entrega elegível é a SPEC-042, com o golden (SPEC-004) em paralelo, porque depende do humano escrever as perguntas. A SPEC-045 cabe em sessões com pouco recurso de máquina. Riscos: o marco Avaliação passou para 2026-11-05 e precisa do aval do orientador; a rodada leva de 2 a 3 dias na cota gratuita; a regra de "sem A3" no modo agêntico bloqueia o `/plano` da SPEC-010; a CLI de avaliação é um terceiro processo com o embedder carregado, então a rodada roda com o app parado.

Revisão de 2026-10-25, a pedido do humano: o roteamento de consultas por tipo de fonte (SPEC-036) foi avaliado e trocado por um modo multiagente (SPEC-039): um orquestrador aciona agentes especializados, cada um responsável por uma parte da resposta (código, documentação, o porquê, autoria), e um compositor junta as partes com citações, atrás da flag `MODO_MULTIAGENTE`. A SPEC-036 foi para `finalizadas/` como Abandonada, a SPEC-037 passou a ser a ablação do modo multiagente, e a coluna `fonte_esperada` saiu da SPEC-004. O modo contraria duas decisões que a skill `tcc-rag-fabrica` marcava como fechadas ("RAG, não agente" e "nenhuma comparação entre RAG e agentes"); o humano aprovou a mudança, e a SPEC-039 inclui a atualização da skill. O enquadramento no texto segue com o orientador. A prioridade continua baixa e o lugar no corte continua o primeiro. Risco: se o modo entrar como objetivo específico, os objetivos precisam ser revistos antes do Cap. 4.

Revisão de 2026-10-30 (segundo), a pedido do humano, para a fase de finalização. O humano tem cerca de 12 h de desenvolvimento, com o foco passando para a compreensão do que foi feito e a escrita:

| Mudança | Motivo |
| --- | --- |
| O RAG agêntico é o núcleo e a entrega; a configuração RAG simples sai da rodada, e a SPEC-037 (comparação entre os modos) é abandonada | Decisão do humano: a justificativa de desempenho vem da literatura, e o foco é a explicabilidade de cada agente e das escolhas finas (SPEC-047, nova) |
| A SPEC-048 (nova) junta três correções pequenas antes do congelamento | As pendências mandam corrigir a citação dentro de código, a linha do tempo e os trechos da abstenção antes da rodada |
| A SPEC-049 (nova) mede a ingestão de repositórios grandes e dimensiona o servidor | Pedido do humano: até aqui só repositórios pequenos foram ingeridos; a medida vem antes da rodada para não disputar a CPU |
| O golden vem pronto do humano, escrito no Claude Platform; a SPEC-004 fixa o formato, valida e importa | Decisão do humano; o formato fica na própria spec |
| A rodada tem quatro configurações, uma completa mais duas repetições do agêntico e do sem A3; o congelamento é conferido, não imposto | Decisão do humano; cabe na cota em 1 ou 2 dias |
| As SPEC-031, 011 e 012 ficaram enxutas: o RAGAS só com fidelidade e correção factual, o HNSW opcional | Cabe no orçamento sem perder a tabela CBB → métrica |
| A SPEC-034 (revisão da arquitetura) entra inteira, depois da rodada | Indispensável para o humano; depois da rodada, não conflita com as métricas nem muda o commit avaliado |
| A SPEC-035 foi reescrita como API mais CLI dos alunos, com o Streamlit inalterado, e fica no Bônus com a 041 | O objetivo do humano é a CLI; a busca na web foi reavaliada e fica depois dela |
| As SPEC-020, 021, 023, 027, 033, 037 e 040 foram abandonadas e, com a 036, movidas para a pasta nova `abandonadas/` | Fase de finalização; viram trabalhos futuros (SPEC-047) |

Ordem recomendada: 045, 047, 048, 049 (enquanto o humano escreve o golden), 004, 010 (a rodada roda em segundo plano), 031 e 012 (contra saídas falsas, durante a rodada), 011 e 034. Depois do merge da 048, um `/release` faz do commit avaliado uma tag (RNF03). Estimativa: cerca de 13,5 h no núcleo. Riscos: o marco Avaliação passa para cerca de 2026-11-08 e precisa do aval do orientador; o golden do humano está no caminho crítico (se atrasar, a 034 pode subir); o juiz do RAGAS ainda não foi escolhido; o objetivo 5 (utilidade percebida) segue com o orientador; os passos manuais adiados (008, 015, 017, 029, 043) somam cerca de 1 h, e o da 008 bloqueia a SPEC-012.

Revisão de 2026-11-02, a pedido do humano, que avaliou para o deploy um Postgres no lugar do SQLite e um bucket (armazenamento de objetos) para a camada bruta:

| Mudança | Motivo |
| --- | --- |
| A SPEC-053 (nova, Docs) registra em `docs/arquitetura/dados.md` cada armazenamento, para que serve e quem o usa | Pedido do humano; não muda as respostas avaliadas e cabe em sessão com pouca máquina |
| O Postgres e o armazenamento de objetos ficam como trabalhos futuros, em "Fora do roadmap" | Nenhum RF ou RNF os pede, e o custo não cabe nas cerca de 12 h que restam (detalhes abaixo) |
| Diretório do host e backup sem parar o app ficaram como sugestão na SPEC-053, sem spec | O humano aprovou só o documento |

Riscos: nenhum novo. A SPEC-053 fica fora do caminho crítico da avaliação.

Revisão de 2026-11-03, a pedido do humano, por orientação do orientador de publicar o artefato no Fabroku, a plataforma de deploy da Fábrica (Dokku):

| Mudança | Motivo |
| --- | --- |
| A SPEC-054 (nova, F2) põe o app e o worker no Fabroku: `Procfile`, variáveis no painel e a seção de operação; o [ADR-0033](../adr/0033-implantacao-no-fabroku.md) (Proposto) complementa o ADR-0012 | O painel cria o app, dá domínio com HTTPS e faz deploy pelo push, mas não monta volumes; os volumes, o caminho do Dockerfile e o nginx ficam com o admin (pendência nova) |
| O RNF10 sai de "Fora do roadmap" e passa para a SPEC-054 | O servidor deixou de ser desconhecido |
| A SPEC-034 fica registrada como concluída antes da rodada (2026-11-02) e sai da ordem de corte | Fecha a pendência "SPEC-034 antes da rodada"; a tag do commit avaliado vem depois do merge da 048 |
| A SPEC-048 vem antes da 052 | A 048 é F1, muda o que a SPEC-010 congela e não se corta; a 052 é documentação e só precisa vir antes do realinhamento da 012 e do Cap. 4, em sessões com pouca máquina |

Ordem recomendada: 054 (a parte de código e documentos, enquanto o admin configura o Fabroku), 048, 052 em paralelo, 004, 010, 031 e 012, e 011. Riscos: o marco Avaliação (cerca de 2026-11-08) está a cinco dias e o golden não começou; a 054 consome de 1 a 2 h das cerca de 12 h; o deploy depende do admin e da RAM do servidor, desconhecida; com o app na `main`, o servidor não muda durante a rodada, que roda local.

Revisão de 2026-11-22, a pedido do humano, para responder ao feedback dos usuários que pediram um jeito de compartilhar conversas entre si:

| Mudança | Motivo |
| --- | --- |
| A SPEC-056 (nova, F2) põe um link interno na conversa. Quem abre precisa estar logado e ter permissão no projeto, vê a conversa só para leitura, como estava ao ser compartilhada, e pode continuá-la numa conversa própria. O dono revoga o link | É a opção que o humano escolheu entre quatro: segue o controle de acesso do ADR-0016 e não liga quem recebe a quem compartilhou (RNF04) |
| O RF20 (novo) e o ADR-0034 (Proposto) são escritos dentro da SPEC-056 | A entrega muda a regra de que só o dono abre a conversa |
| A SPEC-056 vem antes do fluxo de avaliação | Decisão do humano. É F2 e não muda as respostas avaliadas |

Ordem recomendada: 056, depois 048, 052 em paralelo, 004, 010, 031 e 012, e 011. Riscos: o marco Avaliação (cerca de 2026-11-08) e o texto de meados de novembro já passaram sem o fluxo crítico começar; a SPEC-056 tem 10 critérios e adia esse fluxo; a tabela nova guarda dados sem prazo de retenção (pendência "Retenção dos dados pessoais").

Revisão de 2026-11-22 (segundo), a pedido do humano, com o golden de 50 perguntas pronto (`docs/eval/golden.jsonl`) e o estudo com os membros da Fábrica em andamento:

| Mudança | Motivo |
| --- | --- |
| A avaliação passa a ter dois resultados. O naturalístico é o estudo com os membros da Fábrica na versão de teste em 12 projetos, medido pelo questionário (fora do software) e pelos registros de uso (`consultas` e `feedback`). O técnico é o golden | O estudo já está em andamento, com o formulário enviado nesta semana |
| As SPEC-004, 010, 031 e 011 foram abandonadas, absorvidas pelas SPEC-057 (implementa tudo contra saídas falsas) e 058 (prepara o ambiente local, roda e coleta) | Pedido do humano: a preparação da avaliação em só duas specs. A 057 fica pronta antes do fechamento do formulário, e a rodada começa por volta de 2026-12-01 |
| A SPEC-048 foi abandonada | O humano não congela as implementações antes da avaliação. A rodada registra o SHA do commit avaliado, sem tag; as três pendências da 048 seguem abertas |
| O golden cobre dois projetos, Painel e Fabroku (não mais três): 12 perguntas de A1, 12 de A2, 16 de A3, 5 de A5 e 5 de abstenção. A leitura aceita `diretorio` opcional na autoria e SHA curto por prefixo, e o campo `esperado` prevalece sobre a categoria na pontuação | Decisão do humano, que escreveu o golden |
| Rodada única, sem repetições, nas quatro configurações. No Cruzado, as perguntas do Painel vão ao escopo do Fabroku e vice-versa. No sem A3, saem o especialista do porquê, a classe A3 e a revalidação; a linha do tempo fica | Decisão do humano. A falta de repetição vira limitação do aceite do RF19 |
| Recall@k e MRR no nível do ativo, com regra própria para a linha do tempo (presença no contexto fixo) e para a autoria (algum ativo A5 do repositório ou do diretório). Abstenção correta por origem, no Cruzado e no caso `fora_do_indice`, mais latência e tokens | Decisão do humano |
| O RAGAS mede fidelidade e correção factual, com um juiz fora do mapa de papéis, temperatura 0 e prompt congelado. `[geral]`, mermaid e a nota de ramo saem antes do juiz da fidelidade | Decisão do humano; fecha três pendências |
| O limiar fica o do perfil atual, sem calibração separada, declarado como limitação | Decisão do humano; fecha a pendência da calibração |
| Antes de qualquer reingestão, ao fim da semana de teste, o Chroma e o `catalogo.db` são copiados (primeiro critério da SPEC-058) | Permite medir depois a fidelidade sobre as consultas reais |
| A SPEC-012 é o primeiro corte; o marco Avaliação passa para cerca de 2026-12-05 | Decisão do humano; a rodada leva de 2 a 3 dias nas cotas gratuitas |

Ordem recomendada: 057 (agora, contra saídas falsas), 052 em paralelo em sessões com pouca máquina, 058 a partir do fechamento do formulário (cerca de 2026-12-01) e 012, se sobrar prazo. Riscos: o 401 na ingestão do `Fabroku_BackEnd` bloqueia a 058 se continuar; a rodada leva de 2 a 3 dias nas cotas gratuitas; nenhum deploy no Fabroku durante a semana de teste, para não trocar a versão em uso; o resultado central fica com 14 perguntas de A3 (as duas com `esperado` pontuam pelo aviso ou pelo rótulo); a SPEC-057 tem 12 critérios, acima da regra, por pedido do humano; o texto de meados de novembro já passou e a data nova fica com o orientador.

### Fora do roadmap

Requisitos vigentes que nenhuma spec cobre, com o motivo. Preenchido pelo `/roadmap`.

- **RF05 (base técnica externa, livros):** prioridade Won't e listado em "Fora do escopo" dos requisitos; não é memória organizacional, competiria com a classe A3 na recuperação e levanta questão de direito autoral. A confirmação ainda está em `memoria/pendencias.md`.
- **Roteamento de consultas por tipo de fonte ([SPEC-036](abandonadas/036-roteamento-consultas.md)):** substituído pelo modo multiagente (SPEC-039) a pedido do humano no roadmap de 2026-10-25.
- **Comparação entre os modos simples e agêntico ([SPEC-037](abandonadas/037-ablacao-multiagente.md)):** o agêntico é o artefato; a justificativa de desempenho vem da literatura (roadmap de 2026-10-30, segundo).
- **Não regressão do embedder ([SPEC-033](abandonadas/033-nao-regressao-embedder.md)):** item 2 da ordem de corte; o EmbeddingGemma 2 fica justificado pela literatura (ADR-0023).
- **Busca híbrida ([SPEC-020](abandonadas/020-busca-hibrida.md)), MCP ([021](abandonadas/021-mcp.md)), chunking configurável ([023](abandonadas/023-chunking-configuravel.md)), embedder pelo admin ([027](abandonadas/027-provedor-embeddings.md)) e persona ([040](abandonadas/040-persona-usuario.md)):** fase de finalização; trabalhos futuros (roadmap de 2026-10-30, segundo).
- **Diretivas do ADR-0029 (conexões com provedores cifradas no banco):** sem spec. Recomendação: depois da avaliação ou como trabalho futuro, porque mexem na composição e em segredos perto da rodada. A decisão segue na pendência "Quando implementar as diretivas do ADR-0029".
- **Ablação por etapa do modo agêntico** (só a busca por classe com uma chamada, sem os especialistas, sem o verificador): sugestão da SPEC-039. Custaria mais configurações na rodada e fica como trabalho futuro (roadmap de 2026-10-25, segundo).
- **Postgres no lugar do SQLite (roadmap de 2026-11-02):** a arquitetura comporta a troca, porque o acesso passa por portas. Mas nenhum RF ou RNF a pede: são 2 processos e poucas dezenas de usuários, e o SQLite em WAL dá conta. O custo estimado é de 5 a 9 h, sem migrar os dados, que o humano aceita apagar: 23 migrações no outro dialeto, a fila com `FOR UPDATE SKIP LOCKED`, os gatilhos de `perfis`, os testes e um Postgres no CI. Também substitui o ADR-0008 e acrescenta uma dependência e um contêiner. O índice continuaria no Chroma; só o pgvector unificaria, e isso troca o índice avaliado. Trabalho futuro.
- **Armazenamento de objetos (bucket) para a camada bruta (roadmap de 2026-11-02):** o clone do git precisa de sistema de arquivos (`git log`, `ls-tree`, `cat-file`), então só os JSON e os documentos iriam para o bucket, e o clone continuaria em disco. Os dados já ficam num lugar só, o volume `dados`, e somam cerca de 1 GB nos 46 repositórios. Trabalho futuro, com ADR que altere o 0009 se voltar.
- **Compartilhamento por e-mail, exportação e link público (roadmap de 2026-11-22):** compartilhar com pessoas escolhidas pelo e-mail mostraria os e-mails dos usuários a quem não é admin e ligaria o pseudônimo a um e-mail (RNF04). Exportar a conversa em Markdown tiraria o conteúdo do controle de acesso; fica como sugestão na SPEC-056. O link público, sem login, exporia repositórios privados e projetos restritos.
- **Repetições da rodada (roadmap de 2026-11-22, segundo):** a rodada é única, por decisão do humano. A dispersão pedida no aceite do RF19 fica como limitação declarada na SPEC-058.
- **Calibração do limiar num conjunto separado (roadmap de 2026-11-22, segundo):** vale o limiar do perfil atual, declarado como limitação.
- **Fidelidade sobre as consultas reais do teste (roadmap de 2026-11-22, segundo):** possível depois, com a cópia do Chroma e do `catalogo.db` feita na SPEC-058; sem spec.
- **Correções da SPEC-048 (citação dentro de código, texto da linha do tempo e trechos da abstenção):** abandonada em 2026-11-22; as pendências seguem abertas como limitação ou trabalho futuro.
- **O modo simples na rodada:** desde o roadmap de 2026-10-30 (segundo), não entra em nenhuma configuração; fica no código como queda do modo agêntico.

## Abertura pontual de 2026-10-30 — SPEC-050

O humano pediu a melhoria do login e do depurador, aprovou a direção de produto de tecnologia dentro do Streamlit e autorizou a abertura formal. A SPEC-050 entra em Complementos, antecipada nesta branch, sem reordenar as entregas da avaliação. O pedido inclui a alteração local do `.gitignore` para o apoio do Codex (ADR-0031, Proposto). Concluída em 2026-10-30.
