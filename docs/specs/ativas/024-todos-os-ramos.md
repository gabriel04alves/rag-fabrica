# SPEC-024: Ingestão de todos os ramos: blobs deduplicados, ramo como metadado e SHA citável

- **Status:** Em andamento
- **Tipo:** feat
- **Requisitos:** RF12, RF15, RNF03, RF02 (parcial), RNF02
- **CBBs:** C1, C2
- **ADRs relacionados:** ADR-0017, ADR-0003, ADR-0009, ADR-0010, ADR-0011
- **Depende de:** SPEC-003, SPEC-002
- **Marco:** Núcleo (2026-10-25)
- **Branch:** `feat/024-todos-os-ramos`
- **PR:** [#10](https://github.com/gabriel04alves/rag-fabrica/pull/10)

## Objetivo

A ingestão passa a cobrir os arquivos de todos os ramos de cada repositório, e não só os do ramo padrão (ADR-0017). Assim, os projetos que trabalham em `dev` ou em branches de feature entram de fato no índice. Cada versão de arquivo (o par caminho e blob do git) é indexada uma vez, com a lista de ramos em que aparece, e toda citação aponta para um SHA onde o arquivo existe.

## Fora do escopo

- Sincronizar ramo novo ou apagado (SPEC-015); aqui cada ingestão é completa e reembedda tudo o que entra.
- Reaproveitar, entre ingestões, os vetores já gravados no Chroma (SPEC-015).
- Mensagens de commit de todos os ramos, que ficam na SPEC-003.
- Filtrar ou escolher o ramo no chat ou no seletor de escopo.
- Tags, `refs/pull/*` e forks.
- Uma collection por ramo: o ADR-0017 descarta essa opção por causa da RAM.
- Medir arquivos e linhas do inventário (SPEC-002) em todos os ramos: o inventário continua no ramo padrão.
- Ingerir os 46 repositórios: a decisão depende da pendência "Cota diária de embeddings".

## Pronto quando

- [ ] Um repositório de teste com código só em `dev` tem chunks da classe A1 no índice (teste). No passo manual descrito na Verificação, o `FabricaAD_backend` também tem.
- [x] Um blob igual, no mesmo caminho, em vários ramos vira um só conjunto de chunks, e os metadados do chunk listam os ramos em que ele aparece (teste).
- [x] Um ramo sem blob novo não acrescenta nenhum texto às chamadas de embedding da ingestão (teste com um dublê que conta os textos).
- [x] A citação aponta para um SHA onde o arquivo existe: o do ramo padrão quando o blob está nele e, senão, o da ponta mais recente entre os ramos que o contêm (RF12, teste).
- [x] Continua uma collection por repositório (ADR-0003), com o ramo só como metadado (teste).
- [x] Cada ingestão registra no SQLite os ramos e o SHA da ponta de cada um (RNF03, teste).
- [x] O mascaramento de segredos e a classificação valem para os blobs de todos os ramos (RF18, RF15; teste com um segredo plantado só em `dev`).
- [x] O job registra a quantidade de ramos, de blobs distintos, de chunks e de textos embeddados, sem falha silenciosa (RNF02, teste).
- [x] O custo (blobs distintos, chunks e textos a embeddar) do `FabricaAD_backend` e do `fabricaHackathon_frontEnd` está medido e registrado na Verificação, sem chamar o embedding.
- [x] `uv run lint-imports` passa (RNF01).
- [x] Testes passam.

Mudanças em relação ao Rascunho:

- **Identidade pelo par caminho e blob, não só pelo blob.** O mesmo conteúdo em dois caminhos (dois `__init__.py` iguais, um arquivo copiado) continua com dois conjuntos de chunks, porque a classe e o link dependem do caminho. O embedding, porém, se deduplica pelo texto do chunk, e um conteúdo repetido não é embeddado duas vezes.
- **"Não chama o embedding" virou "não acrescenta texto".** Como cada ingestão é completa, o embedding sempre é chamado; o critério mede que um ramo sem blob novo não aumenta o número de textos enviados.
- **Critério novo de custo**, que era só tarefa, porque a pendência "Cota diária de embeddings" pede a medida antes de ingerir em escala.
- **Inventário fora do escopo**, para não mudar os números da SPEC-002 sem decisão.

## Plano

### Visão

Hoje o `ColetorGit` faz `reset --hard origin/HEAD` e lê os arquivos com `ls-files`: só o ramo padrão entra. Esta spec troca a leitura pela árvore de cada ramo do remoto, sem checkout:

1. `for-each-ref refs/remotes/origin` dá os ramos, a ponta e a data de cada um (já existe em `ramos()`).
2. `ls-tree -r -z <ref>` de cada ramo dá os pares (caminho, blob). Links simbólicos (modo `120000`) e submódulos (`160000`) saem, como hoje.
3. Os pares distintos são lidos de uma vez por `git cat-file --batch`, num só processo. Blob binário (UTF-8 inválido) sai, como hoje.
4. Cada par vira um `Arquivo` com o blob e os nomes dos ramos que o contêm.

O resto da ingestão (prata, segredos, classificação, chunking, índice) não muda de forma: só recebe mais arquivos e passa adiante os ramos e o SHA escolhido.

Medida preliminar no clone local, antes do filtro de seleção: 776 pares distintos em 56 ramos no `FabricaAD_backend` e 252 em 18 ramos no `fabricaHackathon_frontEnd`. A deduplicação faz o custo crescer com as versões distintas, não com o número de ramos.

Nenhuma dependência nova. O Chroma 1.5.9 aceita lista de strings nos metadados e filtro `$contains` (conferido nesta sessão), então `ramos` vai como lista.

### Domínio (`dominio/`)

| Entidade | Mudança | Serve |
| --- | --- | --- |
| `Arquivo` | Ganha `blob` (SHA do blob) e `ramos` (tupla de nomes) | ADR-0017, C1 |
| `Captura` | Ganha `ramos: list[Ramo]` (o `Ramo` do inventário, com nome, data, padrão e ponta). `sha` continua a ponta do ramo padrão, usada por issues e PRs | RNF03 |
| `sha_citavel(ramos_do_blob, ramos) -> Ramo` (nova, em `dominio/`) | O ramo padrão, se contém o blob; senão, o de ponta mais recente; empate pelo nome | RF12 |
| `Ativo` e `Chunk` | Ganham `ramos` (tupla, vazia para issue, PR e commit) e `blob` (vazio fora de arquivo). O `sha` do ativo de arquivo passa a ser a ponta do ramo citável | RF12 |
| `Chunk.id` | Passa a incluir o blob curto (`caminho@blob12:1-60`), porque o mesmo caminho pode ter versões diferentes em ramos diferentes | ADR-0003 |
| `RepositorioIndexado` | Ganha `ramos: list[Ramo]` | RNF03 |
| `ResultadoIngestao` | Ganha `blobs_distintos` e `textos_embeddados` | RNF02 |

### Portas (`portas/`)

- `Coletor.capturar` mantém a assinatura; o contrato muda: devolve os arquivos de todos os ramos, deduplicados por caminho e blob, e os ramos com as pontas.
- `Historico.ramos` continua para o inventário; o `ColetorGit` reaproveita a mesma leitura dos refs.

### Casos de uso e regras (`aplicacao/`)

| Módulo | Mudança | Serve |
| --- | --- | --- |
| `ativos.py` | O ativo de arquivo recebe `ramos`, `blob` e o SHA de `sha_citavel`. Classificação e máscara continuam por arquivo, agora para cada versão | RF12, RF15, RF18 |
| `ingerir.py` | Embedda só os textos distintos e remonta os vetores na ordem dos chunks; conta blobs distintos e textos embeddados; o `RepositorioIndexado` leva os ramos. Ganha `estimar(repositorio)`: coleta da camada bruta, ativos e chunks, sem embedding nem índice, e devolve as contagens | C1, RNF02 |
| `execucao.py` | `resultado_da_ingestao` grava `ramos` (`{nome: sha}`), `ramo_padrao`, `blobs_distintos`, `chunks` e `textos_embeddados` | RNF02, RNF03 |
| `levantamento.py` | Conta arquivos e linhas só nos arquivos cujo `ramos` inclui o padrão, para manter os números da SPEC-002 | C1 |

### Adaptadores e composição

- `adaptadores/git.py`: `capturar` passa a usar `ls-tree` por ramo e `cat-file --batch`; o `fetch --prune` continua, e o `reset --hard` sai, porque a leitura não depende mais da árvore de trabalho. O reprocessar lê os mesmos refs do clone, sem rede.
- `adaptadores/chroma.py`: metadados `ramos` (lista), `blob` e `ramo_citado`; o `_chunk` os relê.
- `cli/worker.py`: `rag-worker ingerir` imprime ramos, blobs distintos, chunks e textos embeddados; `rag-worker ingerir <owner/repo> --estimar` imprime as mesmas contagens sem embedding e sem escrever no índice. O `--estimar` serve a tarefa de medir o custo e a pendência da cota diária.

### SQLite e import-linter

- Migração `006_repositorios_ramos.sql`: tabela `repositorios_ramos (repositorio_id, nome, sha, ultimo_commit, padrao)`, substituída a cada ingestão no `registrar_repositorio`, como a `inventario_ramos` da SPEC-002. O histórico por ingestão fica no `jobs.resultado`, que guarda `{nome: sha}`.
- Nenhum módulo novo fora do núcleo; os seis contratos continuam valendo. `sha_citavel` fica no domínio, sem import externo.

### Verificação de cada critério

| Critério | Como |
| --- | --- |
| Código só em `dev` | Teste do `ColetorGit` com um repositório local: `main` só com o README, `dev` com `src/app.py`. A captura traz `src/app.py` com `ramos == ("dev",)`. Teste do `Ingerir` com fakes: há chunk A1. Passo manual: `uv run rag-worker ingerir fabricadesoftware-ifc/FabricaAD_backend` e contagem de chunks A1 no resultado |
| Blob em vários ramos | Teste do `ColetorGit`: o README igual em `main` e `dev` aparece uma vez, com os dois ramos; um arquivo alterado em `dev` aparece duas vezes, com blobs diferentes. Teste do `IndiceChroma`: os metadados trazem a lista `ramos` |
| Ramo sem blob novo | Teste do `Ingerir` com o `EmbedderFalso`, que conta os textos: a ingestão com `main` e a com `main` e uma cópia `feat` somam o mesmo número de textos |
| SHA citável | Testes de `sha_citavel` (padrão contém; padrão não contém e dois ramos com datas diferentes; empate). Teste do `ColetorGit` mais `Fonte.permalink()`: o arquivo só em `dev` cita a ponta de `dev`, e `git cat-file -e <sha>:<caminho>` confirma que existe |
| Uma collection | Teste do `Ingerir`: um só nome de collection por repositório, seja qual for o número de ramos |
| Ramos no SQLite | Teste do `CatalogoSqlite`: `repositorios_ramos` tem os ramos e as pontas, e uma segunda ingestão substitui a lista |
| Segredo só em `dev` | Extensão do teste de ponta a ponta do token plantado: um token num arquivo que só existe em `dev` não aparece no Chroma, no SQLite nem no job, e a classe do arquivo é a da regra |
| Contagens no job | Teste de `ExecutarProximoJob`: o resultado tem ramos, blobs distintos, chunks e textos embeddados; uma falha do `git` vira `erro` com mensagem |
| Custo medido | Passo manual: `uv run rag-worker ingerir <repo> --estimar` nos dois repositórios, com a saída copiada para a Verificação |
| Fronteiras e testes | `uv run lint-imports` e `uv run pytest` |

### Riscos

- **Cota de embeddings:** a pendência "Cota diária de embeddings" segue aberta. O `--estimar` mede o custo antes de gastar; o passo manual ingere só o `FabricaAD_backend`. Se ele passar da cota diária, a verificação para e o humano decide (plano pago ou corte para a alternativa 2 do ADR-0017).
- **Versões quase iguais:** um arquivo com uma linha diferente em dez ramos gera dez conjuntos de chunks parecidos, que podem ocupar o top-k com a mesma informação. A spec não deduplica por similaridade; o efeito aparece na avaliação, e o limite por repositório da SPEC-007 o atenua. Fica anotado para a SPEC-012.
- **Ramos abandonados:** ramos antigos trazem código superado, que pode ser citado como se fosse atual. O metadado `ramos` e o SHA citado permitem dizer de onde veio; filtrar por ramo está fora do escopo.
- **Memória do worker:** todos os blobs de todos os ramos ficam em memória. Com o teto de 200 KB por arquivo e as contagens acima, cabe; o `--estimar` mostra o tamanho antes.
- **Mudança de `Chunk.id`:** as collections já gravadas usam o id antigo. Como cada ingestão recria a collection, basta reingerir.

## Tarefas

Cada tarefa é um commit, com teste quando é código.

- [x] 1. Domínio: `blob` e `ramos` em `Arquivo`, `Ativo` e `Chunk`; `ramos` em `Captura` e `RepositorioIndexado`; `Chunk.id` com o blob; `sha_citavel` com testes
- [x] 2. `ColetorGit.capturar`: ramos do remoto, `ls-tree` por ramo e `cat-file --batch`, sem checkout; testes com repositório local de dois ramos
- [x] 3. Prata: ativo de arquivo com ramos, blob e SHA citável; levantamento só no ramo padrão; teste do segredo plantado só em `dev`
- [x] 4. `Ingerir`: embedding dos textos distintos, contagens e `estimar`; testes com o embedder que conta
- [x] 5. Chroma: metadados `ramos`, `blob` e `ramo_citado`, ida e volta
- [x] 6. SQLite: migração `006` e `repositorios_ramos` no `registrar_repositorio`
- [x] 7. Worker: contagens no resultado do job e na saída de `ingerir`; flag `--estimar`
- [x] 8. Documentação: `visao-geral.md` (leitura por ramo, metadados), `AGENTS.md` (comando `--estimar`) e `aprendizados.md` (lista nos metadados do Chroma)
- [x] 9. Medir o custo no `FabricaAD_backend` e no `fabricaHackathon_frontEnd` com `--estimar`, antes de qualquer ingestão em escala
- [x] 10. Verificação de 2026-10-18: embeddings com o `gemini-embedding-2`, com a tarefa em prefixo no texto (ADR-0020, Proposto)
- [x] 11. `responder` recusa collection gerada por outro embedder, com mensagem que pede a reingestão
- [x] 12. Verificação de 2026-10-18: o `EmbedderGemini` manda um `Content` por texto e falha se a API devolver menos vetores do que textos

## Verificação

**2026-10-18, commit `08f7317`.** Dez dos onze critérios passaram. O primeiro falhou só no passo manual, porque a cota diária gratuita de embeddings acabou durante a ingestão real.

| Critério | Como | Resultado |
| --- | --- | --- |
| Código só em `dev` tem chunks A1 | Testes `test_captura_le_todos_os_ramos_sem_checkout`, `test_historico_le_todos_os_ramos` e `test_codigo_so_em_dev_entra_como_a1_com_os_ramos`. Passo manual: `uv run rag-worker ingerir fabricadesoftware-ifc/FabricaAD_backend` | **Falhou.** Os testes passaram, mas o passo manual parou num `429 RESOURCE_EXHAUSTED` da cota diária (`EmbedContentRequestsPerDayPerUserPerProjectPerModel-FreeTier`, limite de 1.000), com nova tentativa em 3h36 (`retryDelay` de 12.958 s), depois de 333 s. Nada foi gravado, porque o índice só é substituído depois de todos os embeddings. Sem embedding, a prata do `FabricaAD_backend` tem 281 chunks A1 numa só collection |
| Blob igual em vários ramos vira um só conjunto de chunks, com os ramos nos metadados | `test_blob_igual_em_varios_ramos_vira_um_so_conjunto_de_chunks` e `test_ramos_blob_e_ramo_citado_vao_e_voltam_nos_metadados` (Chroma real, filtro `$contains`) | Passou |
| Ramo sem blob novo não acrescenta texto ao embedding | `test_ramo_sem_blob_novo_nao_acrescenta_texto_ao_embedding` e `test_texto_repetido_em_caminhos_diferentes_e_embeddado_uma_vez` | Passou |
| SHA citável (RF12) | `tests/dominio/test_ramos.py` (5 testes) e `test_arquivo_de_varios_ramos_cita_o_padrao_ou_a_ponta_mais_recente`. No clone real do `FabricaAD_backend`, `git rev-parse <sha>:<caminho>` deu o blob do ativo nos 251 ativos de arquivo, com 0 divergências. Ramos mais citados: `dev` (81), `feat-35` (17) e `feat-81` (15) | Passou |
| Uma collection por repositório, ramo só como metadado | `test_codigo_so_em_dev_entra_como_a1_com_os_ramos` (um só nome de collection) | Passou |
| Ramos e pontas no SQLite (RNF03) | `test_cada_ingestao_registra_os_ramos_e_as_pontas` (migração 006, substituição a cada ingestão) | Passou |
| Segredo só em `dev` mascarado e classificado (RF18, RF15) | `test_token_plantado_nao_chega_ao_indice_nem_ao_sqlite`, com Chroma e SQLite reais: 4 segredos, o `src/deploy.py` do `dev` com classe `codigo` e SHA `ponta-dev` | Passou |
| Contagens no job, sem falha silenciosa (RNF02) | `test_ingestao_registra_ramos_blobs_chunks_e_textos` e `test_falha_do_git_na_ingestao_vira_erro`. Na ingestão real, o 429 saiu com código 1 e a mensagem completa | Passou |
| Custo medido sem embedding | `uv run rag-worker ingerir <repo> --estimar --reprocessar` nos dois repositórios, mais `test_estimar_conta_sem_embedding_nem_indice` e `test_estimar_conta_sem_embeddar_nem_gravar` | Passou |
| `uv run lint-imports` | Comando | Passou: 6 mantidos |
| Testes | `uv run pytest` | Passou: 271 |

```text
$ uv run pytest
================ 271 passed, 1 deselected, 3 warnings in 10.58s ================
$ uv run lint-imports
Contracts: 6 kept, 0 broken.
$ uv run rag-worker ingerir fabricadesoftware-ifc/FabricaAD_backend --estimar --reprocessar
ramos: 56, blobs distintos: 251
chunks: 482, textos a embeddar: 472
caracteres a embeddar: 233328
$ uv run rag-worker ingerir fabricadesoftware-ifc/fabricaHackathon_frontEnd --estimar --reprocessar
ramos: 18, blobs distintos: 225
chunks: 647, textos a embeddar: 625
caracteres a embeddar: 546699
$ uv run rag-worker ingerir fabricadesoftware-ifc/FabricaAD_backend
Falha ao ingerir fabricadesoftware-ifc/FabricaAD_backend: 429 RESOURCE_EXHAUSTED. ...
Quota exceeded for metric: generativelanguage.googleapis.com/embed_content_free_tier_requests, limit: 1000 ...
Please retry in 3h35m58s.
```

Achado para a pendência "Cota diária de embeddings": a cota diária gratuita é de **1.000 textos por dia**, por projeto e modelo. Os 472 textos do `FabricaAD_backend` cabem nela, mas outras chamadas do mesmo dia já tinham consumido parte. O nome da métrica traz `gemini-embedding-1.0`, o mesmo modelo que o `gemini-embedding-001` do ADR-0010.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- **Roadmap de 2026-10-18 (ADR-0017):** se o prazo do Núcleo apertar, esta spec se reduz a "ramo padrão mais o ramo mais recente" (alternativa 2 do ADR-0017). Esse é o primeiro corte do Núcleo, antes da autoria (SPEC-008). Decidido pelo humano.
- **Tarefa 1:** a regra do SHA citável virou `ramo_citavel(nomes, ramos) -> Ramo`, em `dominio/inventario.py`, ao lado do `Ramo`. O nome diz o que ela devolve (o ramo, com a ponta), e o `Ativo` e o `Chunk` ganharam também `ramo`, o nome do ramo citado, que vai para o metadado `ramo_citado`. Os campos novos têm padrão vazio, e issue, PR e commit não mudam.
- **Tarefa 9, custo medido em 2026-10-18** (`rag-worker ingerir <repo> --estimar`, com a coleta do GitHub e sem embedding):

  | Repositório | Ramos | Blobs distintos | Chunks | Textos a embeddar | Caracteres | Chunks de arquivo / só no padrão |
  | --- | --- | --- | --- | --- | --- | --- |
  | `FabricaAD_backend` | 56 | 251 | 482 | 472 | 233.328 | 284 / 1 |
  | `fabricaHackathon_frontEnd` | 18 | 225 | 647 | 625 | 546.699 | 358 / 1 |

  Nos dois, o ramo padrão tem um só chunk de arquivo (o README); sem a SPEC-024, o código não entraria no índice. Na cota de 100 textos por minuto, cada ingestão leva de 5 a 7 minutos. A deduplicação pelo texto poupa 10 e 22 chamadas. A estimativa levou de 6 a 7 s e usou cerca de 135 MB de memória.
- **Verificação de 2026-10-18, troca do modelo de embedding:** a cota diária do `gemini-embedding-001` (1.000 textos) acabou na ingestão real, e o humano pediu para trocar para o outro modelo de embedding da Gemini. A API já tem o `gemini-embedding-2` estável, com cota própria por modelo; ele foi preferido ao `-preview`. Ele ignora o `task_type` em silêncio, então a tarefa vai em prefixo no texto. A decisão está no ADR-0020 (Proposto, substitui o 0010 ao ser aceito); as tarefas 10 e 11 entram por causa dela. O `fabricaTransparencia`, indexado com o modelo antigo, precisa de `--reprocessar`. Na primeira ingestão real com o modelo novo, a API devolveu um vetor só para um lote inteiro, porque junta uma lista de strings num só conteúdo; a ingestão falhou com erro (`zip() argument 2 is shorter`), sem gravar nada, e a tarefa 12 corrigiu.
- **Sugestão (SPEC-015):** reaproveitar os vetores da collection anterior pelo hash do chunk evitaria reembeddar o que não mudou entre ingestões, que é o maior custo com todos os ramos.
- **Sugestão (SPEC-012):** medir quantas versões distintas de um mesmo caminho entram no índice e quanto elas ocupam do top-k.

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
