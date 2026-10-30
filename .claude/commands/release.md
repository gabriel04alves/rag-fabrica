---
description: Abre o PR de release da dev para a main, com versão e notas das specs finalizadas desde a última tag
argument-hint: "[vX.Y.Z]"
allowed-tools: Bash(git status:*), Bash(git branch:*), Bash(git log:*), Bash(git remote:*), Bash(git describe:*), Bash(git tag:*), Bash(ls:*)
disable-model-invocation: true
---

# /release

Versão pedida (vazio = sugerir): $ARGUMENTS

Siga `docs/processo/gitflow.md`, seção "Release".

## Contexto

- Branch atual: !`git branch --show-current`
- Mudanças locais: !`git status --short`
- Tags: !`git tag --list 'v*'`
- Remoto: !`git remote get-url origin`

## 1. Confira

- A árvore está limpa. Rode `git switch dev && git pull --ff-only` e `git fetch --tags origin`.
- Não há PR de release aberto (head `dev`, base `main`). Se houver, mostre-o e aponte `/merge`.
- `git log --oneline origin/main..origin/dev` não está vazio. Se estiver, não há o que lançar.
- Informe os PRs em rascunho abertos para a `dev`. Eles não entram na release e não a bloqueiam.

## 2. Defina a versão

- Última tag: `git describe --tags --abbrev=0 origin/main`. Sem tag, esta é a primeira release, `v0.1.0`.
- Sugira o minor + 1 (série 0.x até a defesa). A versão pedida no argumento tem prioridade.
- Confirme com `AskUserQuestion`: a sugerida ou outra.

## 3. Monte as notas

- **Specs da release:** compare `git ls-tree --name-only origin/dev docs/specs/finalizadas/ docs/specs/abandonadas/` com o mesmo comando na última tag. Na primeira release, entram todas. Para cada spec, liste SPEC-NNN, título, Status (Concluída ou Abandonada) e PR.
- **Outras mudanças:** `git log --merges --first-parent --format=%s origin/main..origin/dev`, para PRs sem spec, como roadmap e docs.

## 4. Pré-voo

Se existir `pyproject.toml`, rode `uv sync`, `uv run pytest` e `uv run lint-imports` na `dev`. Se algo falhar, pare e relate a saída real: a correção vira uma entrega `fix/` antes da release.

## 5. Abra o PR

Use `mcp__github__create_pull_request` com `head: dev`, `base: main` e o título `chore: release vX.Y.Z`. O corpo, em português, traz:

- as notas;
- o resultado do pré-voo;
- "Depois do merge, o `/merge` cria a tag vX.Y.Z e realinha a dev";
- a atribuição de PR padrão do Claude Code, no fim.

Se o MCP falhar, use `gh pr create --base main --head dev`.

## 6. Termine

Mostre a URL do PR. Próximo: revisar e rodar `/merge <número>` a partir da `dev`.
