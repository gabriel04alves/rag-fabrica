# SPEC-005: Gestão dos repositórios: estado e ações por `jobs`

- **Status:** Concluída (2026-10-18), por decisão do humano com dois critérios sem o passo manual (Reindexar e Sincronizar)
- **Tipo:** feat
- **Requisitos:** RF02, RNF02
- **CBBs:** C1, C2
- **ADRs relacionados:** ADR-0003, ADR-0005, ADR-0008
- **Depende de:** SPEC-002, SPEC-003, SPEC-024
- **Marco:** Núcleo (2026-10-25)
- **Branch:** `feat/005-gestao-repositorios`
- **PR:** [#12](https://github.com/gabriel04alves/rag-fabrica/pull/12)

## Objetivo

O admin acompanha cada repositório (as pontas dos ramos na última ingestão, data, contagem por classe e erros) e dispara sincronizar, reindexar, pausar e remover pela interface, sem travar o app. É a face visível do C1.

## Fora do escopo

- Sincronização incremental e agendada (SPEC-015); aqui sincronizar refaz a ingestão do repositório.
- Inventário e criação de projetos (SPEC-002).
- Apagar a camada bruta (clone e JSON de discussões) ao remover: remover tira o repositório do índice e do escopo, e o bruto fica para reingerir sem rede.
- Cancelar um job em execução.
- Pausa no comando direto `rag-worker ingerir`, que é ação manual do operador fora da fila.

## Pronto quando

- [x] A página Admin › Repositórios mostra, por repositório, os ramos e o SHA da ponta de cada um na última ingestão (ADR-0017), a data, a contagem por classe e os erros da última execução.
- [ ] "Reindexar" termina com o job concluído e a contagem por classe atualizada, sem travar a interface (RF02; teste do caso de uso e passo manual).
- [ ] "Sincronizar" grava um job que o worker executa, e as pontas mostradas passam a ser as do remoto.
- [x] "Pausar" impede que o worker sincronize ou reindexe o repositório até ele ser retomado, tanto no pedido quanto num job que já estava na fila (teste).
- [x] "Remover" apaga a collection do repositório e o tira dos projetos e do seletor de escopo (teste).
- [x] Um repositório tem no máximo um job pendente ou em execução: um segundo pedido é recusado com mensagem (teste).
- [x] Um job que falha fica com status de erro e mensagem visível na página, sem falha silenciosa (RNF02, teste).
- [x] Os casos de uso dessas ações conferem o papel de admin no núcleo (teste).
- [x] `uv run lint-imports` passa (RNF01).
- [x] Testes passam.

## Plano

### Rastreio

| Parte | Requisito | CBB | Métrica ou uso na avaliação |
| --- | --- | --- | --- |
| Estado por repositório (pontas, data, contagens, último erro) | RF02, RNF02, RNF03 | C1, C2 | Mostra os SHAs que a SPEC-010 congela; contagem por classe é a base das métricas C1 e C2 da SPEC-012 |
| Sincronizar e reindexar por `jobs` | RF02 | C1 | Mantém o índice igual ao remoto (recall do índice, SPEC-012) |
| Pausar | RF02, RF19 | C1 | Congela o índice durante a avaliação (RF03 da skill: "durante a avaliação, a sincronização fica pausada") |
| Remover | RF02 | C1 | Tira do escopo o que não deve ser avaliado |
| Erro do job na página | RNF02 | Suporte | Nenhuma falha silenciosa |

### Domínio (`dominio/`)

- `TipoJob.REMOCAO` novo. Sincronizar e reindexar continuam como `TipoJob.INGESTAO`, com `reprocessar` falso ou verdadeiro nos parâmetros, que o worker já entende.
- `EstadoRepositorio` (dataclass): `repositorio`, `indexado: RepositorioIndexado | None`, `pausado: bool`, `ultimo_job: Job | None`, com `ocupado` (job pendente ou em execução).
- `RepositorioPausado(Exception)`, para o pedido e para o worker.

### Portas (`portas/`)

- `IndiceVetorial.remover(colecao)`: apaga a collection; não falha se ela não existe. Só o worker chama.
- `Catalogo.pausar(repositorio, pausado)`, `Catalogo.pausados() -> set[Repositorio]` e `Catalogo.remover_repositorio(repositorio) -> str | None` (limpa o estado de ingestão e os ramos, tira dos projetos e devolve a collection que havia).
- `Fila.ultimos_por_repositorio() -> dict[str, Job]`: o job mais recente de cada repositório, pelo parâmetro `repositorio`.

### Casos de uso (`aplicacao/`)

- `aplicacao/repositorios.py`, para a interface, todos com `exigir_admin` (RF11):
  - `EstadoDosRepositorios`: junta o catálogo (ingeridos e pausados) e o último job de cada repositório; entra todo repositório ingerido ou com job de ingestão ou remoção.
  - `SolicitarSincronizacao`, `SolicitarReindexacao`, `SolicitarRemocao`: gravam o job. Recusam repositório pausado (sincronizar e reindexar) e repositório ocupado.
  - `PausarRepositorio(usuario, repositorio, pausado)`: só escreve a flag no SQLite, sem job, porque não toca o Chroma.
- `SolicitarIngestao` (do Inventário) passa a recusar repositório pausado e a pular o ocupado, pela mesma regra.
- `aplicacao/remocao.py` com `RemoverRepositorio(indice, catalogo)`: chamado só pelo worker. Limpa o catálogo e apaga a collection. Entra no contrato "A interface não executa trabalho do worker".
- `ExecutarProximoJob` recebe o `Catalogo` e o `remover`: antes de uma ingestão, confere a pausa e falha o job com "repositório pausado" (RNF02); `REMOCAO` chama o `remover`.

### Adaptadores

- `adaptadores/sqlite/migracoes/007_repositorios_pausado.sql`: `ALTER TABLE repositorios ADD COLUMN pausado INTEGER NOT NULL DEFAULT 0`.
- `CatalogoSqlite`: `pausar`, `pausados` e `remover_repositorio` (zera `sha`, `colecao`, `chunks_por_classe`, `ingerido_em` e `pausado`; apaga `repositorios_ramos` e `projeto_repositorios`). A linha fica, porque o inventário aponta para ela; `listar_repositorios` já ignora `sha` nulo, o que tira o repositório do seletor de escopo.
- `FilaSqlite.ultimos_por_repositorio`: `json_extract(parametros, '$.repositorio')` com o maior `id`.
- `IndiceChroma.remover`: `delete_collection`, ignorando `NotFoundError`.

### Composição, interface e worker

- `composicao.py`: os casos de uso novos no `ServicosApp`; `RemoverRepositorio` e o catálogo no `ExecutarProximoJob` do worker.
- `app/app_pages/repositorios.py`, no menu Admin: tabela com Repositório, Situação (ativo, pausado, ocupado), Ramos, Ingerido em, Chunks por classe, Último job e Erro, num `st.fragment(run_every="5s")` para acompanhar sem travar. Abaixo, um `st.selectbox` escolhe o repositório (o `AppTest` não simula seleção de linha do `st.dataframe`) e mostra a tabela das pontas dos ramos e os botões Sincronizar, Reindexar, Pausar ou Retomar e Remover. Remover pede uma confirmação por `st.checkbox`, sem diálogo do navegador. Mensagens de recusa (`AcessoNegado`, `RepositorioPausado`, ocupado) viram `st.error` ou `st.warning`.
- `app/tabelas.py`: `tabela_repositorios` e `tabela_ramos`, sem Streamlit, testadas à parte.
- `cli/worker.py`: sem mudança além da saída do job de remoção, que já sai pelo `print` genérico.

### Import-linter

- Contrato "A interface não executa trabalho do worker" ganha `rag_fabrica.aplicacao.remocao`. Os demais contratos não mudam.

### Verificação de cada critério

| Critério | Como |
| --- | --- |
| Página mostra pontas, data, contagens e erros | `AppTest` com fakes; teste de `tabela_repositorios` e `tabela_ramos`; passo manual no app com um repositório real |
| Reindexar | Teste do caso de uso e do `ExecutarProximoJob` com `reprocessar`; passo manual: clicar, ver o job concluir com o worker rodando e a contagem atualizada |
| Sincronizar | Teste: o job tem `reprocessar` falso e, executado, atualiza as pontas no catálogo; passo manual com o `FabricaAD_backend` ou o `fabricaTransparencia` |
| Pausar | Teste do pedido recusado e do job já na fila que termina em erro "pausado"; retomar libera |
| Remover | Teste do `RemoverRepositorio` (collection apagada no fake e no `IndiceChroma`, fora de `listar_repositorios` e dos projetos) e do `CatalogoSqlite` |
| Um job ativo por repositório | Teste do pedido duplicado |
| Erro visível | `AppTest`: job em erro mostra a mensagem na tabela |
| Papel de admin | Teste de cada caso de uso com usuário comum (`AcessoNegado`) |
| Fronteiras | `uv run lint-imports` |
| Testes | `uv run pytest` |

O passo manual de sincronizar e reindexar gasta cota de embedding (1.000 textos por dia no plano gratuito). Reindexar um repositório já ingerido reembedda todos os textos: usar o menor repositório ingerido.

### Riscos

| Risco | Mitigação |
| --- | --- |
| Corrida: o app remove enquanto o worker ingere o mesmo repositório | Regra de um job ativo por repositório, conferida no pedido |
| Pausar depois de enfileirar | O worker confere a pausa ao executar e falha o job com mensagem |
| Cota de embedding no passo manual | Repositório pequeno; o teste automático não usa rede |
| Remover sem querer | Confirmação por checkbox; o bruto fica no disco, e reindexar a partir dele não chama o GitHub |
| `json_extract` sobre parâmetros antigos sem `repositorio` (inventário) | O filtro ignora jobs sem a chave |

Sem dependência nova e sem ADR: as portas ganham métodos, e as regras de arquitetura não mudam.

## Tarefas

- [x] 1. Domínio: `TipoJob.REMOCAO`, `EstadoRepositorio` e `RepositorioPausado`, com testes.
- [x] 2. Portas e fakes: `IndiceVetorial.remover`, `Catalogo.pausar`, `pausados` e `remover_repositorio`, `Fila.ultimos_por_repositorio`; teste de conformidade das portas.
- [x] 3. SQLite: migração 007, `pausar`, `pausados`, `remover_repositorio` e `ultimos_por_repositorio`, com testes.
- [x] 4. Chroma: `IndiceChroma.remover`, com teste.
- [x] 5. Casos de uso da interface (`aplicacao/repositorios.py`) e a regra de pausa e ocupado no `SolicitarIngestao`, com testes de papel, pausa e duplicidade.
- [x] 6. Worker: `RemoverRepositorio` (`aplicacao/remocao.py`), pausa e remoção no `ExecutarProximoJob`, contrato do import-linter, com testes.
- [x] 7. Composição: casos de uso novos no app e no worker, com teste.
- [x] 8. Página Admin › Repositórios e `tabelas.py`, com testes `AppTest`.
- [x] 9. Documentação: `visao-geral.md` (página, portas e `jobs`) e o `AGENTS.md`, se os comandos mudarem.

## Verificação

**2026-10-18, commit `df58ceb`** (terceira rodada; o código é o mesmo do `481635a`, e só os docs mudaram). Oito critérios passaram. Reindexar e Sincronizar falharam por causa externa: a cota diária de embedding acabou.

| Critério | Como | Resultado |
| --- | --- | --- |
| Página mostra pontas, data, contagens e erros | `tests/app/test_repositorios.py` e passo manual no app real com `FabricaAD_backend` e `fabricaTransparencia` (segunda rodada) | Passou |
| Reindexar conclui e atualiza a contagem | `test_reindexar_atualiza_a_contagem_por_classe` passou. Passo manual: o job 12 (`reprocessar: true`) começou às 21:36:01 UTC, e o humano interrompeu o worker com ^C, depois que o job anterior bateu na cota | Falhou: o job não concluiu e segue `executando` no banco |
| Sincronizar atualiza as pontas | Testes do job de ingestão passaram. Passo manual: o job 11 (`fabricaTransparencia`) terminou em erro `429 RESOURCE_EXHAUSTED`, cota diária de 1.000 textos do `gemini-embedding-2`, com `retryDelay` de 8.638 s | Falhou por cota; o erro ficou gravado e visível (RNF02) |
| Pausar | `test_repositorio_pausado_nao_sincroniza_nem_reindexa`, `test_job_de_repositorio_pausado_depois_de_enfileirado_vira_erro`, `test_app_e_worker_gerenciam_repositorios` | Passou |
| Remover | `test_worker_remove_o_repositorio`, `tests/aplicacao/test_remocao.py`, `test_remover_tira_do_indice_dos_projetos_e_da_pausa` (SQLite), `test_remover_apaga_a_collection` (Chroma) | Passou |
| Um job ativo por repositório | `test_um_job_ativo_por_repositorio`, `test_segundo_pedido_mostra_aviso` | Passou |
| Erro visível | `test_mostra_pontas_contagem_e_erro`, `test_estado_junta_indice_pausa_e_ultimo_job`; no real, o 429 do job 11 ficou na coluna Erro | Passou |
| Papel de admin | `test_gestao_so_para_admin`, `test_usuario_sem_papel_nao_ve_a_pagina` | Passou |
| Fronteiras | `uv run lint-imports` | Passou |
| Testes | `uv run pytest` | Passou |

O worker real concluiu o inventário (job 10: 46 repositórios, 3 vazios). O job 11 falhou na cota diária de embeddings. O job 12 foi interrompido por ^C e ficou `executando`. O worker só o marca como erro "interrompido" no próximo start, e até lá o `FabricaAD_backend` aparece ocupado na página. Para fechar os dois critérios: esperar a cota renovar, rodar `uv run rag-worker executar --uma-vez` (que marca o job 12 como interrompido), pedir de novo Sincronizar e Reindexar pela página e rodar o worker outra vez.

```text
================ 321 passed, 1 deselected, 3 warnings in 11.68s ================
Contracts: 6 kept, 0 broken.
job 11 (ingestao) erro: 429 RESOURCE_EXHAUSTED. ... limit: 1000, model: gemini-embedding-2
```

## Revisão acadêmica

**2026-10-18, commit `9c6c0e8`.** Revisão feita com dois critérios ainda pendentes na verificação (Reindexar e Sincronizar, que esperam o worker real), por escolha do humano.

- **CBBs:** C1 (identificação e captura: a face visível do ciclo de vida de cada repositório) e C2 (contagem por classe na página).
- **Objetivo específico:** 3 (fluxo de identificação, captura, perfilamento e classificação, com segregação por projeto). Etapa da DSR: 3, projeto e desenvolvimento, e apoio à 4, demonstração, porque é por esta página que os três projetos escolhidos são mantidos no índice.
- **Sem ressalva:** rastreio (RF02, RNF02), RAG não agente (o `responder` não mudou), taxonomia (as classes vêm do `ClasseAtivo`), reprodutibilidade (pontas completas de cada ramo na página), escopo e segredos.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| A pausa manual por repositório não basta para congelar o índice da avaliação (RF19): a remoção ignora a pausa, e o `rag-worker ingerir` direto passa por cima dela | Pendência para a SPEC-010 | `pendencias.md`, "Bloqueiam a avaliação" |
| A página mostra chunks por classe, e a métrica C1 conta ativos e arquivos por classe | Aceito: a página é operacional; a tabela do Cap. 5 sai do resultado do job, na SPEC-012 | Aceito, delimitação abaixo |
| A tela de acompanhamento da indexação em tempo real, pedida na verificação, é escopo novo | Entra no marco Núcleo, por decisão do humano | `pendencias.md`; o `/roadmap` cria a spec |
| A skill diz "último SHA ingerido" no RF02; a entrega mostra a ponta de cada ramo (ADR-0017) | Lacuna de documentação | `pendencias.md`, "Lacunas de documentação" |

### Para o texto

- **Cap. 4 (artefato):** a gestão dos repositórios separa pedir de executar. A interface grava o pedido em `jobs`, e só o worker escreve no índice (regras 3 e 4 do trabalho). A regra de um job ativo por repositório evita que remover corra com uma ingestão. Sincronizar refaz a ingestão inteira; a incremental é o RF03 (SPEC-015).
- **Cap. 4, reprodutibilidade:** a página mostra o SHA completo da ponta de cada ramo na última ingestão, o mesmo que a rodada de avaliação registra (RNF03, ADR-0017).
- **Delimitação:** a contagem da página é de chunks, a unidade do índice. A métrica C1 do Cap. 5 conta ativos e arquivos por classe e vem do resultado da ingestão (SPEC-012).
- **Pergunta provável da banca:** "por que sincronizar reembedda tudo?". Resposta: a sincronização incremental (RF03) é Should e vem depois; a cota de embedding medida na SPEC-024 justifica a ordem.

## Desvios e notas

- **Roadmap de 2026-10-18 (ADR-0017):** a página mostra a ponta de cada ramo em vez de um único SHA, e a spec passa a depender da SPEC-024.
- **`/plano` de 2026-10-18:** a pausa vale também para reindexar e para um job que já estava na fila; entrou o critério de um job ativo por repositório, para que remover não corra com uma ingestão; o Fora do escopo passou a dizer que remover não apaga a camada bruta, não cancela job em execução e não vale para o `rag-worker ingerir` direto.
- **Tarefa 1:** além de `RepositorioPausado`, o domínio ganhou `RepositorioOcupado` e `Job.ativo`, para que a recusa de um segundo job tenha um tipo próprio e a página a mostre sem confundir com erro de validação.
- **Ordem das tarefas:** as tarefas 3 e 4 (SQLite e Chroma) vieram antes da 2 (portas e fakes). Se a porta ganhasse os métodos primeiro, o teste que confere se o SQLite cumpre a porta quebraria entre dois commits. Um repositório reingerido continua pausado: a pausa só muda pelo botão ou pela remoção.
- **Tarefa 5:** o `SolicitarIngestao` do Inventário pula o repositório pausado ou ocupado em vez de recusar o lote, para que um pedido de vários repositórios não pare num só; a página compara o número de jobs gravados com o de pedidos. O `EstadoDosRepositorios` esconde o repositório cuja remoção terminou, para que ele saia da página.
- **Tarefa 6:** o `ExecutarProximoJob` recebe o catálogo e o `remover`, e a composição do worker já os liga nesta tarefa, para que o worker real continue montando; a tarefa 7 liga os casos de uso do app. A remoção limpa o catálogo antes da collection: se a collection falhar, o repositório já saiu do escopo e o erro fica no job.
- **Tarefa 8:** as ações rodam em `on_click`, antes do script, para que os botões já reflitam o pedido (Sincronizar e Reindexar ficam desabilitados com o repositório pausado ou ocupado, e Pausar vira Retomar). Remover não fica desabilitado quando o repositório está ocupado: o núcleo recusa, e a página mostra o aviso. O Inventário avisa quantos repositórios foram pulados.
- **Sugestão do humano na verificação (2026-10-18):** uma tela ou interface para acompanhar a indexação e o status em tempo de execução (etapa atual, progresso dos embeddings, ramos e textos processados). Fora do escopo desta spec: hoje o worker só grava o resultado no fim do job. Registrada em `pendencias.md` para o `/roadmap` criar a spec.
- **Observação da terceira verificação (2026-10-18):** um ^C no `rag-worker executar` deixa o job em execução como `executando`, e o repositório fica bloqueado na página até o próximo start do worker, que o marca como erro "interrompido" (comportamento da SPEC-002). Sugestão: o worker marcar o job como interrompido ao receber o ^C. Não implementado: fica para decisão do humano.
- **Encerramento (2026-10-18), decisão do humano:** a spec foi encerrada com Reindexar e Sincronizar desmarcados. Os testes automáticos dos dois passaram; falta só o passo manual com o worker real, que parou na cota diária de embedding (causa externa). O humano julgou a entrega suficiente para subir. O passo manual ficou registrado como pendência herdada na SPEC-006.

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
