# SPEC-008: Autoria na resposta e "quem sabe sobre X"

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF13, RNF04 (e a sugestão de autores na abstenção do RF14)
- **CBBs:** B4
- **ADRs relacionados:** ADR-0011
- **Depende de:** SPEC-007
- **Marco:** Núcleo (2026-10-25)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O sistema deriva do `git log` quem trabalhou em cada arquivo (classe A5), mostra esses autores pelo handle do GitHub nas respostas, responde "quem sabe sobre X" e, na abstenção, sugere quem trabalhou na área. É onde o sistema aponta para o conhecimento tácito, sem capturá-lo.

## Fora do escopo

- Medir a cobertura de proveniência e o acerto nas perguntas de autoria do golden (SPEC-012).
- Perfil de especialista com área declarada; a autoria vem só do git.

## Pronto quando

- [ ] A ingestão grava os autores de cada arquivo, derivados do `git log`, como ativos ou metadados da classe A5 (teste).
- [ ] O autor aparece pelo handle do GitHub; o e-mail não é gravado no índice, em `consultas` nem na tela (RNF04, teste).
- [ ] A resposta mostra os autores dos arquivos citados (teste).
- [ ] Uma pergunta "quem trabalhou em X?" sobre um repositório ingerido tem resposta que bate com o `git log` (passo manual descrito na Verificação).
- [ ] Na abstenção, o sistema sugere quem trabalhou na área quando os resultados mais próximos têm autoria (RF14, teste).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Extração da autoria por arquivo e mapeamento para o handle
- [ ] Autoria nos metadados e na resposta
- [ ] Perguntas de autoria e sugestão na abstenção

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
