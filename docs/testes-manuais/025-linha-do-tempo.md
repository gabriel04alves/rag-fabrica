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

## Resultado (2026-10-25): parou no risco da busca

**Coleta.** `rag-worker ingerir`, sem `--reprocessar`, em 3 min 20 s. SHA `d388e5a`, 362 chunks (349 textos embeddados), `fonte linha-do-tempo: 1 ativos`. A camada bruta ganhou as datas: 5 de 8 issues com `closedAt`, 24 de 26 PRs com `mergedAt`.

**Linha do tempo.** Um chunk, `linha-do-tempo/2024-03/2025-11`, com 31 linhas e 1.884 caracteres. O `git log --remotes --no-merges --format=%as` do clone vai de 2024-03-25 a 2025-11-22: o primeiro e o último mês batem.

**Pergunta (consulta 54).** "Qual o histórico do projeto?": resposta em ordem cronológica, por mês, com data no rótulo de todas as fontes ("PR #10, 2024-05-21"). Mas começa em 2024-05, não em 2024-03, e **não cita a linha do tempo**: ela não entrou nos 8 trechos.

**Posição da linha do tempo na busca** (EmbeddingGemma 2, sem gerar):

| Pergunta | Posição | Distância | Distância do 8º |
| --- | --- | --- | --- |
| Qual o histórico do projeto? | 9º | 0,278 | 0,277 |
| Como foi o desenvolvimento do projeto ao longo do tempo? | 3º | 0,267 | 0,294 |
| O que mudou no projeto ao longo do tempo? | 6º | 0,273 | 0,276 |
| Mostre a linha do tempo do projeto | 1º | 0,229 | 0,299 |

Pelos Riscos da spec, o passo parou e a decisão voltou ao humano. **Decisão (2026-10-25): a limitação fica registrada**, sem contexto fixo. O passo 3 passa a usar "Como foi o desenvolvimento do projeto ao longo do tempo?" (tarefa 9 da spec); repetir "Qual o histórico do projeto?" depois da busca híbrida (SPEC-020). O link do período e a data ao reabrir a conversa ainda não foram conferidos no navegador.
