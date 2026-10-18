# SPEC-005: Gestão dos repositórios: estado e ações por `jobs`

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF02, RNF02
- **CBBs:** C1, C2
- **ADRs relacionados:** ADR-0003, ADR-0005, ADR-0008
- **Depende de:** SPEC-002, SPEC-003, SPEC-024
- **Marco:** Núcleo (2026-10-25)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O admin acompanha cada repositório (último SHA ingerido, data, contagem por classe e erros) e dispara sincronizar, reindexar, pausar e remover pela interface, sem travar o app. É a face visível do C1.

## Fora do escopo

- Sincronização incremental e agendada (SPEC-015); aqui sincronizar refaz a ingestão do repositório.
- Inventário e criação de projetos (SPEC-002).

## Pronto quando

- [ ] A página Admin › Repositórios mostra, por repositório, os ramos e o SHA da ponta de cada um na última ingestão (ADR-0017), a data, a contagem por classe e os erros da última execução.
- [ ] "Reindexar" termina com o job concluído e a contagem por classe atualizada, sem travar a interface (RF02; teste do caso de uso e passo manual).
- [ ] "Sincronizar" grava um job que o worker executa, e as pontas mostradas passam a ser as do remoto.
- [ ] "Pausar" impede que o worker sincronize o repositório até ele ser retomado (teste).
- [ ] "Remover" apaga a collection do repositório e o tira dos projetos e do seletor de escopo (teste).
- [ ] Um job que falha fica com status de erro e mensagem visível na página, sem falha silenciosa (RNF02, teste).
- [ ] Os casos de uso dessas ações conferem o papel de admin no núcleo (teste).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Casos de uso das ações, com conferência de papel
- [ ] Execução das ações no worker
- [ ] Página Admin › Repositórios

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- **Roadmap de 2026-10-18 (ADR-0017):** a página mostra a ponta de cada ramo em vez de um único SHA, e a spec passa a depender da SPEC-024.

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
