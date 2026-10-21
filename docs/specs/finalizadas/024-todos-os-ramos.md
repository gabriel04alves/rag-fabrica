# SPEC-024: Ingestão de todos os ramos: blobs deduplicados, ramo como metadado e SHA citável

- **Status:** Concluída (2026-10-18)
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

- [x] Um repositório de teste com código só em `dev` tem chunks da classe A1 no índice (teste). No passo manual descrito na Verificação, o `FabricaAD_backend` também tem.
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
- [x] 13. Revisão de 2026-10-18: o resultado do job e a saída do worker contam também os caminhos distintos por classe (arquivos), além das versões, para a métrica C1

## Verificação

**2026-10-18, terceira rodada, commit `ed18bb1`.** Os onze critérios passaram.

- **O que mudou desde a segunda rodada (`676960f`):** só a tarefa 13, da revisão acadêmica, que conta os caminhos distintos por classe, e documentos.
- **Por que não houve nova ingestão real:** a tarefa 13 não muda o que vai para o índice. O índice real verificado aqui é o que o commit `7cb87eb` gravou. Uma ingestão nova gastaria mais 472 textos da cota diária do `gemini-embedding-2`, da qual 789 já foram usados hoje.
- **Rodadas anteriores:** a primeira (`08f7317`) parou na cota diária do `gemini-embedding-001`, o que levou à troca de modelo (ADR-0020) e às tarefas 10 a 12. A segunda (`676960f`) passou em todos os critérios.

| Critério | Como | Resultado |
| --- | --- | --- |
| Código só em `dev` tem chunks A1 | Testes `test_captura_le_todos_os_ramos_sem_checkout`, `test_historico_le_todos_os_ramos` e `test_codigo_so_em_dev_entra_como_a1_com_os_ramos`. Índice real do `FabricaAD_backend`, gravado por `uv run rag-worker ingerir` no `7cb87eb` | Passou: 482 chunks, 281 da classe A1, nenhum no `main` (que só tem o README) |
| Blob igual em vários ramos vira um só conjunto de chunks, com os ramos nos metadados | `test_blob_igual_em_varios_ramos_vira_um_so_conjunto_de_chunks` e `test_ramos_blob_e_ramo_citado_vao_e_voltam_nos_metadados` (Chroma real). No índice real, os 281 chunks A1 têm `ramos`; são 251 versões em 56 ramos | Passou |
| Ramo sem blob novo não acrescenta texto ao embedding | `test_ramo_sem_blob_novo_nao_acrescenta_texto_ao_embedding` e `test_texto_repetido_em_caminhos_diferentes_e_embeddado_uma_vez`. No real: 482 chunks e 472 textos | Passou |
| SHA citável (RF12) | `tests/dominio/test_ramos.py` e `test_arquivo_de_varios_ramos_cita_o_padrao_ou_a_ponta_mais_recente`. No índice real, `git rev-parse <sha>:<caminho>` deu o `blob` do metadado em todos os chunks de arquivo do `FabricaAD_backend` e do `fabricaTransparencia`, com 0 divergências | Passou |
| Uma collection por repositório, ramo só como metadado | `test_codigo_so_em_dev_entra_como_a1_com_os_ramos`. No real, uma collection do `gemini-embedding-2` por repositório | Passou |
| Ramos e pontas no SQLite (RNF03) | `test_cada_ingestao_registra_os_ramos_e_as_pontas`. No `catalogo.db` real, `repositorios_ramos` tem 56 ramos no `FabricaAD_backend` e 8 no `fabricaTransparencia`, com um padrão cada | Passou |
| Segredo só em `dev` mascarado e classificado (RF18, RF15) | `test_token_plantado_nao_chega_ao_indice_nem_ao_sqlite` (Chroma e SQLite reais, 4 segredos, `src/deploy.py` do `dev` com classe `codigo`) | Passou |
| Contagens no job, sem falha silenciosa (RNF02) | `test_ingestao_registra_ramos_blobs_chunks_e_textos` (agora também com `arquivos_por_classe`), `test_conta_caminhos_distintos_por_classe_alem_das_versoes`, `test_ingerir_imprime_ramos_blobs_e_textos` e `test_falha_do_git_na_ingestao_vira_erro`. Na camada bruta real: 96 caminhos A1 e 1 A2 no `FabricaAD_backend`; 75 e 7 no `fabricaTransparencia` | Passou |
| Custo medido sem embedding | `uv run rag-worker ingerir <repo> --estimar --reprocessar` nos dois repositórios, mais `test_estimar_conta_sem_embedding_nem_indice` e `test_estimar_conta_sem_embeddar_nem_gravar` | Passou: 472 e 625 textos a embeddar |
| `uv run lint-imports` | Comando | Passou: 6 mantidos |
| Testes | `uv run pytest` | Passou: 274 |

```text
$ uv run pytest
================ 274 passed, 1 deselected, 3 warnings in 10.03s ================
$ uv run lint-imports
Contracts: 6 kept, 0 broken.
$ uv run rag-worker ingerir fabricadesoftware-ifc/FabricaAD_backend --estimar --reprocessar
ramos: 56, blobs distintos: 251
chunks: 482, textos a embeddar: 472
$ uv run rag-worker ingerir fabricadesoftware-ifc/fabricaHackathon_frontEnd --estimar --reprocessar
ramos: 18, blobs distintos: 225
chunks: 647, textos a embeddar: 625
índice real (somente leitura):
FabricaAD_backend: chunks 482, A1 281, SHA sem o blob 0, com ramos 281/281, caminhos por classe {'codigo': 96, 'documentacao': 1}
fabricaTransparencia: chunks 330, A1 166, SHA sem o blob 0, com ramos 166/166, caminhos por classe {'codigo': 75, 'documentacao': 7}
```

Observações da segunda rodada, já tratadas na revisão acadêmica: versões quase iguais no top-k e a classe A3 na frente na pergunta de "como" (pendências para a SPEC-007).

## Revisão acadêmica

**2026-10-18, segunda revisão, commit `c5a13fd`.** Foi feita com a skill `tcc-rag-fabrica`. A primeira revisão (`743ffab`) deixou a tarefa 13, que esta revisão confere; desde ela só entrou essa tarefa, além da documentação.

- **CBBs:** C1 (captura de todos os ramos, com a identificação de cada versão de arquivo) e C2 (a classificação e o mascaramento valem para todas as versões). A entrega também apoia o B2, porque a citação aponta para um SHA onde o arquivo existe (RF12).
- **Objetivos:** 3 (ingestão, catálogo e classificação) e 1 (o diagnóstico do levantamento ganha o dado de que o ramo padrão não representa o trabalho). Na DSR, a entrega fica nas etapas de projeto e demonstração.
- **Sem ressalva:** RAG, não agente (o `responder` não ganhou chamada ao LLM); taxonomia do `Enum` único e ablação "RAG sem A3" pelo metadado de classe; nenhum caminho paralelo de avaliação; segredos mascarados em todos os ramos.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| A métrica C1 conta versões de arquivo, não arquivos (248 versões A1 em 96 caminhos no `FabricaAD_backend`) | Ajustar nesta entrega: contar também os caminhos distintos por classe. O inventário continua no ramo padrão | Tarefa 13, concluída e verificada no `ed18bb1` |
| Segunda revisão: a contagem de arquivos por classe só fica gravada quando a ingestão passa pela fila (`jobs.resultado`); a ingestão direta pela CLI só imprime | Registrar na SPEC-012: ela recalcula as contagens a partir da camada bruta, sem embedding, e as grava com a rodada | Critério do C1 na SPEC-012 |
| Segunda revisão: a data de consolidação da skill não acompanhou as edições da primeira revisão | Atualizada para 18/10/2026, porque não é decisão | `SKILL.md` da skill |
| Versões quase iguais do mesmo caminho ocupam o top-k (4 de 5 na busca pelo model de usuário) | Registrar como pendência, para decidir na SPEC-007, antes do golden e da SPEC-010 | `pendencias.md`, "Versões quase iguais no top-k" |
| O rótulo da citação não mostra o ramo | Registrar como pendência, para decidir na SPEC-007 (RF12) | `pendencias.md`, "Ramo na citação" |
| Identidade do ativo de referência no golden | O caminho identifica o arquivo, e qualquer versão conta como acerto | Critério da SPEC-004 e pendência "Golden" |
| O log de consultas não tem o embedder, o ramo nem o blob | Registrar na SPEC-006, com a versão do perfil de indexação da SPEC-027 | Critério novo da SPEC-006 |
| Troca do embedder, que reabriu o ADR-0010 | Aceitar os ADRs 0020 e 0021 (decisão do humano); o ADR-0010 foi substituído e a skill alinhada. O embedder do índice avaliado é congelado antes da SPEC-010 | ADRs 0020 e 0021 Aceitos; `decisoes.md` e `arquitetura.md` da skill; pendência "Cota diária de embeddings" |
| A ordem de corte ainda cita reduzir a SPEC-024 | Tirar o passo no `/pr` | `pendencias.md`, "Skill, ordem de corte" |

### Para o texto

- **Cap. 5, diagnóstico (C1):** o ramo padrão não representa o trabalho dos bolsistas. Medido em 2026-10-18:

  | Repositório | Ramos | Caminhos no ramo padrão | Caminhos em todos os ramos (A1 / A2) | Versões de arquivo | Chunks de arquivo (todos os ramos / só o padrão) |
  | --- | --- | --- | --- | --- | --- |
  | `FabricaAD_backend` | 56 | 1 | 96 / 1 | 251 | 284 / 1 |
  | `fabricaHackathon_frontEnd` | 18 | 1 | 130 / 4 | 225 | 358 / 1 |
  | `fabricaTransparencia` | 8 | 21 | 75 / 7 | 99 | — |

  Sem a ingestão de todos os ramos, dois dos três repositórios entrariam no índice só com o README.
- **Cap. 4, decisões de projeto, com o motivo de cada uma:**
  - identidade da versão pelo par caminho e blob do git, com a lista de ramos como metadado: evita duplicar o que é igual entre ramos, sem uma collection por ramo (ADR-0003, ADR-0017);
  - SHA citável: o ramo padrão quando contém o arquivo; senão, a ponta mais recente, com empate pelo nome, para ser reproduzível (RF12);
  - pontas de cada ramo registradas por ingestão (RNF03);
  - embedding deduplicado pelo texto do chunk: 472 textos para 482 chunks no `FabricaAD_backend`.
- **Cap. 4, embedder:** o `gemini-embedding-2` a 768 dimensões, com a tarefa em prefixo no texto (ADR-0020). Ele substituiu o `gemini-embedding-001` quando a cota diária gratuita (1.000 textos por modelo) acabou. A troca aconteceu antes de qualquer avaliação; a regra de não acoplar a aplicação a modelo ou provedor (ADR-0021) é o que tornou a troca barata.
- **Delimitações:**
  - cada ingestão é completa e reembedda tudo (a sincronização incremental é da SPEC-015);
  - versões de ramos diferentes entram como ativos distintos;
  - a busca não filtra por ramo.
- **Perguntas da banca que a entrega abre:**
  - "Código de ramo abandonado não confunde a resposta?" A resposta está no SHA citado e no ramo nos metadados; a decisão sobre mostrá-lo está na pendência "Ramo na citação".
  - "Por que trocaram o embedder?" A resposta está no ADR-0020: a cota acabou, e a troca veio antes da avaliação.
  - "O top-k com várias versões não distorce o Recall@k?" A resposta está na decisão do golden pelo caminho e na pendência do top-k.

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
