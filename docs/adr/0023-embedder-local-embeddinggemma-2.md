# ADR-0023: Gerar os embeddings localmente, em CPU, com o EmbeddingGemma 2 e o Harrier-0.6b como alternativa

- **Status:** Aceito (2026-10-24)
- **Data:** 2026-10-21
- **Requisitos:** RF02, RF09, RF19, RNF02, RNF03, RNF05, RNF07
- **Origem:** `/roadmap` de 2026-10-21, a pedido do humano; entrega na [SPEC-032](../specs/backlog/032-embedder-local.md), com a checagem de não regressão na [SPEC-033](../specs/abandonadas/033-nao-regressao-embedder.md). Ao ser aceito, substitui o [ADR-0020](0020-embeddings-gemini-2.md) e a lista de provedores do [ADR-0019](0019-embedder-trocavel-por-perfil-de-indexacao.md).

## Contexto

- O índice usa o `gemini-embedding-2` (ADR-0020), remoto, com cota gratuita de 1.000 textos por dia por projeto e modelo. Com todos os ramos (ADR-0017), cabem um ou dois repositórios por dia, e os documentos por upload (SPEC-016) disputam a mesma cota.
- O EmbeddingGemma 2 saiu em 2026-10-06, com pesos abertos sob Apache 2.0. Ele tem três codificadores empilháveis num só espaço: um núcleo de texto de 270M de parâmetros e codificadores opcionais de imagem e áudio. Gera 768 dimensões por padrão (Matryoshka até 128) e aceita 8.192 tokens de entrada.
- O Harrier-0.6b (Microsoft, `harrier-oss-v1-0.6b`) tem pesos sob MIT, é multilíngue, usa a arquitetura Qwen3 e gera 1.024 dimensões. A consulta leva uma instrução de tarefa, e o documento vai sem ela.
- Vetores de modelos diferentes não se comparam (ADR-0019). Um modelo de 768 e outro de 1.024 dimensões nunca dividem uma collection.
- O ADR-0019 recusou o `sentence-transformers` no processo por trazer o PyTorch e pesar na RAM. Aqui o modelo local é o pedido, e o peso é o custo aceito.
- "Comparação de embeddings" está em "Fora do escopo" dos requisitos. O humano quer conferir que o modelo local não piora a recuperação.

## Decisão

O embedder padrão passa a ser o EmbeddingGemma 2, só o núcleo de texto, a 768 dimensões, rodando em CPU no processo do worker e do app. O Harrier-0.6b é a alternativa configurada.

- Os dois são adaptadores da porta `Embedder`. O nome do modelo só aparece no adaptador e na composição (ADR-0021), e a escolha fica na configuração.
- Dependência nova: `sentence-transformers` com o PyTorch para CPU, só nos adaptadores. Um contrato do import-linter impede o núcleo de importá-los. Os pesos e a revisão do Hugging Face ficam fixados; trocar a revisão é trocar de modelo.
- "Fallback" quer dizer índice alternativo, não troca automática. Se o EmbeddingGemma 2 não servir (biblioteca, RAM ou qualidade), a configuração passa para o Harrier, e o worker reindexa tudo a partir da camada bruta. Não há troca na hora da consulta, porque misturaria espaços vetoriais.
- As collections do Gemini ficam guardadas até a SPEC-033 terminar.
- A checagem contra o Gemini é **de não regressão**, não um resultado da tese. Ela mede Recall@k e MRR só da recuperação, com o mesmo chunking e os mesmos SHAs. Não entra no Cap. 5 como comparação, e o "Fora do escopo" dos requisitos continua valendo. O critério de aceite e o conjunto de perguntas ficam na SPEC-033 (pendência "Validação do embedder sem vazamento").
- O embedder do índice avaliado é congelado antes da SPEC-010.

## Alternativas consideradas

- **Continuar com o `gemini-embedding-2`:** sem dependência nova, mas presa à cota diária ou ao plano pago.
- **Ollama com `bge-m3` ou `embeddinggemma` (ADR-0019):** isola o modelo num serviço, mas acrescenta um serviço ao Compose. O humano escolheu o EmbeddingGemma 2 no processo. A SPEC-027 continua trocando o perfil pelo admin, agora com estes dois modelos.
- **ONNX Runtime no lugar do PyTorch:** mais leve, mas a conversão do EmbeddingGemma 2 pode não estar pronta, e ele tem só 15 dias. Pode virar otimização depois.
- **Harrier como padrão:** maduro na biblioteca, mas pede mais de 2 GB de RAM em fp32 e 1.024 dimensões. Fica como alternativa.

## Consequências

- A ingestão deixa de depender de cota e de chave. Reindexar passa a custar tempo de CPU.
- O app e o worker carregam o modelo cada um, e a RAM de cada processo cresce (cerca de 1 GB em fp32 para o núcleo de texto). A imagem Docker também cresce com o PyTorch para CPU.
- O EmbeddingGemma 2 é recente, e o suporte em `transformers` e `sentence-transformers` pode exigir versões novas. Se não houver, o Harrier é a saída.
- A dimensão volta a variar com o modelo (768 ou 1.024). O nome da collection já inclui o embedder.
- O texto do TCC diz qual embedder gerou o índice avaliado, e a checagem de não regressão aparece como decisão de projeto, não como experimento.
- Como verificar: o import-linter barra torch e `sentence-transformers` fora dos adaptadores; um teste confere que uma collection não mistura embedders; `consultas` registra o embedder e a revisão dos pesos.
