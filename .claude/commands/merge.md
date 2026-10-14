---
description: Faz o merge do PR da branch atual (ou do número dado) com merge commit, limpa a branch e, na main, cria a tag e realinha a dev
argument-hint: "[número do PR]"
allowed-tools: Bash(git status:*), Bash(git branch:*), Bash(git log:*), Bash(git remote:*), Bash(git rev-parse:*), Bash(ls:*)
disable-model-invocation: true
---

# /merge

PR pedido (vazio = o PR da branch atual): $ARGUMENTS

Rodar este command é a autorização do humano para o merge. Siga `docs/processo/gitflow.md`.

## Contexto

- Branch atual: !`git branch --show-current`
- Mudanças locais: !`git status --short`
- HEAD: !`git rev-parse HEAD`
- Remoto: !`git remote get-url origin`

## 1. Ache o PR

- Com número, use esse PR.
- Sem número: o PR aberto cujo head é a branch atual. Na `dev`, o PR de release aberto (head `dev`, base `main`).
- Se o PR já foi mergeado (pela interface do GitHub, por exemplo), pule para o passo 4.

## 2. Confira

Pare e relate se algo falhar:

- **Estado:** o PR está aberto e fora de rascunho.
- **Base:** branch de trabalho vai para a `dev`; `hotfix/*` vai para a `main`; `dev` só vai para a `main` numa release.
- **Conflito:** sem conflito (`mcp__github__pull_request_read`, método `get`). Se `mergeable_state` não for `clean`, mostre o motivo.
- **Checks:** todos verdes (`get_check_runs` e `get_status`). Sem nenhum check, anote "sem CI configurado" e siga. Com check pendente, pare e peça para rodar `/merge` de novo depois.
- **Revisões:** nenhuma pedindo mudança (`get_reviews`). Se houver conversa não resolvida (`get_review_comments`), mostre e pergunte.
- **Head:** o head do PR é igual ao HEAD local, e não há commit local sem push.
- **Spec:** numa branch de spec, a spec está em `finalizadas/` com Status `Concluída`. Senão, rode `/pr`.

## 3. Faça o merge

Use `mcp__github__merge_pull_request` com `merge_method: merge` e `expectedHeadSha` igual ao head conferido. Se o MCP falhar, use `gh pr merge <N> --merge --match-head-commit <sha>`. Nunca use squash nem rebase.

## 4. Limpe e sincronize

Nunca apague a `dev` nem a `main`: numa release, o head é a `dev`, e só a parte "Base `main`" se aplica.

**Branch de trabalho** (feature, docs ou hotfix):

1. `git switch <base> && git pull --ff-only`.
2. `git branch -d <branch>`.
3. `git push origin --delete <branch>` (ignore o erro se a branch remota já foi apagada).
4. `git fetch --prune`.

**Base `main`** (release ou hotfix):

1. `git switch main && git pull --ff-only`.
2. Defina a versão. Na release, é a do título do PR. No hotfix, é a última tag (`git describe --tags --abbrev=0`) com o patch + 1.
3. Crie a tag no merge commit com `git tag -a vX.Y.Z -m "<resumo>"` e publique com `git push origin vX.Y.Z`. Se o `gh` existir, crie o GitHub Release com `gh release create vX.Y.Z --notes-from-tag`.
4. Realinhe a `dev` com `git push origin origin/main:dev`, um fast-forward.
   - Se o push for recusado, a `dev` já andou. Rode `git switch dev && git pull --ff-only && git merge --no-ff origin/main -m "chore: merge main into dev after vX.Y.Z"` e depois `git push origin dev`.
   - Em conflito nos docs (roadmap, `estado.md`), mantenha o conteúdo da `dev` e acrescente o que veio do hotfix.
   - Esta é a única escrita direta permitida na `dev`.
5. `git switch dev && git pull --ff-only`.

## 5. Termine

Diga o que foi mergeado e a tag, se houver. Próximo:

- a próxima spec elegível do roadmap, com `/plano NNN`;
- se todas as specs de um marco estão em `finalizadas/` e não houve release desde então, sugira `/release`.
