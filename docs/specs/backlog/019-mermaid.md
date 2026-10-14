# SPEC-019: Diagramas mermaid nas respostas

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF07
- **CBBs:** B2
- **ADRs relacionados:** ADR-0001
- **Depende de:** SPEC-007
- **Marco:** Complementos
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Perguntas sobre estrutura ou fluxo recebem, além do texto, um diagrama mermaid renderizado no chat.

## Fora do escopo

- Diagrama em perguntas que não são de estrutura ou fluxo.
- Rodar de novo a avaliação: se esta spec fechar depois dela, a mudança no prompt vai para as limitações.

## Pronto quando

- [ ] O prompt só pede diagrama quando a pergunta é sobre estrutura ou fluxo (teste do montador do prompt).
- [ ] Uma pergunta sobre um fluxo exibe o diagrama renderizado (RF07; passo manual).
- [ ] Um diagrama com erro de sintaxe aparece como código, sem quebrar a resposta (teste).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Pedido de diagrama no prompt
- [ ] Renderização com fallback para código

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
