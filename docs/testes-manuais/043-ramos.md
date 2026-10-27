# SPEC-043: ramos principais e em andamento

Passo manual da [SPEC-043](../specs/finalizadas/043-ramos-principais-e-em-andamento.md) (ADR-0027). A regra só vale nas collections refeitas depois da mudança: antes de tudo, reindexar.

## Preparação

1. `uv run rag-worker ingerir fabricadesoftware-ifc/fabricaTransparencia --estimar` e `uv run rag-worker ingerir fabricadesoftware-ifc/FabricaAD_backend --estimar`: anotar "ramos no índice" e quantos textos a regra poupa.
2. `uv run rag-worker reindexar`, ou o mesmo no Compose. Anotar a duração.
3. Admin › Repositórios: no último job de cada repositório, conferir `ramos_entraram`, `ramos_sairam` e `ramos_fora_do_indice`. O `FabricaAD_backend` (56 ramos) está só na camada bruta: para vê-lo na página, ingerir antes (`rag-worker ingerir fabricadesoftware-ifc/FabricaAD_backend --reprocessar`).
4. Conversa nova com o projeto do `fabricaTransparencia`, nos dois modos (`MODO_MULTIAGENTE=off` e `on`), com o modo desenvolvedor ligado.

## Perguntas

| # | Pergunta | O que conferir |
| --- | --- | --- |
| 1 | "O que tem no ramo feature/new-version?" | Abre com "O ramo feature/new-version existe em fabricadesoftware-ifc/fabricaTransparencia, mas não está no índice"; evento "Ramo" com `fora_do_indice` (o ramo é o em andamento mais antigo, 2024-09-01) |
| 2 | "O que tem no ramo FEAT-27?" | Fontes com o rótulo "(ramo FEAT-27, em andamento)" e, no fim, a nota "Parte desta resposta vem de ramos em andamento (FEAT-27)" |
| 3 | "O que já tem desenvolvido na dev do repo?" | Só arquivos, commits e PRs do `dev`; nenhum commit de outro ramo no contexto (modo desenvolvedor) |
| 4 | Admin › Repositórios › `fabricaTransparencia` | Expansor "Ramos (8, 7 no índice)", com as colunas "Classe" e "No índice" |

## No banco

`SELECT id, modo, abstencao, ramo, ramo_situacao FROM consultas ORDER BY id DESC LIMIT 6;`

`SELECT nome, classe, no_indice FROM repositorios_ramos r JOIN repositorios p ON p.id = r.repositorio_id WHERE p.nome = 'FabricaAD_backend';`

## Resultado

2026-10-26: as estimativas e a reindexação foram feitas (ver a Verificação da spec). As perguntas no app ficaram para depois, por decisão do humano.
