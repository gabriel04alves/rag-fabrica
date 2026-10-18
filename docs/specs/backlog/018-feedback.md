# SPEC-018: Feedback nas respostas

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF17
- **CBBs:** C4
- **ADRs relacionados:** ADR-0001
- **Depende de:** SPEC-007
- **Marco:** Complementos
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O usuário avalia cada resposta com `st.feedback` e um comentário opcional, e o voto fica ligado à consulta. Se a avaliação com bolsistas entrar, o feedback vira dado de utilidade percebida, e esta spec sobe para o marco Avaliação.

## Fora do escopo

- Questionário da avaliação com bolsistas.
- Mostrar o feedback no painel.

## Pronto quando

- [ ] Cada resposta do chat tem `st.feedback` e um campo opcional de comentário.
- [ ] O voto e o comentário ficam gravados e ligados à linha de `consultas` (RF17, teste).
- [ ] Votar de novo na mesma resposta atualiza o voto em vez de duplicá-lo (teste).
- [ ] O feedback guarda o id pseudônimo, nunca o e-mail (RNF04, teste).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Tabela de feedback ligada a `consultas`
- [ ] Widget de feedback no chat

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
