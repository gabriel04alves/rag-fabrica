# SPEC-025: Linha do tempo e perguntas de histórico

- **Status:** Em andamento (2026-10-25)
- **Tipo:** feat
- **Requisitos:** RF15, RF12, RF06, RF08 (perguntas da classe A3)
- **CBBs:** B2, C2
- **ADRs relacionados:** ADR-0003, ADR-0009, ADR-0017
- **Depende de:** SPEC-003, SPEC-007
- **Marco:** Melhoria das respostas (2026-10-26)
- **Branch:** `feat/025-linha-do-tempo`
- **PR:** [#36](https://github.com/gabriel04alves/rag-fabrica/pull/36)

## Objetivo

Perguntas sobre o histórico de um projeto ("como foi o desenvolvimento?", "o que mudou ao longo do tempo?") passam a ter respostas concisas que cobrem o período inteiro, e não só os oito trechos que caem no top-k. Para isso, a ingestão gera uma linha do tempo por repositório, e os trechos da classe A3 chegam datados e em ordem cronológica.

## Fora do escopo

- Agrupar os commits de um PR integrado no ativo do PR; fica como sugestão.
- Resumir com LLM na ingestão: a linha do tempo sai só de regras, para ser reprodutível (RNF03).
- Busca em várias etapas ou laço decidido pelo modelo: isso faria do sistema um agente (regra 1 da skill `tcc-rag-fabrica`).
- Autoria na linha do tempo (SPEC-008).
- Perguntas de histórico como categoria do golden (pendência do RF08).
- O filtro de classe da ablação "sem A3": entra na SPEC-010. Aqui só se garante que a linha do tempo é da classe A3.
- Pôr a linha do tempo no contexto de toda resposta, como o mapa da SPEC-038, ou detectar a pergunta de histórico por gatilho. Se o passo manual mostrar que a busca não a acha, a decisão volta ao humano (Riscos).
- A data de coleta das discussões na camada bruta: tem pendência própria, para a SPEC-010.

## Pronto quando

- [ ] A ingestão gera, por repositório, a linha do tempo da classe A3, montada só com regras e sem LLM: por mês, a contagem de commits, os títulos dos PRs integrados e as issues abertas e fechadas, com os títulos mascarados. É um ativo só quando cabe num chunk; em repositório grande, divide-se em ativos por período consecutivo, cada um num chunk (RF15, RF18, teste).
- [ ] A citação da linha do tempo leva a um link clicável do GitHub, a página de commits filtrada pelo período do ativo citado (RF12, teste).
- [ ] Todo chunk da classe A3 tem a data nos metadados do Chroma, e o rótulo da fonte mostra a data, como "PR #8, 2024-05-15"; a fonte guardada na conversa mantém a data ao reabrir (teste).
- [ ] No prompt, os trechos da classe A3 vão em ordem cronológica, e uma regra fixa nas `INSTRUCOES` pede resumo cronológico nas perguntas de histórico; o registro da consulta mantém a ordem da busca (teste).
- [ ] A linha do tempo é da classe A3 (`raciocinio`), e por isso o filtro de classe da ablação "sem A3" (SPEC-010) a tira junto (teste).
- [ ] A pergunta "como foi o desenvolvimento do projeto ao longo do tempo?" sobre o `fabricaTransparencia` cobre do primeiro ao último mês com commits, citando a linha do tempo, e o link da citação abre a página de commits do período (passo manual descrito na Verificação). Limitação aceita pelo humano: na formulação curta "qual o histórico do projeto?" a busca nem sempre traz a linha do tempo (Desvios e notas).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

### O que a leitura mostrou

| Achado | Consequência |
| --- | --- |
| O JSON bruto de issues e PRs não tem `closedAt` nem `mergedAt` (`DISCUSSOES_ISSUES`, `DISCUSSOES_PRS`) | A consulta GraphQL ganha os dois campos, e o passo manual coleta de novo (`rag-worker ingerir`, sem `--reprocessar`). Na camada bruta antiga, sem as datas, o PR integrado e a issue fechada entram no mês em que foram abertos |
| `Ativo`, `Chunk` e `Fonte` não têm data; ela só está no texto do cabeçalho | Campo `data` (ISO `AAAA-MM-DD`) nos três, no metadado do Chroma e no JSON da fonte em `mensagens` |
| O chunking parte o ativo em janelas de 60 linhas e 4.000 caracteres, e o chunk não sabe que meses cobre | A linha do tempo já sai da prata em ativos por período que cabem num chunk. O período fica no caminho (`linha-do-tempo/2024-01/2024-06`), e o link sai dele |
| O filtro da ablação "sem A3" ainda não existe (SPEC-010) | O critério passa a conferir a classe; o filtro fica na SPEC-010 |
| `consultas.trechos` guarda a ordem da busca, que o MRR usa (SPEC-031) | A ordem cronológica vale só para o contexto do LLM, não para o registro |

### Mudanças por módulo

| Módulo | Mudança | Serve a |
| --- | --- | --- |
| `dominio/modelos.py` | `TipoFonte.LINHA_DO_TEMPO`. `Discussao` ganha `fechada_em` e `integrada_em`, opcionais. `Ativo`, `Chunk` e `Fonte` ganham `data`. `Fonte.permalink()` da linha do tempo: `<repo>/commits/<sha>?since=AAAA-MM-01&until=AAAA-MM-<último dia>`. `Fonte.rotulo()`: "PR #8, 2024-05-15", "issue #3, …", "commit abc1234, …" e "linha do tempo, 2024-01 a 2024-06" | RF12, RF15 |
| `aplicacao/selecao.py` | `CLASSE_POR_FONTE[LINHA_DO_TEMPO] = RACIOCINIO` | RF15, C2 |
| `adaptadores/github.py` | `closedAt` nas issues; `closedAt` e `mergedAt` nos PRs; `_issue` e `_pr` os leem com `.get`, por causa da camada bruta antiga | RF15 |
| `aplicacao/ativos.py` | `data` nos ativos de issue e PR (abertura) e de commit. `_de_linha_do_tempo`: um bloco por mês com atividade, com os commits de todos os ramos, os PRs integrados e as issues abertas e fechadas; títulos mascarados; teto de títulos por mês e categoria ("e mais N"); os meses se juntam em períodos enquanto o texto cabe em 55 linhas e 3.500 caracteres. A mesma camada bruta dá o mesmo texto (RNF03). O cabeçalho, repetido em cada chunk, diz "Linha do tempo (histórico do desenvolvimento) de <repo>, de 2024-01 a 2024-06" | RF15, RF18, C2, B2 |
| `aplicacao/ingerir.py` | `_chunks` copia `ativo.data` | RF12 |
| `adaptadores/chroma.py` | Metadado `data`, omitido quando vazio, e lido com `meta.get("data", "")` nas collections antigas | RF12 |
| `adaptadores/sqlite/__init__.py` | `data` no JSON da fonte em `mensagens`, lido com `.get` | RF06, RF12 |
| `aplicacao/prompt.py` | Regra fixa nas `INSTRUCOES`: em pergunta sobre histórico, evolução ou o que mudou, resumo cronológico conciso por período, do primeiro ao último mês que os trechos mostram, com a linha do tempo para cobrir o período, os outros trechos A3 para o detalhe e citação. O hash das `INSTRUCOES` muda | B2 |
| `aplicacao/responder.py` | `em_ordem_cronologica(trechos)`: as posições ocupadas por trechos A3 recebem esses mesmos trechos ordenados pela data, e os outros ficam onde estão. Vale para o contexto e para a numeração das citações; `registro.trechos` fica na ordem da busca | B2, RF19 |

Sem porta nova, tabela, migração, dependência nem ADR: o tipo de fonte, o metadado e os campos da GraphQL seguem o ADR-0003 (collection por repositório), o ADR-0009 (camada bruta) e o ADR-0017 (commits de todos os ramos). Os contratos do import-linter não mudam.

### Desenho da linha do tempo

```
Linha do tempo (histórico do desenvolvimento) de fabricadesoftware-ifc/fabricaTransparencia, de 2024-03 a 2024-11
Por mês: commits em todos os ramos, PRs integrados e issues abertas e fechadas.

2024-03: 14 commits.
  PRs integrados: #2 Estrutura inicial; #3 Página de despesas.
  Issues abertas: #1 Definir layout.
2024-04: 9 commits.
  Issues fechadas: #1 Definir layout.
```

- Mês sem atividade fica de fora; o período vai do primeiro ao último mês com atividade.
- O mês do commit vem da data registrada pelo git (`%aI`); o de PR e issue, das datas do GitHub (UTC).
- A `data` do ativo é o primeiro dia do período, para ordenar com os outros A3.
- O link aponta para a página de commits no SHA do ramo padrão, que mostra só os commits desse ramo; a contagem soma todos os ramos (ADR-0017), e o texto diz isso.

### Verificação de cada critério

| Critério | Como |
| --- | --- |
| Linha do tempo por regras, mascarada | `tests/aplicacao/test_linha_do_tempo.py`: commits, PRs integrados e issues por mês; o PR fechado sem integrar fica de fora; segredo plantado no título sai mascarado; a mesma entrada dá o mesmo texto; repositório grande vira mais de um ativo, cada um num chunk só (`janelas_com_cabecalho`); camada bruta sem `mergedAt` cai no mês de abertura |
| Link do período | Teste do domínio: `permalink()` com `since` e `until`, inclusive fevereiro e dezembro |
| Data nos metadados e no rótulo | `test_chroma.py` (ida e volta do metadado; collection antiga sem `data`), `test_ativos.py` (issue, PR e commit com data), teste do rótulo, `test_sqlite_conversas.py` (fonte reaberta com data), `test_rastreador.py` (`closedAt` e `mergedAt`) |
| Ordem cronológica e regra fixa | `test_prompt.py` (regra nas `INSTRUCOES`, hash novo); `test_responder.py`: o contexto mandado ao gerador tem os A3 em ordem de data nas posições deles, e `consultas.trechos` fica na ordem da busca |
| Classe A3 | Teste: todo ativo de linha do tempo tem `ClasseAtivo.RACIOCINIO`, e um filtro por classe diferente de A3 o tira |
| Passo manual | `rag-worker ingerir fabricadesoftware-ifc/fabricaTransparencia` (coleta de novo, com as datas novas); no chat, "Qual o histórico do projeto?"; conferir o primeiro e o último mês contra `git log --remotes --no-merges --format=%as` no clone, a citação da linha do tempo e o link da página de commits. Registro em `testes-manuais/025-linha-do-tempo.md` |
| Fronteiras e suíte | `uv run lint-imports` e `uv run pytest` |

### Riscos

| Risco | Mitigação |
| --- | --- |
| A busca não traz a linha do tempo para "qual o histórico do projeto?", como aconteceu com o mapa (20º lugar na SPEC-038) | Cabeçalho com "linha do tempo", "histórico" e "desenvolvimento" em cada chunk. Se o passo manual falhar, parar e levar ao humano: contexto fixo como o mapa, ou a limitação registrada |
| Coletar de novo muda as discussões do `fabricaTransparencia` (issues e PRs mudam com o tempo) | Esperado; a data de coleta segue na pendência própria |
| O GitHub ignorar `since` e `until` na página de commits | Conferir no passo manual; se falhar, registrar em `aprendizados.md` e trocar pelo histórico no SHA, com o período no rótulo |
| Mais ativos A3 disputando o top-k com A1 e A2 | Em geral um ou dois chunks por repositório; anotar na pendência "Classes presentes em cada configuração" |
| Prazo: o marco é 2026-10-26 | Tarefas pequenas; pela ordem de corte, o que não fechar vai para depois da avaliação |

### Rastreio

| Parte | RF | CBB | Métrica da avaliação |
| --- | --- | --- | --- |
| Linha do tempo e datas nos A3 | RF15, RF18 | C2 | Recall@k e fidelidade das perguntas de histórico, se o golden as tiver (pendência do RF08) |
| Link do período e rótulo com data | RF12 | B2 | Taxa de respostas com fonte clicável |
| Ordem cronológica e regra fixa | RF06, RF08 | B2 | Fidelidade e relevância (RAGAS) nas perguntas A3; entra no artefato avaliado como iteração da DSR, sem medida própria |
| Classe A3 da linha do tempo | RF15, RF19 | C2, Avaliação | Configuração "RAG sem A3" |

## Tarefas

- [x] 1. Domínio: `TipoFonte.LINHA_DO_TEMPO` (classe A3 em `selecao.py`), `data` em `Ativo`, `Chunk` e `Fonte`, `fechada_em` e `integrada_em` em `Discussao`; rótulo com data e link do período (testes do domínio)
- [x] 2. GitHub: `closedAt` e `mergedAt` na GraphQL e na leitura da camada bruta, com a antiga sem os campos (`test_rastreador.py`)
- [x] 3. Datas nos ativos A3 e nos chunks: issue, PR e commit na prata, `ingerir._chunks`, metadado do Chroma e fonte em `mensagens` (testes de ativos, Chroma e SQLite)
- [x] 4. Linha do tempo na prata: blocos por mês, períodos que cabem num chunk, títulos mascarados, classe A3 (`test_linha_do_tempo.py`)
- [x] 5. Ordem cronológica dos trechos A3 no contexto, sem mexer no registro (`test_responder.py`)
- [x] 6. Regra fixa de resumo cronológico nas `INSTRUCOES`, com o hash novo (`test_prompt.py`)
- [x] 7. Documentos: `visao-geral.md` (tipo de fonte, prata, fluxo da pergunta), `requisitos/funcionais.md` (RF12 e RF15), `glossario.md` (linha do tempo), pendência "Classes presentes em cada configuração" e `testes-manuais/025-linha-do-tempo.md`
- [x] 8. Passo manual: coletar de novo o `fabricaTransparencia` e perguntar o histórico no chat (parou no risco da busca; o humano escolheu registrar a limitação, 2026-10-25)
- [x] 9. Refazer o passo manual com "Como foi o desenvolvimento do projeto ao longo do tempo?" e conferir meses, citação, link do período e data ao reabrir a conversa

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- **Origem (roadmap de 2026-10-18):** a verificação da SPEC-003 mostrou que as respostas de histórico acertam, mas só cobrem os oito trechos recuperados. O humano pediu respostas de histórico mais concisas e completas. A linha do tempo segue a ideia de resumos hierárquicos da literatura (RAPTOR) sem LLM na ingestão.
- **Efeito na avaliação:** só aparece nas métricas se o golden tiver perguntas de histórico (pendência do RF08).
- **Título cortado (implementação, 2026-10-25):** além do teto de 5 títulos por mês e categoria, cada título é cortado em 80 caracteres ("…"), depois de mascarado. Sem o corte, um mês com títulos longos (o GitHub aceita 256 caracteres) passaria de 3.500 caracteres e não caberia num chunk.
- **Período de um mês (implementação):** o cabeçalho diz "em 2024-03" e o rótulo "linha do tempo, 2024-03", em vez de "de 2024-03 a 2024-03". Mês sem commit, mas com PR ou issue, diz "sem commits".
- **Segredo contado uma vez (implementação):** o título já é mascarado e contado no ativo da issue ou do PR; a linha do tempo mascara de novo sem somar ao total de `segredos_mascarados`.
- **A3 sem data (implementação):** um trecho A3 de collection anterior à SPEC-025, sem `data`, vai para o fim das posições A3 no contexto.
- **Passo manual parado (tarefa 8, 2026-10-25):** na pergunta do critério, a linha do tempo ficou em 9º lugar na busca (0,278, contra 0,277 do 8º), e a resposta (consulta 54) não a citou e começou em 2024-05, não em 2024-03. Nas perguntas "como foi o desenvolvimento…" e "o que mudou…", ela fica em 3º e 6º lugar. Pelos Riscos, a decisão volta ao humano: contexto fixo como o mapa, ou a limitação registrada. Detalhes em [`testes-manuais/025-linha-do-tempo.md`](../../testes-manuais/025-linha-do-tempo.md).
- **Limitação registrada (decisão do humano, 2026-10-25):** a linha do tempo não vai para o contexto fixo, como o mapa. Em "qual o histórico do projeto?" ela pode ficar fora dos 8 trechos (9º lugar, por 0,001 de distância); em formulações mais longas ela entra (3º e 6º). O critério passou a usar a formulação que a recupera, e a tarefa 9 refaz o passo manual com ela. A busca híbrida (SPEC-020) pode melhorar o ranqueamento e deve repetir esta pergunta na verificação. Vale como limite no texto do TCC.
- **Testes que contam ativos (implementação):** `test_ativos.py`, `test_ingerir.py`, `test_segredo_plantado.py` e `test_chat.py` passaram a contar a linha do tempo e a data no rótulo.

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
