# `cli`

O worker `rag-worker` (`worker.py`), o único processo que escreve no ChromaDB.

| Comando | O que faz |
| --- | --- |
| `rag-worker executar [--uma-vez]` | Consome a fila `jobs` que a interface enche (RF02) e, a cada volta, enfileira a sincronização se a agenda venceu (SPEC-015) |
| `rag-worker ingerir <owner/repo> [--reprocessar] [--estimar]` | Ingere um repositório sem a fila, com o progresso no stderr |
| `rag-worker reindexar` | Refaz da camada bruta todos os repositórios e documentos com o embedder de `RAG_EMBEDDER` |

A CLI de avaliação (SPEC-010) vai morar aqui e usar o mesmo `responder` do app (RF19).
