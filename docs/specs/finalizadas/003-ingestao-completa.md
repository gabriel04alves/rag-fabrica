# SPEC-003: Ingestão completa: issues, PRs e commits de todos os ramos, classificação e filtro de segredos

- **Status:** Concluída (2026-10-18)
- **Tipo:** feat
- **Requisitos:** RF15, RF18, RF12, RNF02
- **CBBs:** C1, C2
- **ADRs relacionados:** ADR-0003, ADR-0009, ADR-0010, ADR-0011, ADR-0017
- **Depende de:** SPEC-001
- **Marco:** Fatia vertical (2026-10-21)
- **Branch:** `feat/003-ingestao-completa`
- **PR:** [#7](https://github.com/gabriel04alves/rag-fabrica/pull/7)

## Objetivo

A ingestão passa a cobrir a classe A3 (issues, PRs com comentários de revisão e mensagens de commit), guarda a camada bruta em disco, classifica todo ativo na taxonomia e mascara segredos antes do embedding. Uma pergunta de "por quê" passa a ser respondida citando uma issue ou um PR, que é o diferencial da tese.

## Fora do escopo

- Sincronização incremental e agendada (SPEC-015); aqui cada ingestão é completa.
- Autoria por arquivo, classe A5 (SPEC-008).
- Upload de documentos (SPEC-016).
- Arquivos de todos os ramos, com deduplicação de blobs e escolha do SHA citado (SPEC-024); aqui os arquivos seguem do ramo padrão.
- Medir a acurácia da classificação numa amostra (SPEC-012).
- Autor de issue, PR, comentário ou commit no chunk ou na resposta (classe A5, SPEC-008).
- Botão de reprocessar na interface: o reprocessamento entra pela CLI e pelo parâmetro do job; a ação na página fica com a SPEC-005.
- Persistir a camada prata numa tabela de ativos no SQLite: a prata continua em memória no worker, como em `visao-geral.md` (a skill `tcc-rag-fabrica` a põe no catálogo; ver "Desvios e notas").

## Pronto quando

- [x] O worker coleta issues, PRs com comentários de revisão e as mensagens de commit de todos os ramos do remoto, cada commit uma vez e sem os commits de merge (ADR-0017), e grava o JSON bruto em disco; reprocessar o repositório lê do disco, sem chamar a API (ADR-0009, teste).
- [x] Todo chunk no Chroma tem a classe vinda do `Enum` do domínio, pela regra: código é A1; README, docs e ADR são A2; issue, PR, comentário de revisão e mensagem de commit são A3 (RF15, teste).
- [x] Um token de teste plantado num arquivo, numa issue e numa mensagem de commit de um repositório de teste não aparece no índice, no SQLite nem no resultado do job; a contagem de segredos mascarados vai para o resultado (RF18, teste).
- [x] A citação de uma issue ou de um PR leva ao link dele no GitHub, e a de um commit, ao link do commit (RF12, teste).
- [x] Uma pergunta de "por quê" sobre o repositório ingerido é respondida citando ao menos uma issue ou PR (passo manual descrito na Verificação).
- [x] Cada execução registra em `jobs` o status, a contagem de ativos por classe e os erros, sem falha silenciosa. Se a SPEC-002 ainda não tiver criado a tabela `jobs`, esta spec cria a versão mínima (RNF02, teste).
- [x] Os parâmetros do HNSW ficam fixos e registrados por collection: na configuração da collection e no resultado da ingestão (RNF03, teste).
- [x] `uv run lint-imports` passa (RNF01).
- [x] Testes passam.

## Plano

### Visão

A ingestão da SPEC-001 lê só arquivos do ramo padrão. Esta spec põe uma camada prata explícita entre a coleta e o chunking:

1. **Bruta (disco):** o clone, como hoje, e o JSON de issues e PRs como veio da GraphQL (ADR-0009).
2. **Prata (memória do worker):** cada arquivo, issue, PR e commit vira um `Ativo` com classe, tipo de fonte, localizador e texto já mascarado (RF15, RF18).
3. **Índice (Chroma):** os ativos viram chunks, com o tipo de fonte nos metadados, na mesma collection do repositório (ADR-0003).

Nenhuma dependência nova: a GraphQL segue com `urllib`, e o filtro de segredos usa `re`, com padrões de credencial conhecidos, sem uma biblioteca de varredura.

### Domínio (`dominio/`)

| Entidade | Conteúdo | Serve |
| --- | --- | --- |
| `TipoFonte` (`Enum`, novo) | `codigo`, `doc`, `issue`, `pr`, `commit` | RF12, RF15, ablação sem A3 |
| `Discussao` e `Comentario` (novos) | Issue ou PR: número, título, corpo, estado, data e comentários; o comentário tem corpo, data e, se for de revisão, o caminho do arquivo. Sem autor (SPEC-008) | RF15, C1 |
| `MensagemCommit` (nova) | SHA, data, mensagem e arquivos tocados. Sem autor | RF15, ADR-0017 |
| `Ativo` (novo) | Camada prata: tipo de fonte, classe, localizador (`src/app.py`, `issues/12`, `pull/7`, `commit/<sha>`), SHA, título e texto mascarado | C2 |
| `Chunk` e `Fonte` (estendidos) | Ganham `tipo_fonte`. `Fonte.permalink()` passa a depender do tipo: blob no SHA com linhas (arquivo), `/issues/N`, `/pull/N` ou `/commit/<sha>`. `Fonte.rotulo()` dá o texto do link | RF12 |
| `ResultadoIngestao` (novo) | `RepositorioIndexado` mais ativos por classe e por tipo, segredos mascarados e parâmetros do HNSW | RNF02, RNF03 |

### Portas (`portas/`)

| Porta | Mudança | Adaptador |
| --- | --- | --- |
| `Coletor` | `capturar(repositorio, atualizar=True)`; com `atualizar=False`, lê o clone sem `fetch` | `ColetorGit` |
| `Historico` | Novo `mensagens(repositorio) -> list[MensagemCommit]`: `git log --remotes=origin --no-merges` com os arquivos tocados, cada commit uma vez | `ColetorGit` |
| `Rastreador` (nova) | `discussoes(repositorio, atualizar=True) -> list[Discussao]`. Com `atualizar`, consulta a GraphQL e grava o JSON bruto em `dados/bruto/<owner>/<nome>.discussoes.json`; sem, lê do disco e falha se o arquivo não existe | `adaptadores/github.py` |
| `IndiceVetorial` | Novo `configuracao(colecao) -> dict`, que o adaptador já tem, para registrar o HNSW | `IndiceChroma` |

- A GraphQL pede issues e PRs de todos os estados, com comentários da conversa, corpos de review e threads de revisão com o caminho do arquivo. Não pede e-mail.
- O erro do adaptador segue a regra da SPEC-002: status e operação, nunca corpo nem cabeçalho (RNF05).
- O JSON bruto fica fora do Chroma e do SQLite, como o clone: a camada bruta guarda o que veio do GitHub, segredo inclusive, e o filtro age na prata.

### Casos de uso e regras (`aplicacao/`)

| Módulo | O que muda | Serve |
| --- | --- | --- |
| `segredos.py` (novo) | `mascarar(texto) -> (texto, ocorrencias)`. Padrões: tokens do GitHub (`ghp_`, `gho_`, `ghs_`, `ghu_`, `ghr_`, `github_pat_`), chave Google (`AIza…`), AWS (`AKIA…`), Slack (`xox?-`), Stripe (`sk_live_`), JWT, bloco de chave privada, URL com usuário e senha, e atribuição de `password`, `senha`, `secret`, `token`, `api_key` e `SECRET_KEY` a um literal entre aspas com 8 caracteres ou mais. A troca é por `[segredo removido]` | RF18 |
| `selecao.py` | A regra fica em um lugar: arquivo de documentação, ou qualquer arquivo em `docs/` ou num diretório de ADR, é A2; código é A1; issue, PR e commit são A3, por origem | RF15 |
| `ativos.py` (novo) | Monta os `Ativo`s: arquivo (texto do arquivo), discussão (cabeçalho `Issue #12: título (estado)`, corpo e comentários, cada comentário de revisão com o caminho) e commit (cabeçalho com o SHA curto, mensagem e até 20 arquivos tocados). O texto é mascarado aqui, antes de qualquer chunk | RF15, RF18 |
| `chunking.py` | Discussões e commits usam a mesma janela; a partir do segundo chunk, o cabeçalho se repete, e o teto em caracteres desconta o tamanho dele | B2 |
| `ingerir.py` | `Ingerir(repositorio, reprocessar=False)`: coleta (com `atualizar = not reprocessar`), ativos, chunks, embeddings e índice; devolve `ResultadoIngestao` | C1, C2, ADR-0009 |
| `execucao.py` | O job de ingestão lê `reprocessar` dos parâmetros e grava no resultado: SHA, collection, chunks e ativos por classe e por tipo, segredos mascarados e HNSW | RNF02, RNF03 |
| `responder.py` e `prompt.py` | As fontes se deduplicam pelo link, para que dois chunks da mesma issue virem uma fonte; a origem do trecho no prompt usa o rótulo da fonte | RF12 |

### Adaptadores e composição

- `IndiceChroma`: o metadado `tipo_fonte` vem do chunk, não mais da classe.
- `composicao.py`: o `Rastreador` entra no `Ingerir`. A ingestão passa a exigir `GITHUB_TOKEN`, porque a GraphQL não aceita chamada anônima e, sem A3, a pergunta de "por quê" não tem resposta. Sem token, o job falha com mensagem clara.
- `cli/worker.py`: `rag-worker ingerir <owner/repo> [--reprocessar]` imprime as contagens por classe e por tipo e os segredos mascarados.

### Interface (`app/`)

- O chat mostra cada fonte pelo rótulo: `` `src/app.py` L1–L60 ``, "Issue #12", "PR #7" ou "Commit abc1234", com o link do tipo.

### SQLite e import-linter

- Sem migração: `jobs.resultado` é JSON, e `repositorios.chunks_por_classe` já guarda a contagem por classe, agora com a classe `raciocinio`.
- Os módulos novos cabem nos seis contratos. O `github.py` continua só com `urllib`, e `segredos.py` e `ativos.py` são do núcleo, sem SDK.

### Verificação de cada critério

| Critério | Como |
| --- | --- |
| Coleta e camada bruta | Teste do `ColetorGit` com um repositório local de dois ramos, um commit nos dois e um merge: cada commit aparece uma vez, sem o merge. Teste do `Rastreador` contra um servidor HTTP local: grava o JSON, e a segunda chamada com `atualizar=False` não faz nenhum pedido. Teste do `Ingerir` com fakes: `reprocessar=True` não chama a API |
| Classe de todo chunk | Teste: cada chunk tem a classe do `Enum` pela regra (A1, A2, A3 por tipo de fonte), e os metadados no Chroma trazem `classe` e `tipo_fonte` |
| Token plantado | Teste de ponta a ponta com Chroma e SQLite reais em `tmp_path` e fakes de coleta: o token plantado num arquivo, numa issue e num commit não aparece nos documentos e metadados do Chroma, nos bytes do arquivo SQLite nem no resultado do job, que conta 3 segredos mascarados. Testes de `mascarar` por padrão e contra falso positivo (`password = request.POST["password"]`) |
| Links de citação | Teste de `Fonte.permalink()` e `rotulo()` por tipo; teste do `responder` (dedup pelo link) e da página de chat com `AppTest` |
| Pergunta de "por quê" | Passo manual: escolher no inventário um repositório com PRs discutidos, rodar `uv run rag-worker ingerir <owner/repo>`, associá-lo a um projeto, perguntar no chat por que uma decisão foi tomada e conferir que uma fonte é issue ou PR e abre no GitHub. A pergunta, a resposta e as fontes vão para a Verificação |
| Contagens em `jobs` | Teste de `ExecutarProximoJob` com a fila SQLite: resultado com ativos e chunks por classe, segredos e HNSW; uma falha da coleta vira `erro` com mensagem |
| HNSW | Teste do `IndiceChroma`: a configuração da collection tem os valores de `HNSW`, e o resultado da ingestão os registra |
| Fronteiras e testes | `uv run lint-imports` e `uv run pytest` |

### Riscos

- **Classe A3 fraca:** o inventário achou poucas threads discutidas (pendência "Com o Fábio, classe A3 fraca"). A spec ingere todas as issues e PRs, não só as discutidas, e as mensagens de commit sustentam o A3 quando faltam threads. Se o repositório escolhido não tiver PR com porquê, o passo manual troca de repositório.
- **Ruído das mensagens de commit:** "fix" e "update" diluem a recuperação do A3. A spec não filtra por tamanho, para não decidir sem dado; a acurácia e o efeito ficam para a SPEC-012 e a avaliação.
- **Limites da GraphQL:** a consulta pede até 100 comentários por issue e 50 threads por PR. Acima disso o texto fica truncado, o que é raro na Fábrica; o adaptador registra a truncagem no resultado em vez de omitir.
- **Falso positivo e falso negativo do filtro:** regex não pega todo segredo e pode mascarar texto legítimo. Os padrões vêm de regras públicas consolidadas (as de credencial do gitleaks), e a contagem por repositório entra no diagnóstico do Cap. 5.
- **Custo de embeddings:** um repositório com centenas de commits em vários ramos gera centenas de chunks curtos a mais. Cabe na cota gratuita para os repositórios do golden; a SPEC-015 evita reembeddar o que não mudou.
- **Token obrigatório na ingestão:** muda o comportamento da SPEC-001, que ingeria repositório público sem token. O `.env.example` passa a dizer isso.

## Tarefas

Cada tarefa é um commit, com teste quando é código.

- [x] 1. Domínio: `TipoFonte`, `Discussao`, `Comentario`, `MensagemCommit`, `Ativo`, `ResultadoIngestao`; `tipo_fonte` em `Chunk` e `Fonte`, com `permalink()` e `rotulo()` por tipo
- [x] 2. Filtro de segredos (`aplicacao/segredos.py`), com testes por padrão e de falso positivo
- [x] 3. Classificação: regra de A2 por diretório em `selecao.py` e classe A3 por tipo de fonte
- [x] 4. `ColetorGit`: `capturar(atualizar=False)` sem `fetch` e `mensagens()` de todos os ramos, sem merges e sem repetir
- [x] 5. `Rastreador` no adaptador GitHub: GraphQL de issues e PRs com comentários de revisão, JSON bruto em disco e releitura sem API
- [x] 6. Ativos e chunking da prata (`ativos.py`, cabeçalho repetido) e `Ingerir` com reprocessar e `ResultadoIngestao`
- [x] 7. Chroma: `tipo_fonte` nos metadados e `configuracao()` na porta; teste de ponta a ponta do token plantado
- [x] 8. Citação: dedup pelo link no `responder`, rótulo no prompt e na página de chat
- [x] 9. Worker e composição: resultado do job com contagens, segredos e HNSW; `--reprocessar`; token exigido; `.env.example`
- [x] 10. Documentação: `visao-geral.md` (camada prata, porta `Rastreador`) e `aprendizados.md`, se houver armadilha
- [x] 11. Verificação de 2026-10-18: o `EmbedderGemini` respeita a cota por minuto, esperando o `retryDelay` do 429 (ou 60 s) em vez de 1, 2 e 4 s

## Verificação

**2026-10-18, commit `50823c0` (terceira rodada).** Resultado: **todos os critérios passaram**. As rodadas anteriores (`63704eb` e `b16d6bd`) falharam na ingestão real por causa da cota de embeddings, corrigida na tarefa 11.

| Critério | Como | Resultado |
| --- | --- | --- |
| Coleta, camada bruta e releitura sem API | `test_rastreador.py` e `test_git.py`. Real: o `rag-worker executar --uma-vez` consumiu os jobs 8 e 9 do `fabricaTransparencia`, com 8 issues, 26 PRs e 121 commits de todos os ramos, e gravou `fabricaTransparencia.discussoes.json`. O reprocessamento do disco sem token e sem rede foi conferido no `fabricaNews_backEnd` (primeira rodada) | Passou |
| Classe de todo chunk | `test_ingerir.py` e `test_selecao.py`. Real: 195 chunks, sendo 37 `codigo`, 3 `documentacao` e 155 `raciocinio` | Passou |
| Token plantado | `test_segredo_plantado.py` (Chroma e SQLite reais, inclusive o `-wal`), `test_segredos.py` e `test_ativos.py` | Passou |
| Links de citação | Testes de domínio, `responder`, prompt e chat. No app real, as fontes saem como "issue #1", "PR #8" e "commit 6c58189", com link | Passou |
| Pergunta de "por quê" (manual) | O humano perguntou no chat pelo histórico e pela trajetória do `fabricaTransparencia`. A resposta montou a linha do tempo de maio de 2024 a abril de 2025 e explicou a migração do front-end para Vue/Vuetify "devido a necessidades de responsividade e lógica de interface" (commit `1f17e8e`). Citou a issue #1 e os PRs #8, #10 e #15 | Passou |
| Contagens em `jobs` | `test_jobs.py`, `test_worker.py` e `test_composicao.py`. Real: o resultado do job 8 traz chunks e ativos por classe e por tipo, 0 segredos, 0 discussões truncadas e o HNSW | Passou |
| HNSW fixo e registrado | `test_chroma.py`. Real: `{"space": "cosine", "ef_construction": 100, "ef_search": 100, "max_neighbors": 16, ...}` no resultado do job | Passou |
| `uv run lint-imports` | 6 contratos mantidos | Passou |
| Testes | `uv run pytest` | Passou |

```text
================ 251 passed, 1 deselected, 3 warnings in 9.18s =================
Contracts: 6 kept, 0 broken.
job 8 (ingestao) concluido: {... 'chunks_por_classe': {'codigo': 37, 'documentacao': 3, 'raciocinio': 155},
  'ativos_por_tipo': {'codigo': 18, 'doc': 3, 'issue': 8, 'pr': 26, 'commit': 121}, 'segredos_mascarados': 0, ...}
(4 min 17 s para os jobs 8 e 9, com a espera da cota no 429)
```

Observações do humano, para o `/revisar`:

- **Autoria:** à pergunta "quem foram os principais atores?", o sistema respondeu que a autoria não está nos dados. O comportamento é o esperado, porque a autoria está fora do escopo (SPEC-008), e o modelo não inventou. O humano quer a ingestão dos autores de commits, PRs e revisões.
- **Perguntas de histórico:** as respostas acertam, mas cobrem só os oito trechos recuperados. O humano quer respostas de histórico mais concisas e completas.

## Revisão acadêmica

**2026-10-18, commit `6dd5ef6`** (o verificado `50823c0` mais commits só de documentação).

- **CBBs:** C1, com a identificação e a captura da classe A3, e C2, com a classificação de todo ativo pela regra e pelo `Enum` único.
- **Objetivo específico:** o 3 (ingestão, catálogo e classificação).
- **DSR:** etapas de projeto e desenvolvimento, e de demonstração: a pergunta de "por quê" respondida com citação de commit, issue e PR no `fabricaTransparencia`.
- **Sem ressalva:**
  - rastreio: todo o código serve aos RF12, RF15, RF18 e RNF02;
  - RAG, não agente: o `responder` continua com uma chamada ao LLM;
  - avaliação honesta: nenhum caminho paralelo de resposta;
  - a classe vai em cada chunk, e a ablação "RAG sem A3" continua sendo um filtro.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| A classe A3 real é dominada por commits (121 de 155 no `fabricaTransparencia`), o que mistura commits e discussões no resultado central | Levar ao orientador, com a sugestão de reportar a ablação também por tipo de fonte | `pendencias.md`, item "Com o Fábio, classe A3 fraca" |
| A data de coleta de issues e PRs não é registrada (RNF03, RF19) | Registrar como pendência, até a SPEC-010 | `pendencias.md`, "Data de coleta das discussões" |
| A cota diária de embeddings não foi medida, e a SPEC-024 multiplica os chunks | Registrar como pendência, antes da SPEC-024 | `pendencias.md`, "Cota diária de embeddings" |
| A skill põe a camada prata no SQLite; o repositório a mantém em memória | Registrar como lacuna de documentação | `pendencias.md`, "Lacunas de documentação" |
| O golden referencia o PR por número, e o chunk usa o caminho `pull/N` | Anotado: a SPEC-010 converte um no outro | Esta seção |
| As perguntas de histórico cobrem só o top-k | Já tratado como spec nova | SPEC-025 (roadmap de 2026-10-18) |

### Para o texto

- **Cap. 4 (artefato):**
  - as três camadas da ingestão: a bruta em disco (clone e JSON de issues e PRs, reprocessável sem API), a prata em memória (ativo classificado e mascarado) e o índice;
  - a regra de classificação por origem e caminho;
  - o filtro de segredos por padrões de credencial, nas regras do gitleaks, aplicado antes do embedding;
  - os commits de merge descartados, porque o porquê deles está no PR;
  - a citação por tipo de fonte (permalink no SHA, `/issues/N`, `/pull/N` e `/commit/<sha>`);
  - a espera da cota de embeddings no 429.
- **Cap. 5 (diagnóstico e C1):**
  - ativos por classe e por tipo nos repositórios ingeridos: o `fabricaTransparencia` tem 18 de código, 3 de documentação, 8 issues, 26 PRs e 121 commits, que viram 195 chunks; o `fabricaNews_backEnd`, 245 chunks;
  - segredos achados por repositório: 1 no `fabricaNews_backEnd`;
  - a proporção entre commits e discussões na classe A3.
- **Perguntas da banca que a entrega abre:**
  - Por que regex e não uma ferramenta de varredura? Resposta: sem dependência nova, com padrões consolidados e a contagem como achado; o limite é falso negativo.
  - O porquê está nos commits ou nas discussões? Resposta: a ablação por tipo de fonte, que está com o orientador.
  - Perguntas de resumo do histórico: são uma delimitação de um RAG sem agente, tratada em parte pela SPEC-025.

## Desvios e notas

- **Roadmap de 2026-10-18 (ADR-0017):** as mensagens de commit passam a vir de todos os ramos, como o inventário da SPEC-002 já faz; os arquivos de todos os ramos ficam na SPEC-024.
- **Roadmap de 2026-10-18:** passou a vir antes da SPEC-002 e a depender só da SPEC-001, para que a pergunta de "por quê" (classe A3) feche o marco Fatia vertical.

- **Plano de 2026-10-18, divergência com a skill:** a skill `tcc-rag-fabrica` põe a camada prata no catálogo SQLite; `visao-geral.md` a põe no processamento do worker. O plano segue `visao-geral.md`, o que também mantém o texto das fontes fora do SQLite (RF18). Uma tabela de ativos fica como sugestão para a SPEC-015, se a sincronização incremental precisar dos hashes.
- **Tarefa 3, regra de A2 por diretório:** o Plano dizia "qualquer arquivo em `docs/` ou num diretório de ADR é A2". O teste da SPEC-001 mantém `docs/conf.py` (Sphinx) como código, e com razão. Ficou: arquivos de marcação e dados (`.html`, `.yml`, `.yaml`, `.json`, `.toml`) em `docs/` ou num diretório de ADR são A2; código executável ali continua A1. As listas de diretórios saíram do `levantamento.py` para o `selecao.py`, para a regra ficar num lugar só.
- **Tarefa 6:** o `configuracao()` entrou na porta `IndiceVetorial` já aqui, e não na tarefa 7, porque o `ResultadoIngestao` precisa dele. O campo se chama `parametros_indice`, e não `hnsw`, para o domínio não nomear um detalhe do Chroma. A composição já liga o `Rastreador`; a exigência do token fica na tarefa 9.
- **Tarefa 9:** a falta do token é conferida no `RastreadorGitHub` quando ele vai à API, e não na composição. Assim, `--reprocessar` funciona sem token, porque só lê o disco. O `Ingerir` passou a coletar as discussões antes do clone, para que a falta do token apareça antes do trabalho longo. O `AGENTS.md` e o `README.md` ganharam o `--reprocessar` na seção de comandos.
- **Tarefa 10:** nenhuma armadilha nova para `aprendizados.md`, e o glossário já tinha "Ativo" e "Camada prata".
- **Tarefa 11 (da verificação de 2026-10-18):** a ingestão real falhou com `429`, porque a cota gratuita do embedding conta cada texto do lote (100 por minuto), e a SPEC-003 multiplicou os chunks. No 429, o `EmbedderGemini` agora espera o `retryDelay` da API mais 1 s, ou 60 s quando ela não informa. Acima de 120 s, a cota é a diária, e o erro sobe com a mensagem da API em vez de travar o worker. O 5xx segue com espera crescente. Um repositório de 245 chunks leva uns dois minutos a mais na cota gratuita.
- **Verificação de 2026-10-18, decisão do humano sobre autoria:** a autoria dos commits, PRs e revisões fica na SPEC-008, na posição atual do roadmap, pelo handle do GitHub (RF13), nunca pelo nome nem pelo e-mail.
- **Sugestão para o `/roadmap` (perguntas de histórico):** uma linha do tempo por repositório como ativo A3 derivado na ingestão, montada com regras e sem LLM: por mês, commits, PRs integrados e issues abertas e fechadas. Junto, datas nos metadados e no rótulo, trechos A3 em ordem cronológica no prompt e uma regra fixa de resumo cronológico. Como opção, agrupar os commits de um PR integrado no ativo do PR. É a ideia de resumos hierárquicos (RAPTOR) e cabe num RAG sem agente (regra 1 da skill).

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
