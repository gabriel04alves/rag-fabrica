---
description: Roda os testes e a verificação de cada critério de Pronto quando da spec da branch atual e registra a evidência
allowed-tools: Bash(git status:*), Bash(git branch:*), Bash(git log:*), Bash(git rev-parse:*), Bash(ls:*)
disable-model-invocation: true
---

# /verificar

Siga o `AGENTS.md` ("Pronto é verificado") e `docs/processo/fluxo-de-entrega.md`.

## Contexto

- Branch atual: !`git branch --show-current`
- Mudanças locais: !`git status --short`
- HEAD: !`git rev-parse --short HEAD`
- Specs ativas: !`ls docs/specs/ativas`

## 1. Confira

- A branch corresponde a uma spec em `docs/specs/ativas/`.
- Se houver tarefas desmarcadas, liste-as e pergunte se a verificação segue mesmo assim. O normal é voltar ao `/implementar`.
- A árvore precisa estar limpa, porque a verificação vale para um commit. Se não estiver, pare.

## 2. Rode

Anote o hash do HEAD verificado.

1. Se existir `pyproject.toml`, rode `uv sync`, `uv run pytest` e `uv run lint-imports`.
2. Verifique cada critério de "Pronto quando" pelo método descrito nele:
   - **comando ou teste:** rode;
   - **app rodando:** suba o app (`docker compose up` ou o comando do `AGENTS.md`) e confira;
   - **passo manual:** descreva os passos ao humano e pergunte o resultado com `AskUserQuestion` (passou / falhou, com nota).
3. Não corrija nada aqui, nem código nem teste. Correção é trabalho do `/implementar`.

## 3. Registre

- Marque `[x]` só nos critérios que passaram nesta rodada. Desmarque os que falharam, mesmo que tenham passado antes.
- Substitua o conteúdo da seção "Verificação" da spec por:
  - data e commit verificado;
  - a tabela Critério | Como | Resultado;
  - um trecho curto da saída real (fim do pytest, resultado do lint-imports), sem segredos.
- Faça o commit `docs: record SPEC-NNN verification`, com a atribuição padrão do Claude Code, e dê `git push`.

## 4. Termine

- **Tudo passou:** próximo `/revisar`.
- **Algo falhou:** mostre o critério e a saída real. Próximo: `/implementar` com a correção, e depois `/verificar` de novo.
