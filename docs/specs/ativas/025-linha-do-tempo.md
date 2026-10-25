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

- [x] A ingestão gera, por repositório, a linha do tempo da classe A3, montada só com regras e sem LLM: por mês, a contagem de commits, os títulos dos PRs integrados e as issues abertas e fechadas, com os títulos mascarados. É um ativo só quando cabe num chunk; em repositório grande, divide-se em ativos por período consecutivo, cada um num chunk (RF15, RF18, teste).
- [x] A citação da linha do tempo leva a um link clicável do GitHub, a página de commits filtrada pelo período do ativo citado (RF12, teste).
- [x] Todo chunk da classe A3 tem a data nos metadados do Chroma, e o rótulo da fonte mostra a data, como "PR #8, 2024-05-15"; a fonte guardada na conversa mantém a data ao reabrir (teste).
- [x] No prompt, os trechos da classe A3 vão em ordem cronológica, e uma regra fixa nas `INSTRUCOES` pede resumo cronológico nas perguntas de histórico; o registro da consulta mantém a ordem da busca (teste).
- [x] A linha do tempo é da classe A3 (`raciocinio`), e por isso o filtro de classe da ablação "sem A3" (SPEC-010) a tira junto (teste).
- [x] A pergunta "como foi o desenvolvimento do projeto ao longo do tempo?" sobre o `fabricaTransparencia` cobre do primeiro ao último mês com commits, citando a linha do tempo, e o link da citação abre a página de commits do período (passo manual descrito na Verificação). Limitação aceita pelo humano: na formulação curta "qual o histórico do projeto?" a busca nem sempre traz a linha do tempo (Desvios e notas).
- [x] `uv run lint-imports` passa (RNF01).
- [x] Testes passam.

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

### Verificação

**Data:** 2026-10-25. **Commit verificado:** `7c130b5` (árvore limpa; o código é o de `e637f8c`, e os commits seguintes só mudam documentação).

| Critério | Como | Resultado |
| --- | --- | --- |
| Linha do tempo por regras, mascarada, em ativos que cabem num chunk | `tests/aplicacao/test_linha_do_tempo.py` (atividade por mês, segredo mascarado, mesma entrada dá o mesmo texto, teto de títulos, repositório grande em períodos de um chunk, camada bruta sem datas) | Passou |
| Citação leva ao link do GitHub com o período | `tests/dominio/test_modelos.py` (link e rótulo por tipo de fonte) e a conferência no GitHub: `?since=2024-09-01&until=2024-10-31` lista só 2 commits | Passou |
| Data nos metadados do Chroma, no rótulo e na fonte reaberta | `test_chroma.py::test_data_vai_e_volta_nos_metadados_e_vazia_e_omitida`, `test_sqlite_conversas.py::test_fonte_reaberta_mantem_a_data_e_a_antiga_volta_sem`, `test_ativos.py`, `test_modelos.py::test_rotulo_dos_a3_mostra_a_data`; no app, as 8 fontes da consulta 55 mantêm a data ao reabrir | Passou |
| Ordem cronológica no prompt, regra fixa e registro na ordem da busca | `test_responder.py::test_contexto_vai_em_ordem_cronologica_e_o_registro_na_ordem_da_busca`, `test_prompt.py::test_instrucoes_fixas_do_resumo_cronologico` | Passou |
| Linha do tempo é da classe A3 e o filtro de outra classe a tira | `test_linha_do_tempo.py::test_e_da_classe_a3_e_o_filtro_de_outra_classe_a_tira` | Passou |
| Pergunta de histórico sobre o `fabricaTransparencia` cobre do primeiro ao último mês, cita a linha do tempo e o link abre o período | Passo manual com "Como foi o desenvolvimento do projeto ao longo do tempo?" (consulta 55), feito na sessão de `/implementar` com o app local e o índice `d388e5a`; resultado em [`testes-manuais/025-linha-do-tempo.md`](../../testes-manuais/025-linha-do-tempo.md). Cobriu 2024-03 a 2025-11, as contagens mensais batem com o `git log`, e a fonte [1] é a linha do tempo. Com "Qual o histórico do projeto?" a linha do tempo não entra na busca (limitação aceita, ver Desvios e notas) | Passou, com a formulação mais longa |
| `uv run lint-imports` passa | Comando | Passou |
| Testes passam | `uv run pytest` | Passou |

O passo manual não foi repetido nesta rodada: foi feito pelo agente, com o consentimento do humano ao termo da pesquisa, e não há mudança de código desde então.

```
$ uv run pytest -q
946 passed, 3 deselected, 5 warnings in 40.09s
$ uv run lint-imports
Contracts: 8 kept, 0 broken.
```

## Revisão acadêmica

**Data:** 2026-10-25. **Commit revisado:** `77c27e0`.

**CBBs e objetivos:** C2 (a linha do tempo e as datas são da classe A3, por regras e sem LLM) e B2 (resumo cronológico com citação clicável). Avança o objetivo específico 4 (recuperação em linguagem natural com citação de fontes) e, em parte, o 3 (classificação dos ativos). Etapa da DSR: projeto e desenvolvimento, com demonstração no passo manual das consultas 54 e 55.

Sem ressalva: rastreio (RF12, RF15, C2, B2), RAG e não agente (no máximo duas chamadas; a reordenação por data é determinística), avaliação honesta (o mesmo `responder`; `consultas.trechos` fica na ordem da busca, que o MRR usa), escopo, prazo (fecha antes do marco de 2026-10-26) e divergências (só a conhecida dos commits em inglês).

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| A contagem de commits da linha do tempo (todos os ramos) não bate com a página do link (ramo padrão): setembro de 2024 tem 3 no texto e 1 na página | Registrar como pendência | `pendencias.md`, "Contagem de commits e link da linha do tempo" |
| A linha do tempo é A3 sem registrar decisão, e a ablação "RAG sem A3" a remove | Registrar como pendência | `pendencias.md`, "Linha do tempo na classe A3 e a ablação" |
| O golden não tem perguntas de histórico, então nada mede a entrega | Registrar como pendência | `pendencias.md`, "Perguntas de histórico no golden" |
| A busca não traz a linha do tempo para "Qual o histórico do projeto?" | Aceito pelo humano na tarefa 8 (2026-10-25), sem contexto fixo | Desvios e notas; repetir a pergunta depois da SPEC-020 |

**Para o texto:**
- **Cap. 4, decisão de projeto:** a linha do tempo é um resumo hierárquico, no espírito do RAPTOR, mas por regras e sem LLM na ingestão, para a ingestão ser reprodutível (RNF03). Cada período cabe num chunk; o link do período filtra a página de commits no GitHub (conferido).
- **Cap. 4, decisão de projeto:** os trechos A3 vão ao modelo em ordem de data, e o registro da consulta mantém a ordem da busca, para o MRR não mudar.
- **Cap. 5, número:** posição da linha do tempo na busca por formulação (9º, 3º, 6º e 1º) e a diferença de 0,001 que a deixou fora dos 8 trechos. Serve de exemplo da sensibilidade da recuperação à formulação.
- **Cap. 5, validade:** a contagem em todos os ramos contra o link do ramo padrão, e a linha do tempo dentro da A3 na ablação (pendências acima).
- **Pergunta da banca que abre:** por que um resumo derivado de atividade é A3, e se isso não infla o resultado central.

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
