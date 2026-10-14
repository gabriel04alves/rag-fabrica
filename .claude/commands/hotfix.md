---
description: Abre uma correção urgente da main - branch hotfix/, spec curta em ativas/ e PR em rascunho para a main
argument-hint: "<descrição do defeito>"
allowed-tools: Bash(git status:*), Bash(git branch:*), Bash(git log:*), Bash(git remote:*), Bash(git tag:*), Bash(ls:*)
disable-model-invocation: true
---

# /hotfix

Defeito (se vazio, pergunte ao humano): $ARGUMENTS

Siga o `AGENTS.md`, `docs/processo/fluxo-de-entrega.md` e `docs/processo/gitflow.md`, seção "Hotfix".

## Contexto

- Branch atual: !`git branch --show-current`
- Mudanças locais: !`git status --short`
- Tags: !`git tag --list 'v*'`
- Remoto: !`git remote get-url origin`

## 1. Confira

- A árvore está limpa.
- Hotfix é só para defeito na versão da `main` que não pode esperar a próxima release. Se puder esperar, sugira tratar como entrega `fix/` normal, com `/roadmap <ajuste>`, e pergunte.
- Rode `git switch main && git pull --ff-only` e `git fetch origin`.

## 2. Reproduza

A partir da `main`, entenda o defeito: arquivos envolvidos, comportamento esperado e como reproduzir. Se não conseguir reproduzir, pare e relate.

## 3. Abra

1. **Número:** o maior NNN existente + 1, olhando as specs da `main`, as da `origin/dev` (`git ls-tree -r --name-only origin/dev docs/specs`) e as branches remotas `*/NNN-*`.
2. `git switch -c hotfix/NNN-slug`.
3. Crie `docs/specs/ativas/NNN-slug.md` a partir do template:
   - Status `Rascunho`, Tipo `fix`, Marco `Hotfix` e Branch;
   - **Objetivo:** o defeito e o efeito da correção;
   - **Fora do escopo:** tudo o que não é o defeito;
   - **Pronto quando:** um teste que reproduz o defeito falha antes da correção e passa depois, mais testes e `lint-imports`;
   - **Plano e Tarefas:** a primeira tarefa é o teste que reproduz o defeito.
4. Acrescente a linha da spec no roadmap de `docs/specs/README.md`.

## 4. Peça aprovação

Mostre o resumo e pergunte com `AskUserQuestion`: Aprovar / Ajustar / Parar aqui. Se aprovar, mude o Status para `Aprovada (AAAA-MM-DD)`.

## 5. Registre

1. Em `docs/memoria/estado.md`, coloque o hotfix SPEC-NNN em "Agora".
2. Faça o commit `docs: plan hotfix SPEC-NNN <resumo em inglês>`, com a atribuição padrão do Claude Code.
3. Se aprovada: `git push -u origin <branch>` e PR em rascunho com `base: main` (`mcp__github__create_pull_request` com `draft: true`; se falhar, `gh pr create --draft --base main`).

## 6. Termine

Próximo: `/implementar` → `/verificar` → `/revisar` → `/pr` → `/merge`. O `/merge` cria a tag de patch e realinha a `dev`.
