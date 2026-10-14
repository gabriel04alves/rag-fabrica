---
description: Implementa as tarefas da spec aprovada da branch atual, com um commit por tarefa
argument-hint: "[instrução extra, opcional]"
allowed-tools: Bash(git status:*), Bash(git branch:*), Bash(git log:*), Bash(git remote:*), Bash(ls:*)
disable-model-invocation: true
---

# /implementar

Instrução extra do humano: $ARGUMENTS

Siga o `AGENTS.md` (regras de arquitetura e regras fixas do RAG), `docs/processo/fluxo-de-entrega.md` e `docs/processo/gitflow.md`.

## Contexto

- Branch atual: !`git branch --show-current`
- Mudanças locais: !`git status --short`
- Últimos commits: !`git log --oneline -8`
- Specs ativas: !`ls docs/specs/ativas`

## 1. Confira

- A branch atual é `<tipo>/NNN-*` ou `hotfix/NNN-*`, e a spec é `docs/specs/ativas/NNN-*.md`.
- **Pedido de mudança na revisão:** se a spec já está em `finalizadas/` e o PR tem pedido de mudança (`mcp__github__pull_request_read` com `get_reviews` e `get_review_comments`), reabra a entrega:
  1. devolva a spec para `ativas/` com `git mv` e mude o Status para `Em andamento`;
  2. acrescente as mudanças pedidas como tarefas novas no fim de "Tarefas";
  3. desmarque os critérios afetados e atualize a linha do roadmap;
  4. faça o commit `docs: reopen SPEC-NNN for review changes`.
- O Status precisa ser `Aprovada` ou `Em andamento`. Se for `Rascunho`, pare e diga para rodar `/plano`.
- Se houver mudanças locais de uma sessão anterior, mostre-as e pergunte se continuam.

## 2. Comece (só na primeira vez)

Mude o Status para `Em andamento` e preencha o campo PR com o número do PR em rascunho (procure-o pelo head da branch). Atualize a linha do roadmap e faça o commit `docs: start SPEC-NNN`.

## 3. Implemente

Antes, leia a spec inteira e `docs/memoria/aprendizados.md`. Use as skills conforme a tabela do `AGENTS.md` (`python-patterns`, `rag-implementation`, `developing-with-streamlit`). Consulte a `tcc-rag-fabrica` quando uma escolha tocar as regras do trabalho, como RAG e não agente, a taxonomia ou a reprodutibilidade.

Para cada tarefa desmarcada, em ordem:

1. Quando a tarefa é código, escreva o teste antes e veja-o falhar.
2. Implemente o mínimo que a tarefa pede, dentro do Plano.
3. Rode os testes afetados e, se já houver contrato, `uv run lint-imports`.
4. Marque a tarefa com `[x]` e faça um commit com código, teste e marcação juntos: Conventional Commits em inglês, com a atribuição padrão do Claude Code.

Regras:

- O que está em "Fora do escopo" não se implementa: vira sugestão em "Desvios e notas".
- Toda mudança de plano vai para "Desvios e notas", com o quê e o porquê.
- Uma decisão de arquitetura, de stack ou uma dependência que muda a arquitetura vira ADR Proposto e uma linha em `pendencias.md`. Pare e pergunte.
- Dependência nova só entra com o motivo explicado.
- Uma armadilha de biblioteca, API ou ambiente vai para `docs/memoria/aprendizados.md`; um termo novo, para `docs/memoria/glossario.md`.
- Nenhum segredo vai para código, teste, log ou commit. O `.env` só é lido pelo módulo de composição.
- Se um teste não passar depois de tentativas razoáveis, pare e relate a saída real. Não marque a tarefa.

## 4. Feche a sessão

Quando todas as tarefas estiverem feitas, ou ao parar:

1. Em `docs/memoria/estado.md`, atualize "Agora" (SPEC-NNN e a tarefa atual, ou "tarefas concluídas") e "Próximo passo".
2. Faça o commit `docs: update the status of SPEC-NNN`.
3. `git push`, que atualiza o PR em rascunho.

Próximo: `/verificar` se todas as tarefas estão feitas; senão, `/implementar` de novo para continuar.
