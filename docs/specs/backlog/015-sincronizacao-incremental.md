# SPEC-015: Sincronização incremental e agendada

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF03
- **CBBs:** C1
- **ADRs relacionados:** ADR-0009, ADR-0011, ADR-0017
- **Depende de:** SPEC-005, SPEC-024, SPEC-043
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
- [ ] A sincronização aplica a regra de ramos da SPEC-043 (ADR-0027): um ramo novo entra se couber entre os ramos indexados, e um ramo apagado ou que saiu do conjunto passa pelo expurgo (teste).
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

- **Roadmap de 2026-10-18 (ADR-0017):** ganhou o critério de ramo novo e ramo apagado e passou a depender da SPEC-024.

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
- Roadmap de 2026-10-25 (segundo): passou a depender da SPEC-043. O critério de ramos segue a regra do ADR-0027 e reaproveita o expurgo de lá, em vez de repetir a lógica.
