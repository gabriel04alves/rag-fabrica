# SPEC-038: mapa do repositório

Passos manuais da [SPEC-038](../specs/finalizadas/038-mapa-repositorio.md), no `fabricadesoftware-ifc/fabricaTransparencia`. As perguntas vão pelo mesmo `responder` do app, com histórico vazio e o usuário local (RF19), por um script fora do repositório que chama `montar_app(...).responder`.

## Antes de reprocessar

- **Data:** 2026-10-22
- **Índice:** SHA `d388e5a`, anterior à SPEC-038: 166 chunks A1, 9 A2, 155 A3 e 30 A5, sem mapa.

| Consulta | Pergunta | Abstenção | Fontes citadas |
| --- | --- | --- | --- |
| 41 | Por que a leitura dos arquivos de dados passou de ISO-8859-1 para UTF-8? | Não | commit 801139c (A3) |
| 42 | Por que o filtro de estado foi removido das opções de filtro? | Não | issue #25 (A3) |
| 43 | Por que o ano padrão do painel mudou para 2025? | Não | commit a7dbd1e (A3), PR #32 (A3) |

## Reprocessamento

`uv run rag-worker ingerir fabricadesoftware-ifc/fabricaTransparencia --reprocessar`, em 2026-10-22, sem rede para o GitHub. Mesmo SHA `d388e5a`, 361 chunks (348 textos embeddados), `fonte mapa: 1 ativos`. A1 passou de 166 para 167 chunks; os 75 arquivos A1 não mudaram. O mapa real tem 24 linhas e 595 caracteres, um chunk só.

## Diagrama do projeto: falhou

| Consulta | Pergunta | Abstenção | Mapa entre os 8 trechos | Fontes citadas |
| --- | --- | --- | --- | --- |
| 44 | Desenhe um diagrama do projeto para mim | Não | Não: 20º lugar, distância 0,367; o 8º tem 0,356 | `package.json` (ramo `feature/new-version`), issue #1, autoria de `server/charts/`, commit a74ee89, PR #10 |

A resposta trouxe um diagrama, mas da versão em Vue do ramo `feature/new-version`, não da estrutura em Streamlit do ramo padrão que o mapa descreve.

O mapa é recuperado quando a pergunta fala de estrutura: em 1º lugar em "Qual é a estrutura de pastas do projeto?" (0,234) e em "Como o projeto está organizado?" (0,274). A pergunta do critério não traz nenhum termo de estrutura, e PRs e issues ficam mais perto dela.

Uma frase descritiva no início do mapa não muda isso. Medida sem gravar no índice, a distância à pergunta do diagrama ficou entre 0,364 e 0,369, contra 0,367 do texto atual.

## Depois de reprocessar: as três perguntas de "por quê"

| Consulta | Pergunta | Trechos recuperados | Resposta |
| --- | --- | --- | --- |
| 45 | ISO-8859-1 para UTF-8 | Os mesmos 8 da consulta 41, na mesma ordem | Abstenção pelo modelo: com os mesmos trechos, o gerador julgou o commit 801139c insuficiente |
| 47 | Filtro de estado | Os mesmos 8 da consulta 42, na mesma ordem | Sem resposta: 503 `UNAVAILABLE` do Gemini (alta demanda) em duas tentativas |
| — | Ano padrão 2025 | Os mesmos 8 da consulta 43, na mesma ordem (busca feita sem gerar) | Não gerada, pelo mesmo 503 |

A recuperação das três não mudou: o mapa não entrou no top-8 de nenhuma delas. A diferença na consulta 45 vem da geração com os mesmos trechos, não do índice.

## Depois do replanejamento: mapa no contexto e diagrama sem gatilho

- **Data:** 2026-10-24
- **Código:** `fa01711` (o mapa vai para o contexto de toda resposta com evidência; a regra do diagrama está nas `INSTRUCOES`, sem `pede_diagrama`). Mesmo índice do reprocessamento.

| Consulta | Pergunta | Abstenção | Diagrama | Fontes citadas | Resultado |
| --- | --- | --- | --- | --- | --- |
| 48 | Desenhe um diagrama do projeto para mim | Não | Sim, `flowchart` da estrutura em Streamlit do ramo padrão | mapa do repositório, `package.json` (ramo `feature/new-version`) | Passou |
| 49 | Por que o filtro de estado foi removido das opções de filtro? | Não | Não | issue #25, PR #26, commit ee50533 (A3) | Passou: a issue #25 da consulta 42 continua citada |
| 50 | Por que o ano padrão do painel mudou para 2025? | Não | Não | commit a7dbd1e, PR #32 (A3) | Passou: as mesmas fontes da consulta 43 |
| 51 | Por que a leitura dos arquivos de dados passou de ISO-8859-1 para UTF-8? | Não | Não | commit 801139c (A3) | Passou: a mesma fonte da consulta 41, e diz que falta a justificativa |
| 52 | Quem escreveu o login? | Sim, pelo modelo | Não | — | Controle: com o mapa no contexto, a pergunta sem evidência ainda abstém, com sugestão de autores |

O diagrama agora descreve a versão do ramo padrão (`core/`, `pages/`, `components/`, `assets/`), que a consulta 44 não alcançou. Nas perguntas de "por quê", o modelo não desenhou.
