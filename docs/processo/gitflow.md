# GitFlow

As branches de trabalho saem da `dev` e voltam a ela por PR; numa release, a `dev` vai para a `main` com uma tag. É o fluxo do `portfolio-pessoal`, com duas adições: tag em cada release e um caminho de hotfix. A decisão está no [ADR-0014](../adr/0014-fluxo-de-entrega-gitflow.md).

O passo a passo de cada entrega, com os commands, está em [`fluxo-de-entrega.md`](fluxo-de-entrega.md).

```mermaid
flowchart LR
    dev([dev]) -- "/plano" --> feat["feat/NNN-slug"]
    feat -- "PR · /merge" --> dev
    dev -- "/release · /merge" --> main([main])
    main -- "tag vX.Y.Z" --> tag{{tag}}
    main -- "realinha" --> dev
    main -- "/hotfix" --> hot["hotfix/NNN-slug"]
    hot -- "PR · /merge" --> main
```

## Branches

| Branch | Papel | Recebe | Vida |
| --- | --- | --- | --- |
| `main` | Versão entregue (orientador, banca) | PR da `dev` (release) e de `hotfix/*` | Permanente |
| `dev` | Integração | PR das branches de trabalho e o realinhamento com a `main` | Permanente |
| `<tipo>/NNN-slug` | Uma entrega, ligada à SPEC-NNN | Commits da entrega | Do `/plano` ao `/merge` |
| `docs/roadmap-AAAA-MM-DD` | Planejamento ou replanejamento do roadmap | Commits do roadmap | Do `/roadmap` ao `/merge` |
| `hotfix/NNN-slug` | Correção urgente da `main` | Commits da correção | Do `/hotfix` ao `/merge` |

- Os tipos são `feat`, `fix`, `docs`, `chore`, `refactor` e `test`. O campo Tipo da spec define o prefixo.
- O número NNN liga branch, spec e PR: `feat/001-fatia-vertical` corresponde a `docs/specs/*/001-fatia-vertical.md`.
- Ninguém commita direto na `main` nem na `dev`. A única exceção é o realinhamento da `dev` depois de uma release ou de um hotfix.
- Nunca use force-push em `main` ou `dev`.
- Cada entrega tem uma branch, que sai da `dev` atualizada (o hotfix sai da `main`). A branch é apagada, local e remota, no merge.

## Commits

- Conventional Commits em inglês: `tipo: resumo`, no imperativo, em minúsculas e sem ponto final. O escopo entre parênteses é opcional.
- Um commit por tarefa da spec, com código e teste juntos.
- Quando o agente commita, a mensagem termina com a atribuição padrão do Claude Code.
- Nada de segredo, e-mail ou dado pessoal em mensagem de commit (RNF04, RNF05).

```text
docs: plan SPEC-001 vertical slice
feat: add the responder use case
test: cover abstention below the threshold
docs: record SPEC-001 verification
docs: record SPEC-001 academic review
docs: close SPEC-001
```

## Pull requests

- O PR nasce em rascunho no `/plano`, para a entrega ficar visível no GitHub desde o plano. A base é a `dev`, ou a `main` num hotfix.
- O `/pr` marca o PR como pronto para revisão.
  - **Título:** em inglês, `tipo: resumo (SPEC-NNN)`.
  - **Corpo:** em português, pelo [template](../../.github/pull_request_template.md).
- O merge é feito só pelo `/merge`, com merge commit. Squash e rebase ficam de fora: perderiam os commits por tarefa, e o histórico fica igual ao do portfolio.
- Condições para o merge:
  - o PR está aberto e fora de rascunho;
  - não há conflito;
  - os checks estão verdes, quando houver CI;
  - nenhuma revisão pede mudança;
  - o head remoto é igual ao local.
- Ferramentas: o GitHub MCP, com o `gh` como alternativa. Apagar branch e criar tag é feito com o próprio git.

## Release

- **Quando:** ao fechar um marco do roadmap (por exemplo, o núcleo em 2026-10-25) ou quando houver uma versão para o orientador.
- **Versão:** semver com tag anotada `vX.Y.Z`. Até a defesa, a série é 0.x: minor por release, patch por hotfix. A `v1.0.0` é a versão defendida.
- **Passos:**
  1. `/release`: abre o PR da `dev` para a `main` (`chore: release vX.Y.Z`), com as specs finalizadas desde a última tag.
  2. Revisão do PR.
  3. `/merge`: faz o merge commit na `main`, cria a tag anotada nesse commit, publica a tag e realinha a `dev`.
- **Realinhar a `dev`:** `git push origin origin/main:dev`. O merge commit só existe na `main`; sem o realinhamento, a próxima release mostraria a `dev` divergente. O push é fast-forward. Se for recusado, a `dev` já tem commits novos, e basta fazer merge da `main` nela e dar push.
- **GitHub Release:** opcional, com `gh release create vX.Y.Z --notes-from-tag`. Sem o `gh`, a tag basta.

## Hotfix

- Serve só para defeito na versão da `main` que não pode esperar a próxima release. O resto vira uma entrega `fix/` normal.
- `/hotfix`: cria `hotfix/NNN-slug` a partir da `main`, uma spec curta direto em `ativas/` e um PR em rascunho para a `main`.
- Depois segue o ciclo de sempre: `/implementar` → `/verificar` → `/revisar` → `/pr` → `/merge`.
- No merge, o `/merge` cria a tag de patch e realinha a `dev`, quase sempre com merge da `main` na `dev`, porque a `dev` já andou. Em conflito no roadmap ou no `estado.md`, vale o conteúdo da `dev`, acrescido do que veio do hotfix.

## Configuração inicial

Feita uma vez, à mão.

1. `git init -b main` no diretório do projeto. O `.gitignore` já exclui o `.env`; confira com `git status` que nenhum segredo vai entrar.
2. Commit inicial e push para um repositório **privado** no GitHub, criado sem README, licença nem `.gitignore`: `git remote add origin <url>` e `git push -u origin main`.
3. Crie a `dev` a partir da `main`: `git switch -c dev && git push -u origin dev`.
4. Opcional: proteja `main` e `dev` no GitHub (exigir PR, bloquear force-push e, quando o CI existir, exigir os checks). Em repositório privado de conta pessoal, isso pede GitHub Pro.
5. Opcional: instale o `gh` (`sudo dnf install gh` e `gh auth login`) como alternativa ao GitHub MCP.
6. No Claude Code, dentro do diretório, rode `/roadmap`.

A branch padrão do GitHub continua sendo a `main`. Os commands sempre passam a base do PR explicitamente.
