# ADR-0014: Entregar por commands, com GitFlow e status da spec por pasta

- **Status:** Proposto
- **Data:** 2026-10-14
- **Requisitos:** todos
- **Origem:** conversa de 2026-10-14 sobre o fluxo de trabalho; complementa o [ADR-0013](0013-desenvolvimento-sdd-com-claude-code.md)

## Contexto

O SDD (ADR-0013) define que cada entrega tem uma spec aprovada, mas não diz como a entrega anda do plano ao merge. Sem um caminho fixo, cada sessão reinventa os passos, o status da entrega existe só num campo dentro da spec, e a conferência com a tese depende de lembrar de fazê-la. O autor já usa um GitFlow simplificado no `portfolio-pessoal`: branch de trabalho, depois `dev`, depois `main`, por PR.

## Decisão

Toda entrega segue os commands de `.claude/commands/`, disparados só pelo humano: `/roadmap`, `/plano`, `/implementar`, `/verificar`, `/revisar`, `/pr` e `/merge`, mais `/release` e `/hotfix`.

- **Git:** o GitFlow do portfolio, com tag semver em cada release e hotfix a partir da `main`, descrito em [`processo/gitflow.md`](../processo/gitflow.md). Merge sempre com merge commit. Commits e títulos de PR em inglês (Conventional Commits); corpo do PR em português.
- **Status por pasta:** a spec vive em `docs/specs/backlog/`, `ativas/` ou `finalizadas/`, e muda de pasta com `git mv`, pelos commands. O roadmap é a tabela de `docs/specs/README.md`.
- **Revisão acadêmica:** antes do PR, o `/revisar` usa a skill `tcc-rag-fabrica` para conferir a entrega contra a tese e pondera os pontos com o humano.
- **GitHub:** GitHub MCP para PRs, com o `gh` CLI como alternativa.

## Alternativas consideradas

- **GitFlow clássico (`develop`, `release/*`, `hotfix/*`):** a cerimônia de branch de release não se paga num projeto de uma pessoa com prazo curto.
- **Status só no campo da spec:** não mostra à primeira vista o que está ativo e o que terminou, e é o que já existia.
- **Revisão acadêmica só no fim do TCC:** encontraria tarde demais funcionalidade sem CBB ou sem métrica, quando não há prazo para corrigir.

## Consequências

- Cada entrega deixa rastro completo: spec com plano, verificação e revisão acadêmica, commits por tarefa e um PR.
- Na `dev`, as entregas ativas não aparecem em `ativas/`, porque vivem na branch; o que está em andamento se vê pelos PRs em rascunho.
- O índice do roadmap pode conflitar quando duas entregas correm juntas ou num hotfix; a regra é manter as duas linhas.
- A regra 9 da skill `tcc-rag-fabrica` pede mensagens de commit em português; este ADR fixa o inglês. Ao aceitar o ADR, a skill precisa ser ajustada.
- Verificação: o `/pr` recusa uma spec sem Verificação ou sem Revisão acadêmica, e o `/merge` recusa um PR com check vermelho ou pedido de mudança.
