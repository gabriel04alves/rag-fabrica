# ADR-0003: Usar ChromaDB local com uma collection por repositório

- **Status:** Aceito
- **Data:** 2026-10-04
- **Requisitos:** RF01, RF02, RF03, RF06, RF19
- **Origem:** [especificação](../contexto/2026-10-04-especificacao-artefato-rag.md)

## Contexto

O índice vetorial precisa caber em RAM numa máquina comum e permitir buscar só nos repositórios do escopo da conversa.

## Decisão

O índice é um ChromaDB local, com uma collection por repositório. A busca consulta o top-k de cada collection do escopo e junta os resultados com limite por repositório. Só o worker escreve no Chroma.

## Consequências

- Resolveu o problema de RAM e segue a estrutura do B3.
- Reindexar ou remover um repositório afeta só a sua collection.
- O ChromaDB não importa no Python 3.14 ([issue 5996](https://github.com/chroma-core/chroma/issues/5996)), o que prende o projeto ao 3.13 (ADR-0007).
