# ADR-0010: Usar `gemini-embedding-001` a 768 dimensões

- **Status:** Substituído por [ADR-0020](0020-embeddings-gemini-2.md) (2026-10-18)
- **Data:** 2026-10-04
- **Requisitos:** RF06, RF19
- **Origem:** [especificação](../contexto/2026-10-04-especificacao-artefato-rag.md)

## Contexto

O Gemini Embedding 2 só existe como preview na Gemini API ([modelo](https://ai.google.dev/gemini-api/docs/models/gemini-embedding-2-preview)).

## Decisão

Embeddings com `gemini-embedding-001` a 768 dimensões, com chunks limitados a 2.048 tokens.

## Consequências

- Trocar de modelo de embedding exige reindexar tudo; a comparação de embeddings está fora do escopo.
