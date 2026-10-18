# SPEC-029: Acompanhamento da indexação em tempo real

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF02, RNF02
- **CBBs:** C1, Suporte
- **ADRs relacionados:** ADR-0005, ADR-0008
- **Depende de:** SPEC-005
- **Marco:** Núcleo (2026-10-25)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O admin acompanha pela interface um job de ingestão em execução: a etapa atual, os ramos processados e os textos embeddados sobre o total. Hoje o worker só grava o resultado no fim, e a página mostra apenas pendente, executando e concluído.

## Fora do escopo

- Cancelar um job em execução.
- Estimar tempo restante ou prever a cota de embedding.
- Sincronização incremental e agendada (SPEC-015).
- Progresso do comando direto `rag-worker ingerir`, fora da fila, além da saída no terminal.

## Pronto quando

- [ ] O worker grava o progresso do job (etapa, ramos e textos embeddados sobre o total) durante a execução, não só no fim (teste do caso de uso com fakes).
- [ ] A página Admin › Repositórios mostra o progresso do job em execução e o atualiza sem travar a interface (`AppTest` e passo manual com o worker real).
- [ ] Um job que falha no meio mantém o último progresso e a mensagem de erro visíveis (RNF02, teste).
- [ ] Só o worker escreve o progresso; a interface só lê (teste e `uv run lint-imports`).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Domínio e porta `Fila`: progresso do job (etapa, contadores).
- [ ] SQLite: coluna ou tabela de progresso em `jobs`, com migração e testes.
- [ ] Ingestão: informar o progresso por um callback, sem acoplar o núcleo à fila.
- [ ] Página Admin › Repositórios: progresso do job em execução no fragment existente.
- [ ] `visao-geral.md`.

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- **Roadmap de 2026-10-18:** criada a partir da pendência "Acompanhar a indexação em tempo real" (verificação e revisão da SPEC-005), que o humano pôs no marco Núcleo. Se o Núcleo apertar, é a primeira candidata a ir para Complementos.

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
