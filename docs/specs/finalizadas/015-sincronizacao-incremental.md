# SPEC-015: Sincronização incremental e agendada

- **Status:** Concluída (2026-10-30)
- **Tipo:** feat
- **Requisitos:** RF03; toca RF02, RF11, RNF02
- **CBBs:** C1
- **ADRs relacionados:** ADR-0009, ADR-0011, ADR-0017, ADR-0027
- **Depende de:** SPEC-005, SPEC-024, SPEC-043
- **Marco:** Complementos
- **Branch:** `feat/015-sincronizacao-incremental`
- **PR:** [#47](https://github.com/gabriel04alves/rag-fabrica/pull/47)

## Objetivo

O worker sincroniza os repositórios por agenda e sob demanda, reprocessando só o que mudou desde o último SHA ingerido e as issues e PRs atualizados. O admin configura a agenda numa página própria, Admin › Sincronização, e pode disparar uma sincronização de todos os repositórios na hora.

## Fora do escopo

- Ingestão por webhook a cada commit (fora do escopo dos requisitos).
- Sincronizar durante uma rodada de avaliação: a rodada ainda não existe no código, e a SPEC-010 a cria e bloqueia a agenda (ver Desvios).
- Agenda por repositório: a agenda é uma só, para todos os repositórios indexados e não pausados.
- Apagar do índice a issue ou o PR apagado no GitHub: a coleta por `updated_at` não vê a remoção; a reindexação não resolve, porque lê o mesmo bruto (limitação registrada).
- Reindexar sem rede de forma incremental: "Reindexar" segue refazendo a collection do zero a partir do disco, como saída para um índice suspeito.

## Pronto quando

- [x] Um commit que altera um arquivo reindexa só os chunks desse arquivo: só os textos novos vão ao embedding (RF03, teste).
- [x] Arquivo removido ou renomeado tem seus chunks apagados (teste).
- [x] A sincronização aplica a regra de ramos da SPEC-043 (ADR-0027): um ramo novo entra se couber entre os ramos indexados, e um ramo apagado ou que saiu do conjunto passa pelo expurgo (teste).
- [x] Sem mudança no remoto, a sincronização não chama o embedding nem escreve no índice, e o job registra "sem mudanças" (teste).
- [x] Issues e PRs são buscados por `updated_at` desde a última coleta e mesclados na camada bruta pelo número (teste).
- [x] Admin › Sincronização liga e desliga a agenda e escolhe a frequência; a página mostra a última e a próxima execução. Só o admin altera, conferido no núcleo (RF11, teste).
- [x] O worker grava um job de sincronização por repositório quando a agenda vence, com `solicitado_por` igual a `agenda`, e cada execução fica registrada em `jobs` (RNF02, teste).
- [x] O botão "Sincronizar agora" enfileira na hora um job por repositório indexado, e o "Reingerir" de um repositório passa a ser incremental (teste).
- [x] Repositório pausado ou com job ativo não é sincronizado, nem pela agenda nem pelo botão (teste).
- [x] `uv run lint-imports` passa (RNF01).
- [x] Testes passam.
- [ ] Passo manual: com o worker rodando, um commit novo num repositório pequeno aparece no índice depois do "Sincronizar agora", e o job mostra só os chunks novos.

## Plano

### Ideia central

A ingestão já monta a prata e os chunks inteiros a partir do clone e das discussões, e isso é barato: CPU e disco, sem rede além do `git fetch`. O caro é o embedding. A sincronização incremental continua montando os chunks inteiros, mas compara o resultado com o que está na collection e só embedda o que mudou. A comparação é pela identidade do chunk (`Chunk.id`: caminho, blob e linhas) e pelo conteúdo:

| Situação | Ação no índice | Embedding |
| --- | --- | --- |
| Id novo | acrescenta | sim |
| Id igual, texto diferente (issue editada, linha do tempo do mês) | substitui | sim |
| Id igual, só metadado diferente (`ramos`, `ramo_citado`, `em_andamento`) | atualiza o metadado | não |
| Id que sumiu (arquivo removido, renomeado, ramo que saiu, blob antigo) | apaga | não |

Assim o critério do arquivo alterado sai do próprio blob: o arquivo alterado tem blob novo, e só os chunks dele mudam de id. O expurgo de ramos (ADR-0027) também sai da diferença, sem lógica nova: a seleção de ramos já tira da prata o que só estava nos ramos que saíram. Comparar SHA por arquivo com `git diff` seria mais rápido no disco, mas teria de repetir a regra de ramos, o mapa, a linha do tempo e a autoria, que dependem do repositório inteiro. A diferença por chunk se corrige sozinha se uma execução anterior parou no meio.

O SHA anterior e o atual vão para o resultado do job, junto com as contagens (novos, atualizados, removidos, inalterados), para que o admin veja o que a sincronização fez (RF03, RNF02).

### Núcleo

- `dominio`: `DiferencaIndice` e `diferenca_do_indice(antigos, novos)`, função pura que devolve o que acrescentar, substituir, atualizar e apagar. `AgendaSincronizacao` (ativa, intervalo, última execução, quem alterou) com `proxima_em` e `vencida(agora)`. `ResultadoIngestao` ganha `incremental`, `sha_anterior`, `chunks_novos`, `chunks_atualizados`, `chunks_removidos`.
- `portas.IndiceVetorial` ganha `chunks(colecao)` (o que a collection guarda; `LookupError` se não existe) e `aplicar(colecao, diferenca, vetores)`. Porta nova `Agenda` (`obter`, `salvar`, `registrar_execucao`).
- `aplicacao/ingerir.py`: sem `reprocessar` e com a collection existente, `Ingerir` usa a diferença; na primeira ingestão, com outra collection (embedder ou chunking trocado) e no `reprocessar`, segue o `substituir`. O progresso de embedding conta só os textos novos.
- `aplicacao/sincronizacao.py`, novo: `VerAgenda` e `ConfigurarAgenda` (admin), `SincronizarAgora` (admin; um job por repositório indexado, pulando o pausado e o ocupado, reaproveitando `conferir_livre`) e `AgendarSincronizacao`, que o worker chama a cada volta do laço: se a agenda venceu, enfileira os mesmos jobs com `solicitado_por = "agenda"` e registra a execução. O job é o `ingestao` de hoje, com `reprocessar` falso; a única diferença está no `Ingerir`.
- `aplicacao/execucao.py`: o resultado do job ganha as contagens da diferença.

### Adaptadores

- `IndiceChroma.chunks` lê a collection com `get` (documentos e metadados) e reaproveita `_chunk`; `aplicar` usa `delete`, `upsert` com os vetores e `update` só com os metadados, em lotes de `get_max_batch_size`.
- `RastreadorGitHub.discussoes`: as consultas pedem `updatedAt`. Com o bruto já em disco e com `updatedAt`, a coleta pede as issues com `filterBy: {since}` e os PRs por `UPDATED_AT` decrescente, parando na página mais antiga que a marca; a marca é o maior `updatedAt` do bruto (o relógio do GitHub, sem depender do relógio do worker). O que voltou substitui no bruto pelo número. Bruto anterior, sem `updatedAt`, faz a coleta completa uma vez. A porta não muda.
- SQLite: migração 023 `agenda_sincronizacao`, uma linha só (`CHECK (id = 1)`): `ativa`, `intervalo_horas`, `ultima_em`, `alterada_por`, `alterada_em`. Começa desligada, com 24 h. O app grava a configuração (SQLite, não Chroma; a regra de só o worker escrever no índice continua).

### Worker e interface

- `composicao.montar_worker` monta `AgendarSincronizacao`; `rag-worker executar` a chama antes de cada `executar()`. Uma leitura no SQLite por volta, no intervalo de 5 s que já existe. Só há um worker, então não há corrida ao enfileirar.
- Página nova Admin › Sincronização (`app_pages/sincronizacao.py`, em `PAGINAS_ADMIN` depois de Repositórios): interruptor da agenda, frequência (a cada 1, 6 ou 12 horas, diária ou semanal), última e próxima execução, botão "Sincronizar agora" com o aviso de quantos entraram e quantos foram pulados, e a tabela das últimas sincronizações (data, repositório, quem pediu, novos, atualizados, removidos, status), atualizada a cada 5 s como em Repositórios. A gravação roda em callback, como nas outras páginas.
- Admin › Repositórios: o "Reingerir" vira "Sincronizar", com a ajuda dizendo que só o que mudou vai ao embedding; a legenda da página aponta para Admin › Sincronização.

### Requisitos, CBB e métrica

| Parte | Serve a |
| --- | --- |
| Diferença no índice | RF03 (aceite: o commit que altera um arquivo reindexa só os chunks dele); C1, porque o acervo fica atual sem refazer o embedding |
| Coleta por `updated_at` | RF03; C1 (A3 atual) e menos chamadas à GraphQL |
| Agenda e "Sincronizar agora" | RF03 (por agenda e sob demanda), RF02 (a interface só enfileira), RF11, RNF02 (cada execução em `jobs`) |
| Contagens no job | RNF02; dado para o texto: textos embeddados numa sincronização contra a ingestão completa |

Nenhuma métrica da avaliação muda: a rodada congela o índice, e a SPEC-010 impede a sincronização durante ela.

### Contratos do import-linter

Nenhum contrato novo. A página só importa casos de uso; `sincronizacao.py` fica na aplicação e só usa portas.

### Como cada critério será verificado

| Critério | Verificação |
| --- | --- |
| Arquivo alterado, removido, renomeado; ramos; sem mudanças | Testes do `Ingerir` com coletor, índice e embedder falsos de `tests/fakes.py`, contando os textos que chegam ao embedder e os ids gravados; testes da função pura de diferença |
| Chroma | Testes do `IndiceChroma` num diretório temporário: `chunks` devolve o que foi gravado (ida e volta dos metadados) e `aplicar` apaga, substitui e atualiza |
| `updated_at` | Testes do `RastreadorGitHub` com respostas da GraphQL falsas: variável `since`, parada da paginação dos PRs, mescla pelo número, coleta completa sem marca |
| Agenda, botão, pausado | Testes dos casos de uso com fila e catálogo SQLite em memória; teste do laço do worker com `--uma-vez`; `AppTest` da página |
| Fronteiras e suíte | `uv run lint-imports` e `uv run pytest` |
| Passo manual | Commit num repositório de teste, "Sincronizar agora", resultado do job e uma pergunta no chat |

### Riscos

- **Ida e volta dos metadados:** se `_chunk(_metadados(c))` não reproduz o chunk, a diferença vê metadado mudado em tudo. Custa só um `update`, sem embedding, mas suja as contagens. Mitigação: teste de ida e volta para cada tipo de fonte, e comparar só os campos gravados.
- **Ids repetidos:** o `substituir` de hoje aceita a lista como vem; a diferença precisa de ids únicos. Conferir e, se houver repetição, ficar com o primeiro, como o Chroma faria.
- **Issue apagada no GitHub** fica no índice (Fora do escopo).
- **Agenda e relógio:** as datas ficam em UTC no SQLite, como em `jobs`; a página mostra no fuso local.
- **Rodada de avaliação:** até a SPEC-010, nada impede a agenda de rodar durante uma medida manual. Mitigação: a agenda começa desligada.

## Tarefas

Cada tarefa vira um commit e, quando é código, tem teste.

- [x] 1. Domínio: `DiferencaIndice` e `diferenca_do_indice`, com testes de id novo, texto mudado, só metadado e id removido.
- [x] 2. Porta e Chroma: `IndiceVetorial.chunks` e `aplicar`, `IndiceChroma` e o falso de `tests/fakes.py`; teste de ida e volta dos metadados por tipo de fonte.
- [x] 3. `Ingerir` incremental: diferença com a collection existente, embedding só dos textos novos, contagens e SHA anterior no `ResultadoIngestao` e no resultado do job; testes de arquivo alterado, removido, renomeado, ramo novo, ramo que saiu e sem mudanças.
- [x] 4. Coleta incremental de issues e PRs por `updatedAt` no `RastreadorGitHub`, com mescla no bruto; testes.
- [x] 5. Agenda: `AgendaSincronizacao` no domínio, porta `Agenda`, migração 023 e adaptador SQLite; testes.
- [x] 6. Casos de uso de `sincronizacao.py`: ver e configurar a agenda, sincronizar agora e agendar; testes de admin, pausado, ocupado, `solicitado_por = "agenda"` e vencimento.
- [x] 7. Worker: composição e laço do `rag-worker executar` chamando a agenda; teste do worker.
- [x] 8. Interface: página Admin › Sincronização e o "Sincronizar" em Repositórios; `AppTest`.
- [x] 9. Documentos: `visao-geral.md` (camada do índice e ações), `interface.md`, `AGENTS.md` (o `executar` também cuida da agenda) e `aprendizados.md`, se surgir armadilha.
- [x] 10. (Revisão) Chunk de arquivo com o `sha` da ingestão atual: o `sha` mudado vira regravação de metadado, sem embedding, para a consulta registrar o SHA indexado (RNF03). As contagens do job separam o texto e o metadado de verdade da troca de `sha`, para `sem_mudancas` e `chunks_atualizados` não perderem o sentido; testes na diferença, no `Ingerir` e no Chroma.

## Verificação

2026-10-30, commit `65a6936` (nova rodada, depois da tarefa 10 da revisão).

| Critério | Como | Resultado |
| --- | --- | --- |
| Arquivo alterado reindexa só os chunks dele | `test_ingerir_incremental.py::test_arquivo_alterado_reindexa_so_os_chunks_dele`, `test_diferenca_indice.py` | Passou |
| Removido ou renomeado tem os chunks apagados | `test_arquivo_removido_*`, `test_arquivo_renomeado_*` | Passou |
| Regra de ramos (ADR-0027) na sincronização | `test_ramo_novo_entra_e_o_que_saiu_do_conjunto_e_expurgado` | Passou |
| Sem mudança: sem embedding nem escrita, "sem mudanças" | `test_sem_mudanca_nao_chama_o_embedding_nem_escreve_no_indice` | Passou |
| Issues e PRs por `updated_at` e mescla pelo número | `test_rastreador.py` (5 testes novos) | Passou |
| Admin › Sincronização: agenda, frequência, última e próxima; só admin | `tests/app/test_sincronizacao.py`, `tests/aplicacao/test_sincronizacao.py` | Passou |
| Worker grava jobs com `solicitado_por = agenda` | `test_worker.py::test_executar_enfileira_a_sincronizacao_*`, `test_agenda_vencida_*` | Passou |
| "Sincronizar agora" e "Sincronizar" incremental | `test_sincronizar_agora_*`, `test_repositorios.py::test_sincronizar_e_reindexar_gravam_jobs` | Passou |
| Pausado ou ocupado fica de fora | `test_*_pula_o_pausado_e_o_ocupado*` | Passou |
| `uv run lint-imports` | comando | Passou |
| Testes passam | `uv run pytest` | Passou |
| Tarefa 10: `sha` regravado sem embedding | `test_sha_novo_sozinho_regrava_*`, `test_commit_que_nao_toca_o_indexado_*`, `test_aplicar_regrava_o_sha_*` | Passou |
| Passo manual com o worker | humano | Adiado pelo humano ([015-sincronizacao.md](../../testes-manuais/015-sincronizacao.md)) |

```
1383 passed, 4 deselected, 5 warnings in 56.03s
Contracts: 9 kept, 0 broken.
```

## Revisão acadêmica

2026-10-30, commit `46ae09e` (segunda revisão, depois da tarefa 10).

- **CBB e objetivo:** C1 (identificação e captura), pelo RF03 (Should); toca RF02, RF11 e RNF02. Avança o objetivo de manter o acervo atual (A3 incluída) sem refazer o embedding, na etapa de projeto e demonstração da DSR. Nenhuma métrica da avaliação muda; o `responder` não foi tocado (RAG, não agente; RF19 intacto).

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| Pausa da sincronização na rodada (RF19) | Aceitar; vai na SPEC-010 | SPEC-010 deve recusar `AgendarSincronizacao` e `SincronizarAgora` na rodada; a agenda começa desligada |
| `Chunk.sha` mais antigo que o SHA do catálogo (RNF03) | Ajustar nesta entrega | Tarefa 10, feita e verificada em `65a6936` |
| Skill descrevia a sincronização por SHA remoto | Atualizar a skill | `arquitetura.md` e `requisitos.md` da skill, feito na revisão |
| Issue ou PR apagado fica no índice | Aceitar como está | Delimitação no texto (já em "Fora do escopo") |

**Para o texto:** capítulo 4, a sincronização por diferença de chunks (identidade pelo blob, expurgo de ramos sem lógica nova) e por que ela se corrige sozinha após uma execução interrompida; capítulo 5, o número de textos embeddados numa sincronização contra a ingestão completa (vem de `chunks_novos` e `textos_embeddados` nos jobs) e a limitação do apagado no GitHub. Custo a declarar: um commit novo regrava o metadado de todos os chunks (sem embedding), em troca de o registro da consulta trazer o SHA indexado. Pergunta provável da banca: como o índice se mantém fiel ao remoto.

## Desvios e notas

- **Roadmap de 2026-10-18 (ADR-0017):** ganhou o critério de ramo novo e ramo apagado e passou a depender da SPEC-024.
- **Roadmap de 2026-10-25 (segundo):** passou a depender da SPEC-043. O critério de ramos segue a regra do ADR-0027 e reaproveita o expurgo de lá, em vez de repetir a lógica.
- **`/plano` de 2026-10-30, pedido do humano:** um menu para configurar a agenda (Admin › Sincronização) e a sincronização manual na hora ("Sincronizar agora"). Viraram critérios.
- **`/plano` de 2026-10-30, rodada de avaliação:** o critério "rodada de avaliação em curso não é sincronizada" saiu daqui. A rodada só passa a existir na SPEC-010, que já tinha esse bloqueio no escopo; ela deve fazer `AgendarSincronizacao` e `SincronizarAgora` recusarem durante a rodada.
- **`/plano` de 2026-10-30, agenda:** o humano escolheu o intervalo fixo (1, 6 ou 12 h, diária ou semanal), contado da última execução.
- **`/plano` de 2026-10-30, critério novo:** "sem mudança, sem embedding" deixa à vista que o caso comum da agenda não custa nada.
- **Tarefa 3, `sha` fora da comparação:** o `Chunk.sha` é o commit da ingestão e muda em todos os chunks a cada commit novo; contado como metadado, toda sincronização atualizaria o índice inteiro e as contagens perderiam o sentido. A diferença ignora o `sha`: o chunk com o mesmo id (mesmo blob e texto) guarda o SHA da ingestão que o gravou, e o link da citação segue valendo, salvo se um force-push apagar esse commit no GitHub (limitação aceita).
- **Tarefa 2, `aplicar`:** o `upsert` e o `update` do Chroma mesclam o metadado e não tiram a chave que sumiu (`ramos` vazio), e a spec previa `update`. O adaptador apaga e regrava o chunk, o atualizado com o vetor que já tinha.
- **Tarefa 3, renomeado:** o arquivo renomeado com o mesmo texto tem id novo e vai ao embedding de novo, como na tabela do Plano. Reaproveitar o vetor do texto igual exigiria a porta devolver vetores; fica como sugestão.
- **Tarefa 3, fake do coletor:** `ColetorFalso` sem ramos passou a dar o blob de cada arquivo, como o coletor real; sem ele, o arquivo alterado mantinha o id.
- **Tarefa 6, ao ligar a agenda:** ligar a agenda conta o intervalo de agora (`ultima_em` = agora), para que uma execução velha não a dispare no mesmo minuto; mudar só a frequência, ou desligar, mantém a última. "Sincronizar agora" não mexe na última execução da agenda: ela marca só o que a agenda fez, e a tabela de sincronizações mostra todas, com "agenda" ou "manual".
- **Tarefa 6, agenda sem repositório livre:** se todos estão pausados ou ocupados quando a agenda vence, a execução é registrada mesmo assim, para o worker não tentar de novo a cada 5 s; a próxima conta dali.
- **Tarefa 8, vocabulário:** "Reingerir" virou "Sincronizar" na página Repositórios, no ícone (`ICONES["sincronizar"]`) e em `acao_do_job`, e o vocabulário de `interface.md` foi ajustado. O nome volta a ser o de antes da SPEC-030, porque agora o botão faz de fato uma sincronização.
- **Sugestão (fora do escopo):** reaproveitar o vetor de um texto igual ao de um chunk que sumiu (arquivo renomeado) pouparia o embedding do renomeado; exige que a porta devolva vetores em `chunks`.
- **Tarefa 10 (revisão):** o `sha` mudado deixou de ser ignorado: a diferença traz `sha_novo`, e o `aplicar` regrava o metadado desses chunks com o vetor que já tinham, em todos os tipos de fonte, não só nos de arquivo. Eles contam como inalterados, então `sem_mudancas` e `chunks_atualizados` seguem só com conteúdo e metadado reais. Custo: um commit novo regrava o metadado de todo o repositório (sem embedding). Substitui a limitação sobre o `sha` da tarefa 3.
