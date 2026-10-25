# SPEC-025: linha do tempo e perguntas de histórico

Passo manual da [SPEC-025](../specs/finalizadas/025-linha-do-tempo.md), no `fabricadesoftware-ifc/fabricaTransparencia`.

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

## Resultado (2026-10-25, segunda rodada): passou com a pergunta mais longa

App local em `RAG_LOGIN=local` (só no processo), mesmo índice (SHA `d388e5a`). Pergunta: "Como foi o desenvolvimento do projeto ao longo do tempo?" (consulta 55).

- **Cobertura:** a resposta vai de março de 2024 a novembro de 2025, em ordem cronológica, por período. O primeiro e o último mês batem com o `git log` (2024-03-25 e 2025-11-22).
- **Contagem:** as contagens mensais citadas (3, 14, 37, 20, 7, 6, 3, 1, 10 em 2024; 5 e 10 em 2025) são as do `git log --remotes --no-merges` por mês.
- **Citação:** a fonte [1] é a linha do tempo, com o rótulo "linha do tempo, 2024-03 a 2025-11". As outras fontes (issue, commit e PRs) mostram a data no rótulo.
- **Link:** `.../commits/d388e5a…?since=2024-03-01&until=2025-11-30`. O GitHub respeita o filtro: com `since=2024-09-01&until=2024-10-31` a página lista só dois commits (2024-10-31 e 2024-09-08). O seletor de datas da página continua dizendo "All time"; é só o rótulo.
- **Data ao reabrir:** a conversa reaberta pela barra lateral mostra as mesmas oito fontes com data.
- **Custo:** a geração demorou cerca de 5 minutos, provavelmente espera por cota do Gemini; a busca em si foi rápida.

A formulação curta "Qual o histórico do projeto?" segue com a limitação da primeira rodada.

## Primeira rodada

Pelos Riscos da spec, o passo parou e a decisão voltou ao humano. **Decisão (2026-10-25): a limitação fica registrada**, sem contexto fixo. O passo 3 passa a usar "Como foi o desenvolvimento do projeto ao longo do tempo?" (tarefa 9 da spec); repetir "Qual o histórico do projeto?" depois da busca híbrida (SPEC-020). O link do período e a data ao reabrir a conversa ainda não foram conferidos no navegador.
