# SPEC-043: ramos principais e em andamento

Passo manual da [SPEC-043](../specs/ativas/043-ramos-principais-e-em-andamento.md) (ADR-0027). A regra só vale nas collections refeitas depois da mudança: antes de tudo, reindexar.

## Preparação

1. `uv run rag-worker ingerir fabricadesoftware-ifc/fabricaTransparencia --estimar` e `uv run rag-worker ingerir fabricadesoftware-ifc/FabricaAD_backend --estimar`: anotar "ramos no índice" e quantos textos a regra poupa.
2. `uv run rag-worker reindexar`, ou o mesmo no Compose. Anotar a duração.
3. Admin › Repositórios: no `FabricaAD_backend` (56 ramos), conferir o título "Ramos (56, N no índice)", as colunas "Classe" e "No índice" e, no último job, `ramos_entraram` e `ramos_sairam`.
4. Conversa nova com o projeto do `fabricaTransparencia`, nos dois modos (`MODO_MULTIAGENTE=off` e `on`), com o modo desenvolvedor ligado.

## Perguntas

| # | Pergunta | O que conferir |
| --- | --- | --- |
| 1 | "O que tem no ramo feature/new-version?" | Arquivos do ramo, com o rótulo "(ramo feature/new-version, em andamento)" e a nota fixa no fim da resposta |
| 2 | "Como subir o projeto com docker compose?" | Sem ramo nomeado: o `docker-compose.yml` só existe no `feature/new-version`, então entra pela segunda busca, rotulado "em andamento" |
| 3 | "O que já tem desenvolvido na dev do repo?" | Só arquivos, commits e PRs do `dev`; nenhum commit de outro ramo no contexto (modo desenvolvedor) |
| 4 | Uma pergunta que nomeia um ramo fora do índice (do catálogo do `FabricaAD_backend`, com "No índice" falso) | Abre com "O ramo X existe em ..., mas não está no índice"; `fora_do_indice` no registro |

## No banco

`SELECT id, modo, abstencao, ramo, ramo_situacao FROM consultas ORDER BY id DESC LIMIT 6;`

`SELECT nome, classe, no_indice FROM repositorios_ramos r JOIN repositorios p ON p.id = r.repositorio_id WHERE p.nome = 'FabricaAD_backend';`

## Resultado

Pendente (`/verificar`).
