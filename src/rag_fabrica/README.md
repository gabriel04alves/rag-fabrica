# `rag_fabrica`

O pacote do artefato: um RAG sobre os repositórios da Fábrica de Software, em portas e adaptadores (ADR-0005). As dependências apontam para o núcleo, e o import-linter confere as fronteiras (RNF01).

| Módulo | Papel | Pode importar |
| --- | --- | --- |
| [`dominio/`](dominio/README.md) | Entidades, taxonomia e regras puras | nada além da biblioteca padrão |
| [`portas/`](portas/README.md) | O que o núcleo espera do mundo externo (`Protocol`) | `dominio` |
| [`aplicacao/`](aplicacao/README.md) | Casos de uso: ingestão, `responder`, gestão | `dominio`, `portas` |
| [`adaptadores/`](adaptadores/README.md) | Implementam as portas com SDK externo: Chroma, Gemini, Groq e Ollama, GitHub, git, SQLite | `dominio`, `portas` |
| [`composicao/`](composicao/README.md) | Lê o `.env` e liga cada adaptador à sua porta; só `settings.py` lê segredos (RNF05) | tudo |
| [`app/`](app/README.md) | Interface Streamlit; só chama casos de uso | `aplicacao`, `dominio`, `composicao` |
| [`cli/`](cli/README.md) | O worker `rag-worker`, o único que escreve no índice | `aplicacao`, `composicao` |

O caminho de uma pergunta até a resposta, com os modelos e as ferramentas de cada etapa, está em [`docs/arquitetura/modelos.md`](../../docs/arquitetura/modelos.md).
