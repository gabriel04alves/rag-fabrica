# SPEC-NNN: Título da entrega

- **Status:** Rascunho | Aprovada (AAAA-MM-DD) | Em andamento | Concluída (AAAA-MM-DD) | Abandonada (motivo)
- **Tipo:** feat | fix | docs | chore | refactor | test
- **Requisitos:** RFxx, RNFxx
- **CBBs (KM):** A2, A4, B2, B3, B4, B5 ou Avaliação; entrega só de documentação, "—" e o objetivo
- **ADRs relacionados:** ADR-NNNN
- **Depende de:** SPEC-NNN, `pendência: nome` ou nada
- **Marco:** nome do marco (AAAA-MM-DD), Bônus ou Hotfix
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Uma ou duas frases: o que passa a funcionar quando esta entrega fechar, e para quem.

## Fora do escopo

- O que parece fazer parte, mas fica para outra spec.

## Pronto quando

- [ ] Critério verificável 1 (como verificar: teste, comando ou passo manual).
- [ ] Critério verificável 2.
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

- [ ] Tarefa 1
- [ ] Tarefa 2

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
