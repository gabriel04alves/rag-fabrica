# SPEC-015: Sincronização incremental e agendada

- **Status:** Em andamento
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

- [ ] Um commit que altera um arquivo reindexa só os chunks desse arquivo: só os textos novos vão ao embedding (RF03, teste).
- [ ] Arquivo removido ou renomeado tem seus chunks apagados (teste).
- [ ] A sincronização aplica a regra de ramos da SPEC-043 (ADR-0027): um ramo novo entra se couber entre os ramos indexados, e um ramo apagado ou que saiu do conjunto passa pelo expurgo (teste).
- [ ] Sem mudança no remoto, a sincronização não chama o embedding nem escreve no índice, e o job registra "sem mudanças" (teste).
- [ ] Issues e PRs são buscados por `updated_at` desde a última coleta e mesclados na camada bruta pelo número (teste).
- [ ] Admin › Sincronização liga e desliga a agenda e escolhe a frequência; a página mostra a última e a próxima execução. Só o admin altera, conferido no núcleo (RF11, teste).
- [ ] O worker grava um job de sincronização por repositório quando a agenda vence, com `solicitado_por` igual a `agenda`, e cada execução fica registrada em `jobs` (RNF02, teste).
- [ ] O botão "Sincronizar agora" enfileira na hora um job por repositório indexado, e o "Reingerir" de um repositório passa a ser incremental (teste).
- [ ] Repositório pausado ou com job ativo não é sincronizado, nem pela agenda nem pelo botão (teste).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.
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

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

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
