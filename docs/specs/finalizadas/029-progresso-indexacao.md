# SPEC-029: Acompanhamento da indexação em tempo real

- **Status:** Concluída (2026-10-20), por decisão do humano com três critérios desmarcados (passos manuais e suíte em `/mnt/c`), registrados como pendências
- **Tipo:** feat
- **Requisitos:** RF02, RNF02
- **CBBs:** C1, Suporte
- **ADRs relacionados:** ADR-0005, ADR-0008
- **Depende de:** SPEC-005
- **Marco:** Complementos
- **Branch:** `feat/029-progresso-indexacao`
- **PR:** [#19](https://github.com/gabriel04alves/rag-fabrica/pull/19)

## Objetivo

O admin acompanha pela interface um job de ingestão em execução: a etapa atual, os ramos lidos e os textos embeddados sobre o total, com a hora da última atualização. O comando direto `rag-worker ingerir` mostra o mesmo progresso no terminal. Hoje o worker só grava o resultado no fim, e a página mostra apenas pendente, executando e concluído.

O contador de ramos aparece quando a leitura dos ramos termina, não ramo a ramo: o `Coletor` lê todos os ramos numa chamada, e o passo longo é o embedding, limitado pela cota (100 textos por minuto). O contador que avança durante o job é o de textos embeddados.

## Fora do escopo

- Cancelar um job em execução.
- Estimar tempo restante ou prever a cota de embedding.
- Sincronização incremental e agendada (SPEC-015).
- Progresso do `rag-worker ingerir` gravado em `jobs` ou mostrado na interface: o comando roda fora da fila e só imprime no terminal.
- Progresso no `rag-worker ingerir --estimar`, que não chama o embedding.
- Progresso dos jobs de inventário e de remoção: são curtos e ficam como estão.
- Progresso ramo a ramo dentro da leitura do clone (mudaria a porta `Coletor`).

## Pronto quando

- [x] O worker grava o progresso do job (etapa, ramos e textos embeddados sobre o total) durante a execução, não só no fim, a cada lote de embedding (teste do caso de uso com fakes).
- [x] O progresso só leva etapa, contagens e hora, nunca texto ingerido (RF18, teste).
- [ ] A página Admin › Repositórios mostra o progresso do job em execução e o atualiza sem travar a interface (`AppTest` e passo manual com o worker real).
- [ ] `uv run rag-worker ingerir` imprime cada atualização do progresso (etapa, ramos e textos embeddados sobre o total) no stderr durante a execução, e o resumo final segue no stdout como hoje (teste da CLI com `capsys` e passo manual).
- [x] Um job que falha no meio mantém o último progresso e a mensagem de erro visíveis (RNF02, teste).
- [x] Só o worker escreve o progresso; a interface só lê (teste e `uv run lint-imports`).
- [x] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Uma coluna nova em `jobs`, um método novo na porta `Fila` e um callback opcional no `Ingerir`. Nada de porta ou adaptador novo, nem dependência nova. Não toca Chroma, Gemini nem a porta `Embedder`.

| Parte | Módulo | Serve a |
| --- | --- | --- |
| Domínio: `EtapaIngestao` (`StrEnum`: discussões, ramos, histórico, ativos, embedding, índice) e `ProgressoIngestao` (`dataclass` congelada: etapa, `ramos: int \| None`, `textos_embeddados`, `textos_total: int \| None`), com a fração embeddada e a `descricao` em português ("embedding 300/1.200 textos · 12 ramos"), que a página e a CLI reaproveitam. `Job.progresso: ProgressoIngestao \| None` e `Job.progresso_em: datetime \| None`. | `dominio/jobs.py` | RF02, C1 |
| Porta `Fila.registrar_progresso(job_id, progresso, em)`. A `FilaFalsa` acompanha. | `portas/__init__.py`, `tests/fakes.py` | RF02 |
| SQLite: migração `011_jobs_progresso.sql` (colunas `progresso`, em JSON, e `progresso_em`). `registrar_progresso` faz `UPDATE ... WHERE id = ? AND status = 'executando'`, para que uma escrita atrasada não mexa num job encerrado. `concluir`, `falhar` e `interromper_executando` não tocam a coluna: o último progresso fica junto do erro. O WAL deixa o app ler enquanto o worker escreve (ADR-0008). | `adaptadores/sqlite/` | RF02, RNF02 |
| `Ingerir.__call__(repositorio, reprocessar, progresso=None)`: avisa no começo de cada etapa e, no embedding, chama `embeddar_documentos` em lotes de `lote_progresso` (100, igual ao lote do adaptador e à cota por minuto), avisando depois de cada lote. O callback recebe só etapa e contagens. Sem callback, o resultado não muda. O núcleo não conhece a fila: o callback é um `Callable` (ADR-0005). | `aplicacao/ingerir.py` | RF02, C1 |
| `ExecutarProximoJob`: no job de ingestão, passa ao `ingerir` um callback que põe a hora do `Relogio` e chama `fila.registrar_progresso(job.id, ...)`. É o único chamador de `registrar_progresso`. | `aplicacao/execucao.py` | RF02, RNF02 |
| Interface: coluna "Progresso" em `tabela_repositorios` (por exemplo, "embedding 300/1.200 · 12 ramos") e, no fragment `painel_estado`, que já roda a cada 5 s, um `st.progress` por job em execução, com a etapa e "atualizado às HH:MM:SS". Um job em erro mostra o último progresso na coluna e o erro na coluna "Erro". | `app/tabelas.py`, `app/app_pages/repositorios.py` | RF02, RNF02 |
| CLI: `rag-worker ingerir` passa ao `ingerir` um callback que imprime `progresso.descricao` no stderr a cada atualização; o stdout segue só com o resumo final. `executar` não muda. | `cli/worker.py` | RF02, RNF02 |
| `visao-geral.md` e o `AGENTS.md` (comando): progresso em `jobs`, na gestão dos repositórios e na CLI. | docs | — |

**Contratos do import-linter:** nenhum novo. A interface já não pode importar `execucao` nem adaptadores (RNF01, RF02). Um teste novo confere, no código-fonte, que fora da porta, do adaptador SQLite e do fake só `aplicacao/execucao.py` chama `registrar_progresso`: é a prova de que só o worker escreve o progresso.

**Métrica da avaliação:** nenhuma. É suporte operacional ao C1 (a face visível da captura, RF02) e ao RNF02 (nenhuma falha silenciosa). Não muda o índice, o `responder` nem os parâmetros registrados, então não afeta a reprodutibilidade (RNF03). O `jobs.resultado` continua igual.

**Como cada critério será verificado:**

- Progresso durante a execução: teste do `Ingerir` com fakes e `lote_progresso=2`, que confere a sequência de etapas e os contadores crescentes até o total; teste do `ExecutarProximoJob` em que o `ingerir` falso lê a `FilaFalsa` no meio e vê o progresso gravado com o job em execução.
- CLI: teste do `rag-worker ingerir` com um `ingerir` falso que emite progresso; o `capsys` mostra as linhas no stderr e o resumo no stdout. Passo manual com `--reprocessar` num repositório pequeno.
- Sem texto: teste que serializa o progresso e confere que só há etapa, números e hora.
- Página: `AppTest` com um job em execução com progresso (barra e texto) e um job em erro com o último progresso e o erro. Passo manual: Reindexar um repositório pequeno com `uv run rag-worker executar` rodando e ver a barra avançar sem a página travar.
- Falha no meio: teste do `ExecutarProximoJob` com um `ingerir` que grava progresso e levanta; o job fica em erro com o progresso e a mensagem. Teste SQLite de que `falhar` e `interromper_executando` preservam a coluna e de que `registrar_progresso` num job encerrado não faz nada.
- Só o worker escreve: o teste de fonte acima e `uv run lint-imports`.
- `uv run lint-imports` e `uv run pytest`.

**Riscos:**

- O passo manual gasta cota de embedding. Mitigação: reindexar o menor repositório indexado. Se a cota acabar, a barra parada com a hora da última atualização é o comportamento esperado durante a espera do 429.
- Os lotes no `Ingerir` mudam o número de chamadas ao `Embedder`, não os vetores nem a ordem; no Gemini o lote já era 100. Um teste confere que o resultado é o mesmo com e sem callback.
- A suíte em `/mnt/c` é lenta e pode estourar o tempo-limite do `AppTest` (aprendizados, 2026-10-20).
- A SPEC-029 é de Complementos e sai antes das SPEC-009, 004 e 010, que estão antes no roadmap e no caminho da avaliação, a pedido do humano.

## Tarefas

1. [x] Domínio: `EtapaIngestao`, `ProgressoIngestao` e `Job.progresso`, com testes.
2. [x] Porta `Fila.registrar_progresso`, `FilaFalsa`, migração 011 e `FilaSqlite`, com testes (só em execução, preservado no erro e na interrupção).
3. [x] `Ingerir`: callback de progresso por etapa e por lote de embedding, com testes (sequência, contadores, resultado igual sem callback, sem texto).
4. [x] `ExecutarProximoJob`: callback ligado à fila com a hora do relógio, com testes (progresso durante o job e falha no meio).
5. [x] Teste de fonte: só `execucao` chama `registrar_progresso`.
6. [x] CLI: `rag-worker ingerir` imprime o progresso no stderr, com teste.
7. [x] Admin › Repositórios: coluna "Progresso" e barra no fragment, com `AppTest`.
8. [x] `visao-geral.md` e `AGENTS.md`.

## Verificação

**2026-10-20, commit `1f9d892`.** Um critério falhou e dois ficaram com o passo manual pendente.

| Critério | Como | Resultado |
| --- | --- | --- |
| Worker grava o progresso a cada lote | `test_progresso_ingestao.py`, `test_jobs.py` | Passou |
| Progresso sem texto ingerido | teste de serialização | Passou |
| Página mostra e atualiza o progresso | `AppTest` (`test_repositorios.py`); passo manual | `AppTest` passou; passo manual adiado pelo humano ([`testes-manuais/`](../../testes-manuais/029-progresso-indexacao.md)) |
| `rag-worker ingerir` imprime o progresso no stderr | `test_worker.py` com `capsys`; passo manual | Teste passou; passo manual adiado pelo humano ([`testes-manuais/`](../../testes-manuais/029-progresso-indexacao.md)) |
| Falha no meio mantém progresso e erro | `test_jobs.py`, `test_sqlite_progresso.py` | Passou |
| Só o worker escreve o progresso | `test_fronteiras.py`; `lint-imports` | Passou |
| `uv run lint-imports` | comando | Passou: 6 contratos |
| Testes passam | `uv run pytest` | **Falhou**: 492 passaram, 1 falhou |

A falha é o `tests/app/test_admin.py::test_inventario_lista_metricas_e_pede_atualizacao` (página de inventário, SPEC-002), que estourou o tempo-limite do `AppTest`. O teste falhou também quando rodado sozinho. Nem a página nem o teste foram alterados por esta spec. É o mesmo sintoma da lentidão do WSL em `/mnt/c` anotado em "Desvios e notas".

```text
FAILED tests/app/test_admin.py::test_inventario_lista_metricas_e_pede_atualizacao
===== 1 failed, 492 passed, 1 deselected, 3 warnings in 239.12s (0:03:59) ======

E       RuntimeError: AppTest script run timed out after 10(s)

Contracts: 6 kept, 0 broken.
```

## Revisão acadêmica

**2026-10-20, commit `c9f50f6`.** Sem ajustes na entrega; quatro pontos foram registrados.

- **CBBs:** C1 (a face visível da captura, RF02) e Suporte (RNF02, nenhuma falha silenciosa).
- **Objetivo:** 3 (fluxo de captura), na etapa 3 da DSR (projeto e desenvolvimento).
- **Passaram sem ressalva:**
  - rastreio: RF02, RNF02 e C1;
  - métrica: nenhuma, declarado no plano;
  - RAG, não agente;
  - taxonomia e classe A3;
  - avaliação pelo mesmo `responder`;
  - reprodutibilidade e segredos: o progresso guarda só a etapa e as contagens, e o índice não muda;
  - escopo.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| P1. `AppTest` estourou o tempo-limite em `/mnt/c`. No mesmo commit, em disco Linux: 493 testes passaram em 21 s, e as páginas, em 3 de 3 rodadas | Pendência | [`pendencias.md`](../../memoria/pendencias.md), "Suíte lenta em `/mnt/c`" |
| P2. A 029 saiu antes do caminho crítico (009, 004 e 010) | O humano define a ordem pelo ambiente e pela aplicabilidade; a avaliação fica no fim e a próxima entrega é a SPEC-013. O risco ao marco de 2026-11-01 ficou como pendência | [`specs/README.md`](../README.md), "Ordem de execução"; [`pendencias.md`](../../memoria/pendencias.md), seção Cronograma |
| P3. Passos manuais da página e da CLI adiados | Pendência | [`pendencias.md`](../../memoria/pendencias.md); [`testes-manuais/`](../../testes-manuais/029-progresso-indexacao.md) |
| P4. A skill promete checkpoint no embedding, e o repositório não tem | Pendência da skill; o texto não afirma retomada | [`pendencias.md`](../../memoria/pendencias.md), "Lacunas de documentação" |

**Para o texto:**

- **Cap. 4 (artefato):** o RNF02 ganha observabilidade durante a execução, e não só no fim. O worker grava em `jobs` a etapa e os textos embeddados sobre o total; a interface só lê. Isso reforça a separação entre app e worker (RF02, ADR-0005).
- **Cap. 4 (limitação):** o passo longo da ingestão é o embedding, limitado pela cota de 100 textos por minuto. A duração de um repositório vem de `iniciado_em` e `concluido_em`, com o total de textos em `jobs.resultado`. Não há checkpoint: reindexar recomeça do zero.
- **Pergunta da banca:** "por que uma entrega operacional antes da avaliação?". Resposta: a ordem segue o ambiente de desenvolvimento disponível; a entrega não muda o índice nem o `responder`, e por isso não afeta a reprodutibilidade (RNF03).

## Desvios e notas

- **Encerramento de 2026-10-20:** encerrada por decisão do humano com três critérios desmarcados. A página e a CLI esperam os passos manuais em [`testes-manuais/`](../../testes-manuais/029-progresso-indexacao.md). "Testes passam" falhou em `/mnt/c` por tempo-limite do `AppTest`, e os 493 testes passaram em disco Linux no mesmo commit. As pendências estão em [`pendencias.md`](../../memoria/pendencias.md), seção "Ambiente e verificação adiada".

- **Roadmap de 2026-10-18:** criada a partir da pendência "Acompanhar a indexação em tempo real" (verificação e revisão da SPEC-005), que o humano pôs no marco Núcleo. Se o Núcleo apertar, é a primeira candidata a ir para Complementos.

- **Plano de 2026-10-20:** a pedido do humano, o progresso também aparece no terminal do `rag-worker ingerir`; o Fora do escopo passou a excluir só a gravação em `jobs` e a interface para esse comando.

- **Implementação de 2026-10-20:** o `test_mostra_pontas_contagem_e_erro` (SPEC-005) estoura o tempo-limite de 10 s do `AppTest` de forma intermitente, com e sem as mudanças desta spec (duas falhas em duas rodadas sem elas). É a lentidão do WSL em `/mnt/c`, em diagnóstico numa sessão à parte; o tempo-limite não foi mexido aqui. Os testes novos da página passaram.

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
