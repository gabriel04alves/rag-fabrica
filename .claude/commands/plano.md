---
description: Abre uma entrega - cria a branch, move a spec para ativas/, detalha o plano, pede sua aprovação e abre o PR em rascunho
argument-hint: "[NNN]"
allowed-tools: Bash(git status:*), Bash(git branch:*), Bash(git log:*), Bash(git remote:*), Bash(ls:*)
disable-model-invocation: true
---

# /plano

Spec pedida (vazio = próxima elegível do roadmap): $ARGUMENTS

Siga o `AGENTS.md`, `docs/processo/fluxo-de-entrega.md` e `docs/processo/gitflow.md`.

## Contexto

- Branch atual: !`git branch --show-current`
- Mudanças locais: !`git status --short`
- Remoto: !`git remote get-url origin`
- Specs: !`ls docs/specs/backlog docs/specs/ativas docs/specs/finalizadas docs/specs/abandonadas`

## 1. Escolha a spec

- Se a branch atual já é `<tipo>/NNN-*` e a spec está em `ativas/`, retome do passo 3.
- Com NNN, use `docs/specs/backlog/NNN-*.md`.
- Sem NNN, use a primeira linha da tabela "Roadmap" de `docs/specs/README.md` que esteja em `backlog/`, com as dependências já em `finalizadas/` e sem pendência aberta em "Depende de".
- Pare e explique se:
  - a spec não está em `backlog/`;
  - uma dependência ainda não foi finalizada;
  - uma pendência aberta a bloqueia (aponte o item de `docs/memoria/pendencias.md`);
  - há mudanças locais.

## 2. Abra a entrega

1. `git switch dev && git pull --ff-only`.
2. `git switch -c <tipo>/NNN-slug`. O tipo vem do campo Tipo da spec; o slug, do nome do arquivo.
3. `git mv docs/specs/backlog/NNN-slug.md docs/specs/ativas/`.
4. Preencha o campo Branch e atualize o link e o status da linha no roadmap de `docs/specs/README.md`.

## 3. Detalhe o plano

Leia:

- o que o `AGENTS.md` manda ler (estado, pendências, spec);
- `docs/arquitetura/visao-geral.md`, os ADRs relacionados e `docs/memoria/aprendizados.md`;
- as specs finalizadas de que esta depende e o código existente nas áreas tocadas, para reaproveitar o que já existe.

Use as skills conforme a tabela do `AGENTS.md`: `tcc-rag-fabrica` sempre (requisitos, CBBs do KM e regras do trabalho), `python-patterns` para código, `rag-implementation` para chunking, recuperação, prompt ou abstenção, e `developing-with-streamlit` para a interface.

Preencha a spec:

- **Objetivo, Fora do escopo e Pronto quando:** ajuste se a leitura mostrar alguma lacuna e diga o que mudou.
- **Plano:** pacotes e módulos tocados, portas e adaptadores novos, tabelas e migrações, contratos do import-linter, como cada critério será verificado e os riscos. Diga que RF, que CBB e que métrica da avaliação cada parte serve.
- **Tarefas:** em ordem e pequenas. Cada tarefa vira um commit e, quando é código, tem teste.

Uma decisão de arquitetura, de stack ou uma dependência que muda a arquitetura vira um ADR Proposto (`docs/adr/template.md`, próximo número, índice) e uma linha em `pendencias.md`. Pare e pergunte. Para dependência nova sem impacto na arquitetura, diga no Plano por que ela entra.

## 4. Peça aprovação

Mostre um resumo: objetivo, fora do escopo, critérios, plano, tarefas, riscos e ADRs propostos. Pergunte com `AskUserQuestion`: Aprovar / Ajustar / Parar aqui.

- **Ajustar:** aplique as mudanças e pergunte de novo.
- **Aprovar:** Status `Aprovada (AAAA-MM-DD)`, com a data de hoje, e a linha do roadmap atualizada.
- **Parar aqui:** Status `Rascunho`.

## 5. Registre

1. Em `docs/memoria/estado.md`, atualize "Agora" (SPEC-NNN, branch, status) e "Próximo passo". Se houver tag (`git tag --list 'v*'`) que ainda não está no Histórico, registre-a.
2. Commit `docs: plan SPEC-NNN <título curto em inglês>`, com a atribuição padrão do Claude Code.
3. Se aprovada:
   1. `git push -u origin <branch>`.
   2. Abra o PR em rascunho com `mcp__github__create_pull_request`: owner e repo do remoto `origin`, `base: dev`, `draft: true`, título `<tipo>: <resumo em inglês> (SPEC-NNN)`. O corpo, em português, traz o link da spec, o objetivo e "Em andamento: PR em rascunho até o `/pr`", e termina com a atribuição de PR padrão do Claude Code.
   3. Se o MCP falhar, use `gh pr create --draft --base dev`. Se nenhum dos dois funcionar, peça ao humano para abrir o PR à mão e siga.
4. Se parou: não faça push. Diga que rodar `/plano` de novo nesta branch retoma o trabalho.

## 6. Termine

Mostre o link do PR. Próximo: `/implementar`.
