# ADR-0009: Guardar a camada bruta em disco (clones e JSON de issues e PRs)

- **Status:** Proposto (assumido, confirmar)
- **Data:** 2026-10-04
- **Requisitos:** RF03, RF19
- **Origem:** [especificação](../contexto/2026-10-04-especificacao-artefato-rag.md)

## Contexto

Reprocessar a ingestão (mudar chunking, classificação ou filtro) não deve gastar cota da API do GitHub.

## Decisão

O worker grava clones dos repositórios e JSON de issues e PRs em disco. O GitHub é consultado uma vez por mudança; o resto do pipeline lê do disco.

## Consequências

- Reprocessar não gasta API.
- O disco guarda conteúdo dos repositórios e precisa do mesmo cuidado de acesso que o índice.
