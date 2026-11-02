# `aplicacao/resposta/multiagente`

O modo multiagente do `responder` (SPEC-039, ADR-0025): implementação própria, sem framework de agentes e sem tool calling, com teto de 9 chamadas ao LLM por pergunta.

| Arquivo | Papel | Nível de esforço |
| --- | --- | --- |
| `fluxo.py` | `EstrategiaMultiagente`, em passos (planejar, buscar, ler o contexto, analisar, compor, verificar): liga as etapas, decide a queda para o modo simples e a abstenção | — |
| `orquestrador.py` | Lê a pergunta como dado e devolve o plano em JSON | leve |
| `ferramentas.py` | Leituras do núcleo, sem LLM: busca por classe, mapa, linha do tempo e numeração global das fontes | — |
| `especialistas.py` | Código (A1), documentação (A2/A4), porquê (A3) e autoria (A5), em paralelo | médio |
| `compositor.py` | A resposta didática, com `[n]` e `[geral]` (ADR-0026) | forte |
| `verificador.py` | Confere a resposta contra os trechos e pede, uma vez, uma revalidação | médio |
| [`prompts/`](prompts/README.md) | As instruções de cada papel, com as regras fixas, um módulo por papel | — |

Cada papel tem uma cadeia de modelos, lida do `.env` só pela composição: `RAG_MODELO_<PAPEL>` e, abaixo dele, `RAG_MODELO_LEVE`, `MEDIO` e `FORTE`. Na sobrecarga do provedor, as `Chamadas` passam ao próximo da cadeia; no modo avaliação (`fallback=False`), não (SPEC-042, ADR-0028). A tabela atual e o fluxograma estão em [`docs/arquitetura/modelos.md`](../../../../../docs/arquitetura/modelos.md).
