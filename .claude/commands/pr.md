---
description: Encerra a entrega da branch atual e deixa o PR pronto para revisão (para a dev, ou a main num hotfix)
argument-hint: "[nota para o corpo do PR, opcional]"
allowed-tools: Bash(git status:*), Bash(git branch:*), Bash(git log:*), Bash(git diff:*), Bash(git remote:*), Bash(ls:*)
disable-model-invocation: true
---

# /pr

Nota do humano para o corpo do PR: $ARGUMENTS

Siga o `AGENTS.md`, `docs/processo/fluxo-de-entrega.md` e `docs/processo/gitflow.md`.

## Contexto

- Branch atual: !`git branch --show-current`
- Mudanças locais: !`git status --short`
- Remoto: !`git remote get-url origin`
- Specs: !`ls docs/specs/ativas docs/specs/finalizadas`

## 1. Confira

- A branch não é `main` nem `dev`, e a árvore está limpa.
- A base é a `main` se a branch é `hotfix/*`; nos outros casos, é a `dev`.
- **Branch de spec** (`*/NNN-*`, com a spec em `ativas/`, ou em `finalizadas/` quando o `/pr` é rodado de novo):
  - todos os critérios de "Pronto quando" estão marcados e a seção "Verificação" está preenchida;
  - a seção "Revisão acadêmica" está preenchida e não tem ajuste pendente (tarefa desmarcada);
  - depois do commit verificado e do commit revisado, só mudou o que está em `docs/` (`git diff --name-only <hash>..HEAD` para cada um). Se mudou código, pare: rode `/verificar` e `/revisar` de novo.
  - Se faltar algo, pare e diga qual command rodar.
- **Branch sem spec** (por exemplo, `docs/roadmap-*`): siga direto para o passo 3.

## 2. Encerre a spec (branch de spec ainda em `ativas/`)

1. Mude o Status para `Concluída (AAAA-MM-DD)`, mova a spec com `git mv` para `docs/specs/finalizadas/` e atualize o link e o status da linha no roadmap.
2. Em `docs/memoria/estado.md`, atualize "Agora", "Próximo passo" e o Histórico (linha "SPEC-NNN concluída").
3. Se a arquitetura mudou no código, atualize `docs/arquitetura/visao-geral.md`. Se os comandos de rodar ou testar mudaram, atualize a seção "Comandos" do `AGENTS.md` e "Como rodar" do `README.md`.
4. Faça o commit `docs: close SPEC-NNN`, com a atribuição padrão do Claude Code.

## 3. Publique

1. `git push -u origin <branch>`.
2. Procure o PR aberto da branch com `mcp__github__list_pull_requests` (`head: <owner>:<branch>`, `state: open`).
3. Monte o PR:
   - **Título:** `<tipo>: <resumo em inglês> (SPEC-NNN)`; sem spec, só `<tipo>: <resumo>`.
   - **Corpo:** em português, seguindo `.github/pull_request_template.md`:
     - o que mudou, por tarefa;
     - o link da spec;
     - cada critério com a evidência da Verificação;
     - o resumo da Revisão acadêmica (CBBs, objetivo, pontos e decisões);
     - desvios e sugestões;
     - o checklist marcado com o que foi feito;
     - a nota do humano, se houver.
     - Termine com a atribuição de PR padrão do Claude Code.
4. Se o PR existe, use `mcp__github__update_pull_request` com o título, o corpo e `draft: false`. Se não existe, use `mcp__github__create_pull_request` com `draft: false`.
5. Se o MCP falhar, use `gh pr edit` mais `gh pr ready`, ou `gh pr create`.

## 4. Termine

Mostre a URL do PR. Próximo: a revisão no GitHub, por você ou pelo orientador, e depois `/merge`. Se a revisão pedir mudança, rode `/implementar`.
