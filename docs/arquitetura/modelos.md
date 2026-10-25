# Modelos por etapa

Que modelo atende cada etapa de uma pergunta e de onde vem a escolha. O núcleo não conhece nome de modelo nem de provedor: conhece papéis e níveis de esforço, e a composição liga cada nível a `provedor:modelo` (ADR-0021, ADR-0025). Trocar um modelo é configuração no `.env` e não muda código.

## De onde vem a escolha

| Fonte | Variável ou lugar | Vale para |
| --- | --- | --- |
| Nível leve | `RAG_MODELO_LEVE` | Reescrita e orquestrador, no modo multiagente |
| Nível médio | `RAG_MODELO_MEDIO` | Especialistas, verificador e revalidação |
| Nível forte | `RAG_MODELO_FORTE` | Compositor |
| Perfil ativo | Tabela `perfis` (semeada com `GEMINI_MODELO_GERADOR`, SPEC-006) | Todo o modo simples, o modo simples por falha e qualquer nível sem variável |
| Embedder | `RAG_EMBEDDER` (padrão `embeddinggemma`) | Busca: vetor da pergunta e de cada subpergunta, local em CPU (ADR-0023) |

O mapa papel → nível é fixo no código (`ESFORCO_POR_PAPEL`, em `dominio/agentes.py`). O formato do nível é `gemini:<modelo>`, `groq:<modelo>` ou `ollama:<modelo>`. A Groq e o Ollama entram pelo `GeradorOpenAICompativel`, e a Gemini pelo adaptador próprio.

## Modo multiagente (`MODO_MULTIAGENTE=on`)

Configuração em uso desde 2026-10-25, provisória até a [SPEC-042](../specs/backlog/042-modelos-por-agente.md):

| Ordem | Etapa | Papel | Nível | Modelo em uso | Chamadas | Temperatura | Saída |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Reescrita da pergunta, só com histórico | `reescrita` | leve | `groq:qwen/qwen3.8-27b` | 0 ou 1 | 0 | Texto |
| 2 | Plano: que especialistas, que subperguntas, mapa e histórico | `orquestrador` | leve | `groq:qwen/qwen3.8-27b` | 1 | 0 | JSON |
| 3 | Busca por classe, mapa e linha do tempo | (núcleo, sem LLM) | — | EmbeddingGemma 2, local | 0 | — | Trechos |
| 4 | Análise da sua classe, em paralelo | `codigo` (A1), `documentacao` (A2/A4), `porque` (A3), `autoria` (A5) | médio | `gemini:gemini-3.5-flash-lite` | 1 a 4 | a do perfil (0,2) | Texto com `[n]` |
| 5 | Resposta final, didática, com `[n]` e `[geral]` | `compositor` | forte | `gemini:gemini-3.6-flash` | 1 | a do perfil (0,2) | Texto |
| 6 | Conferência das afirmações contra os trechos | `verificador` | médio | `gemini:gemini-3.5-flash-lite` | 1 | 0 | JSON |
| 7 | Revalidação dirigida, se o verificador pedir | `revalidacao` | médio | `gemini:gemini-3.5-flash-lite` | 0 ou 1 | 0 | Texto |

O teto é de 9 chamadas por pergunta. Uma pergunta típica, sem histórico, faz 5: orquestrador, dois especialistas, compositor e verificador. Sem evidência no escopo, faz 2: o orquestrador e o compositor, que diz que não achou e ensina o conceito geral.

Por que essa divisão (medida de 2026-10-25, na SPEC-042):

- O `gemini-3.8-flash` do perfil tem cota gratuita de 20 requisições por dia, e uma pergunta multiagente gasta até 9.
- A Groq responde em menos de 1 s, mas limita a 8.000 tokens por minuto por modelo. Quatro especialistas em paralelo não cabem nesse limite, por isso a Groq fica com as chamadas pequenas do nível leve.
- O nível médio, com até 6 chamadas por pergunta, vai para o `gemini-3.5-flash-lite`, que respondeu JSON válido em 0,9 s.
- O compositor, uma chamada só, vai para o `gemini-3.6-flash`, que tem cota própria.

## Modo simples (`MODO_MULTIAGENTE=off`) e modo simples por falha

| Etapa | Papel | Modelo | Chamadas | Temperatura |
| --- | --- | --- | --- | --- |
| Reescrita, só com histórico | `reescrita` | o do perfil (`gemini-3.8-flash`) | 0 ou 1 | 0 |
| Busca no escopo | (núcleo) | EmbeddingGemma 2 | 0 | — |
| Resposta | `resposta` | o do perfil (`gemini-3.8-flash`) | 0 ou 1 | a do perfil (0,2) |

O modo multiagente cai para este caminho quando o plano vem inválido ou quando todos os especialistas com evidência falham. Nesse caso, a resposta usa o modelo do perfil. O registro marca `simples-por-falha`.

## Como conferir o modelo de uma pergunta

- **No app:** ligue o "Modo desenvolvedor" em Configurações. Cada chamada mostra o papel, o modelo, o nível, os tokens e a latência (SPEC-039).
- **No banco:** `SELECT ordem, papel, esforco, modelo, situacao, latencia_ms FROM consultas_etapas WHERE consulta_id = <id> ORDER BY ordem;`. Cada etapa registra o `provedor:modelo` que respondeu (RNF03).

Quando o `.env` mudar, atualize a tabela do modo multiagente acima.
