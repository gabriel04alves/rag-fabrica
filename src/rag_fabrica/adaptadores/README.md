# `adaptadores`

Implementam as portas. É o único lugar com SDK externo, além da interface com o Streamlit (RNF01).

| Arquivo | Porta | Tecnologia |
| --- | --- | --- |
| `chroma.py` | `IndiceVetorial` | ChromaDB local, uma collection por repositório e uma de documentos, com filtro por `tipo_fonte` (ADR-0003) |
| `embedder_local.py` | `Embedder` | EmbeddingGemma 2 ou Harrier em CPU, com `sentence-transformers` (ADR-0023) |
| `gemini.py` | `Embedder`, `Gerador` | Gemini API, com modo JSON (ADR-0020) |
| `openai_compativel.py` | `Gerador` | Groq e Ollama pela API compatível com a OpenAI, só com `urllib`, repetição no 429 e no 5xx (ADR-0025) |
| `ragas.py` | `Juiz` | Fidelidade e correção factual (F1) do RAGAS 0.4.3, pela API compatível com a OpenAI do provedor do juiz, com temperatura 0 e a telemetria do RAGAS desligada (ADR-0035) |
| `provedores.py` | `ProvedoresGeracao` | Os provedores de geração configurados, um gerador por provedor, com a chave entregue pela composição (SPEC-026) |
| [`github/`](github/README.md) | `Organizacao`, `Rastreador`, `Identidades` | GraphQL do GitHub, com token só de leitura (ADR-0011, RNF05) |
| `git.py` | `Coletor`, `Historico` | Clone com todo o histórico e sem cópia de trabalho (`--no-checkout`) na camada bruta; blob acima do teto de tamanho, que a composição entrega (o `TAMANHO_MAXIMO` da seleção), não é lido (ADR-0009, SPEC-049) |
| [`documentos/`](documentos/README.md) | `Extrator`, `ArmazemDocumentos` | Texto dos documentos enviados e o armazém em disco (RF04) |
| [`sqlite/`](sqlite/README.md) | `Catalogo`, `Fila`, `Conversas`, `Perfis`, `Usuarios`, `Documentos`, `Feedbacks` | SQLite em WAL, com `catalogo/` por agregado, conversões em `mappers.py`, conexão em `database.py` e migrações (ADR-0008) |
| [`sistema/`](sistema/README.md) | `Pseudonimizador`, `Relogio`, `Ambiente` | Id pseudônimo por HMAC (RNF04), relógio, memória do processo do worker (SPEC-049) e o ambiente da rodada de avaliação (SPEC-057) |
| [`avaliacao/`](avaliacao/README.md) | `ArmazemAvaliacao` | Golden no repositório e rodadas no volume, em JSON e JSONL (SPEC-057) |
