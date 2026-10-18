# SPEC-003: Ingestão completa: issues, PRs e commits de todos os ramos, classificação e filtro de segredos

- **Status:** Em andamento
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
- [ ] Uma pergunta de "por quê" sobre o repositório ingerido é respondida citando ao menos uma issue ou PR (passo manual descrito na Verificação).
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

**2026-10-18, commit `b16d6bd` (segunda rodada).** Resultado: **falhou** um critério, o mesmo da primeira rodada (`63704eb`). Desde ela, só a documentação mudou.

| Critério | Como | Resultado |
| --- | --- | --- |
| Coleta, camada bruta e releitura sem API | `test_rastreador.py` e `test_git.py`. Real, na primeira rodada: `fabricaNews_backEnd.discussoes.json` gravado (38 issues, 40 PRs); o reprocessamento do disco, sem token e sem rede, montou 77 commits. Nesta rodada: a coleta do `fabricaTransparencia` trouxe 8 issues, 26 PRs e 121 commits | Passou |
| Classe de todo chunk | `test_ingerir.py` e `test_selecao.py`. Real, sem embeddar: `fabricaNews_backEnd` com 245 chunks (156 `raciocinio`), `fabricaTransparencia` com 195 (37 `codigo`, 3 `documentacao`, 155 `raciocinio`) | Passou |
| Token plantado | `test_segredo_plantado.py` (Chroma e SQLite reais, inclusive o `-wal`), `test_segredos.py` e `test_ativos.py` | Passou |
| Links de citação | `test_modelos.py`, `test_responder.py`, `test_prompt.py` e `test_chat.py`. No app real, o rótulo novo aparece (`home.py, L1–L60`) | Passou |
| Pergunta de "por quê" (manual) | O humano perguntou no chat sobre o histórico do `fabricaTransparencia`. O sistema respondeu que não tinha commits nos trechos e citou só código e README. O comportamento é esperado: o índice desse repositório é de antes da SPEC-003 (18:37, 37 `codigo` e 3 `documentacao`, nenhum `raciocinio`). Reingerir não fecha: 195 chunks passam da cota de 100 textos por minuto (`429` da primeira rodada), e o job 8 está pendente | **Falhou** |
| Contagens em `jobs` | `test_jobs.py`, `test_worker.py` e `test_composicao.py`. Falha real com mensagem e código 1 | Passou |
| HNSW fixo e registrado | `test_chroma.py` | Passou |
| `uv run lint-imports` | 6 contratos mantidos | Passou |
| Testes | `uv run pytest` | Passou |

```text
================ 248 passed, 1 deselected, 3 warnings in 10.19s ================
Contracts: 6 kept, 0 broken.

(1ª rodada) Falha ao ingerir fabricadesoftware-ifc/fabricaNews_backEnd: 429 RESOURCE_EXHAUSTED.
... embed_content_free_tier_requests, limit: 100 ... Please retry in 56.636230888s.
```

Correção para o `/implementar`, como tarefa nova: o `EmbedderGemini` passa a respeitar a cota por minuto. No 429, ele espera o `retryDelay` que a API devolve, ou cerca de 60 s, em vez de 1, 2 e 4 s. Um teste com 250 textos e um cliente falso que recusa acima de 100 por minuto cobre o caso.

Nota para o `/revisar`: as perguntas do humano ("como ocorreu o desenvolvimento?") são de resumo do histórico inteiro. Mesmo com os commits no índice, o top-k de 8 traz no máximo oito commits, e a resposta cobre só parte da história. A pergunta de "por quê" do critério deve ser pontual, como "por que o gráfico mensal virou barras?". Dar conta de perguntas de resumo é limitação de um RAG sem agente (regra 1 da skill), e cabe no texto como delimitação.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- **Roadmap de 2026-10-18 (ADR-0017):** as mensagens de commit passam a vir de todos os ramos, como o inventário da SPEC-002 já faz; os arquivos de todos os ramos ficam na SPEC-024.
- **Roadmap de 2026-10-18:** passou a vir antes da SPEC-002 e a depender só da SPEC-001, para que a pergunta de "por quê" (classe A3) feche o marco Fatia vertical.

- **Plano de 2026-10-18, divergência com a skill:** a skill `tcc-rag-fabrica` põe a camada prata no catálogo SQLite; `visao-geral.md` a põe no processamento do worker. O plano segue `visao-geral.md`, o que também mantém o texto das fontes fora do SQLite (RF18). Uma tabela de ativos fica como sugestão para a SPEC-015, se a sincronização incremental precisar dos hashes.
- **Tarefa 3, regra de A2 por diretório:** o Plano dizia "qualquer arquivo em `docs/` ou num diretório de ADR é A2". O teste da SPEC-001 mantém `docs/conf.py` (Sphinx) como código, e com razão. Ficou: arquivos de marcação e dados (`.html`, `.yml`, `.yaml`, `.json`, `.toml`) em `docs/` ou num diretório de ADR são A2; código executável ali continua A1. As listas de diretórios saíram do `levantamento.py` para o `selecao.py`, para a regra ficar num lugar só.
- **Tarefa 6:** o `configuracao()` entrou na porta `IndiceVetorial` já aqui, e não na tarefa 7, porque o `ResultadoIngestao` precisa dele. O campo se chama `parametros_indice`, e não `hnsw`, para o domínio não nomear um detalhe do Chroma. A composição já liga o `Rastreador`; a exigência do token fica na tarefa 9.
- **Tarefa 9:** a falta do token é conferida no `RastreadorGitHub` quando ele vai à API, e não na composição. Assim, `--reprocessar` funciona sem token, porque só lê o disco. O `Ingerir` passou a coletar as discussões antes do clone, para que a falta do token apareça antes do trabalho longo. O `AGENTS.md` e o `README.md` ganharam o `--reprocessar` na seção de comandos.
- **Tarefa 10:** nenhuma armadilha nova para `aprendizados.md`, e o glossário já tinha "Ativo" e "Camada prata".
- **Tarefa 11 (da verificação de 2026-10-18):** a ingestão real falhou com `429`, porque a cota gratuita do embedding conta cada texto do lote (100 por minuto), e a SPEC-003 multiplicou os chunks. No 429, o `EmbedderGemini` agora espera o `retryDelay` da API mais 1 s, ou 60 s quando ela não informa. Acima de 120 s, a cota é a diária, e o erro sobe com a mensagem da API em vez de travar o worker. O 5xx segue com espera crescente. Um repositório de 245 chunks leva uns dois minutos a mais na cota gratuita.

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
