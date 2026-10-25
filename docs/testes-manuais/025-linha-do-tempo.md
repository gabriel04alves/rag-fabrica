# SPEC-025: linha do tempo e perguntas de histórico

Passo manual da [SPEC-025](../specs/ativas/025-linha-do-tempo.md), no `fabricadesoftware-ifc/fabricaTransparencia`.

## Passos

1. Coletar de novo, sem `--reprocessar`, para a camada bruta ganhar `closedAt` e `mergedAt`: `uv run rag-worker ingerir fabricadesoftware-ifc/fabricaTransparencia`. Anotar o SHA, os chunks por classe e `fonte linha-do-tempo: N ativos`.
2. No clone da camada bruta, o primeiro e o último mês com commits: `git log --remotes --no-merges --format=%as | sort | sed -n '1p;$p'`.
3. No chat, com o projeto do `fabricaTransparencia`: "Qual o histórico do projeto?".

## O que conferir

- A resposta resume em ordem cronológica, do primeiro ao último mês do passo 2.
- A resposta cita a linha do tempo, com o rótulo "linha do tempo, AAAA-MM a AAAA-MM".
- O link da citação abre a página de commits do período (`/commits/<sha>?since=…&until=…`) e o GitHub respeita o filtro. Se não respeitar, registrar em `aprendizados.md` e trocar pelo histórico no SHA (Riscos da spec).
- As fontes de issue, PR e commit mostram a data no rótulo, e a data continua ao reabrir a conversa.
- Se a busca não trouxer a linha do tempo, parar e levar ao humano: contexto fixo como o mapa, ou a limitação registrada (Riscos da spec).

## Resultado

Preenchido na tarefa 8.
