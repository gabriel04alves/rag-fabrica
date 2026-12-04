# `cli`

O worker `rag-worker` (`worker.py`), o único processo que escreve no ChromaDB, e a CLI de avaliação `rag-avaliacao` (`avaliacao.py`), que só lê o índice (RF19, SPEC-057).

| Comando | O que faz |
| --- | --- |
| `rag-worker executar [--uma-vez]` | Consome a fila `jobs` que a interface enche (RF02) e, a cada volta, enfileira a sincronização se a agenda venceu (SPEC-015) |
| `rag-worker ingerir <owner/repo> [--reprocessar] [--estimar]` | Ingere um repositório sem a fila, com o progresso no stderr |
| `rag-worker reindexar` | Refaz da camada bruta todos os repositórios e documentos com o embedder de `RAG_EMBEDDER` |
| `rag-avaliacao validar` | Confere o golden (`RAG_GOLDEN`) contra o catálogo do índice; sai com 1 se houver problema grave |
| `rag-avaliacao rodar [--rodada ID] [--configuracoes ...] [--versao-perfil N] [--estimar]` | Roda as quatro configurações pelo mesmo `responder` do app, sem fallback, e retoma as pendentes; sai com 2 numa pendência de cota. `--estimar` só mostra as chamadas previstas e máximas por modelo |
| `rag-avaliacao relatorio --rodada ID` | Grava `relatorio.md` e `relatorio.json` na pasta da rodada, sem chamar o LLM nem o Chroma |
| `rag-avaliacao julgar --rodada ID [--estimar]` | Julga as saídas com o RAGAS (`RAG_MODELO_JUIZ`), com cache e retomada; recusa o juiz que é modelo da rodada; `--estimar` mostra o que falta |
| `rag-avaliacao uso --banco CAMINHO --desde AAAA-MM-DD --ate AAAA-MM-DD` | Relatório de uso de uma cópia do `catalogo.db`, só para leitura: consultas do chat por projeto, usuários distintos, abstenção por origem e votos, sem texto (RNF04) |
