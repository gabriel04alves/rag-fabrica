# SPEC-015: Sincronização incremental e agendada

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF03
- **CBBs:** C1
- **ADRs relacionados:** ADR-0009, ADR-0011
- **Depende de:** SPEC-005
- **Marco:** Complementos
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O worker sincroniza os repositórios por agenda e sob demanda, reprocessando só o que mudou desde o último SHA ingerido e as issues e PRs atualizados.

## Fora do escopo

- Ingestão por webhook a cada commit (fora do escopo dos requisitos).
- Sincronizar durante uma rodada de avaliação, que a SPEC-010 bloqueia.

## Pronto quando

- [ ] Um commit que altera um arquivo reindexa só os chunks desse arquivo (RF03, teste).
- [ ] Arquivo removido ou renomeado tem seus chunks apagados (teste).
- [ ] Issues e PRs são buscados por `updated_at` desde a última sincronização (teste).
- [ ] O worker grava jobs de sincronização numa agenda configurável, e cada execução fica registrada em `jobs` (RNF02).
- [ ] Repositório pausado e rodada de avaliação em curso não são sincronizados (teste).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Diferença por SHA e remoção de chunks
- [ ] Coleta incremental de issues e PRs
- [ ] Agenda no worker

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
