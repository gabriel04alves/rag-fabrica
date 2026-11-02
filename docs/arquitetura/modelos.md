# Modelos por etapa

Que modelo atende cada etapa de uma pergunta e de onde vem a escolha. O núcleo não conhece nome de modelo nem de provedor: conhece papéis, e o perfil versionado guarda a cadeia `provedor:modelo` de cada um (ADR-0021, ADR-0025, ADR-0028, SPEC-026). Trocar um modelo é criar uma versão do perfil em Configurações › Modelos, sem mudar código; o `.env` só semeou a primeira versão com mapa. A análise que escolheu o mapa está em [`analise-modelos.md`](analise-modelos.md).

## Fluxograma: do chat à resposta

Cada caixa diz o que a etapa faz, com que modelo ou ferramenta e em que módulo. Os modelos são os da configuração em uso (tabela abaixo). Azul é chamada ao LLM; verde é o núcleo, sem LLM; os losangos são decisões do fluxo, também sem LLM.

```mermaid
flowchart TB
    classDef llm fill:#e8f0fe,stroke:#4a6fd1,color:#1a1a1a
    classDef nucleo fill:#eef7ee,stroke:#4c9a52,color:#1a1a1a
    classDef dado fill:#fff6e5,stroke:#c9962b,color:#1a1a1a

    u(["Pergunta no chat<br/>app/app_pages/chat.py"]) --> pg["Perguntar<br/>confere dono da conversa e permissão do projeto<br/>aplicacao/chat/conversas.py · SQLite"]:::nucleo
    pg --> h{"Histórico na conversa?"}
    h -- sim --> rw["Reescrita · nível leve<br/>groq:qwen/qwen3.8-27b · temperatura 0<br/>pergunta autônoma para a busca"]:::llm
    h -- não --> orq
    rw --> orq["Orquestrador · nível leve<br/>groq:qwen/qwen3.8-27b · temperatura 0 · JSON<br/>especialistas, subperguntas, mapa, histórico, risco<br/>multiagente/orquestrador.py"]:::llm
    orq --> pv{"Plano válido?"}
    pv -- não --> ms["Modo simples por falha<br/>busca única e resposta com o modelo do perfil<br/>gemini-3.8-flash · aplicacao/resposta/simples.py"]:::llm
    pv -- sim --> bu["Ferramentas de leitura · sem LLM<br/>EmbeddingGemma 2 em CPU vetoriza cada subpergunta<br/>ChromaDB: busca por tipo_fonte, k vagas por especialista, limiar do perfil<br/>mapa e linha do tempo como contexto<br/>multiagente/ferramentas.py · adaptadores/chroma.py"]:::nucleo
    bu --> ev{"Algum trecho abaixo do limiar?"}
    ev -- não --> se["Compositor sem evidência · nível forte<br/>groq:openai/gpt-oss-120b<br/>diz que não achou e ensina o geral com a marca geral<br/>o registro marca abstenção"]:::llm
    ev -- sim --> es["Especialistas em paralelo · nível médio<br/>gemini:gemini-3.5-flash-lite · temperatura do perfil<br/>código A1 · documentação A2/A4 · porquê A3 · autoria A5<br/>cada um lê só a sua classe e cita os trechos<br/>multiagente/especialistas.py · ThreadPoolExecutor"]:::llm
    es --> pa{"Alguma parte com análise?"}
    pa -- "todos falharam" --> ms
    pa -- "nenhuma achou" --> se
    pa -- sim --> co["Compositor · nível forte<br/>groq:openai/gpt-oss-120b · temperatura do perfil<br/>resposta didática, com citação e marca geral<br/>multiagente/compositor.py"]:::llm
    co --> ve["Verificador · nível médio<br/>gemini:gemini-3.5-flash-lite · temperatura 0 · JSON<br/>confere cada afirmação contra os trechos citados<br/>multiagente/verificador.py"]:::llm
    ve --> rv{"Pediu revalidação?"}
    rv -- "sim, uma vez" --> re["Revalidação · nível médio<br/>gemini:gemini-3.5-flash-lite<br/>busca dirigida e o especialista ajusta a resposta"]:::llm
    rv -- não --> fi
    re --> fi["Regras fixas no núcleo · sem LLM<br/>renumera as citações contra o que foi recuperado, RF12<br/>autores pelo handle, RF13 · sugestão de quem trabalhou perto<br/>segredos mascarados, RF18 · aplicacao/resposta/responder.py"]:::nucleo
    ms --> fi
    se --> rg
    fi --> rg[("Registro no SQLite<br/>consultas: modo, plano, veredito, chamadas, marcas gerais<br/>consultas_etapas: papel, modelo, tokens e latência de cada chamada")]:::dado
    rg --> r(["Resposta no chat<br/>fontes clicáveis e o selo conhecimento geral<br/>com o modo desenvolvedor, cada passo no painel à direita"])
```

Teto de 9 chamadas ao LLM por pergunta (`aplicacao/resposta/chamadas.py`). Se o teto acaba no meio, a resposta sai com as partes já prontas ou se abstém.

## De onde vem a escolha

| Fonte | Variável ou lugar | Vale para |
| --- | --- | --- |
| Mapa do perfil | Coluna `perfis.modelos` (JSON, migração 021), editada em Configurações › Modelos (`DefinirModelos`) | Cada papel com cadeia, nos dois modos; a pergunta lê a versão uma vez, no início |
| Modelo do perfil | Coluna `perfis.modelo` (semeada com `GEMINI_MODELO_GERADOR`, SPEC-006) | O papel fora do mapa e o modo simples por falha, na Gemini |
| Semente | `RAG_MODELO_<PAPEL>` e, abaixo dele, `RAG_MODELO_LEVE`, `MEDIO` e `FORTE` | Só a primeira versão com mapa (`SemearModelos`); depois, não vale mais |
| Chaves | `GEMINI_API_KEY`, `GROQ_API_KEY`; o Ollama não tem chave (`OLLAMA_URL`) | O provedor sem chave não pode entrar no mapa: o núcleo recusa e diz a variável (RNF05) |
| Embedder | `RAG_EMBEDDER` (padrão `embeddinggemma`) | Busca: vetor da pergunta e de cada subpergunta, local em CPU (ADR-0023) |

Na semente, o papel vale acima do nível, e o mapa papel → nível é fixo no código (`ESFORCO_POR_PAPEL`, em `dominio/resposta/agentes/papeis.py`). Cada cadeia aceita `gemini:<modelo>`, `groq:<modelo>` ou `ollama:<modelo>`, separados por vírgula na ordem de tentativa. A Groq e o Ollama entram pelo `GeradorOpenAICompativel`, e a Gemini pelo adaptador próprio, todos pelos `ProvedoresConfigurados` (`adaptadores/provedores.py`). A rodada de avaliação fixa a versão do perfil (`versao_perfil` no `responder`), e com ela o mapa (RF19).

## Modo multiagente (`MODO_MULTIAGENTE=on`)

Configuração recomendada pela [análise da SPEC-042](analise-modelos.md) (mapa G com o compositor na Groq e cadeias). A tabela mostra o primário de cada nível, o único que responde no modo avaliação:

| Ordem | Etapa | Papel | Nível | Modelo em uso | Chamadas | Temperatura | Saída |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Reescrita da pergunta, só com histórico | `reescrita` | leve | `groq:qwen/qwen3.8-27b` | 0 ou 1 | 0 | Texto |
| 2 | Plano: que especialistas, que subperguntas, mapa e histórico | `orquestrador` | leve | `groq:qwen/qwen3.8-27b` | 1 | 0 | JSON |
| 3 | Busca por classe, mapa e linha do tempo | (núcleo, sem LLM) | — | EmbeddingGemma 2, local | 0 | — | Trechos |
| 4 | Análise da sua classe, em paralelo | `codigo` (A1), `documentacao` (A2/A4), `porque` (A3), `autoria` (A5) | médio | `gemini:gemini-3.5-flash-lite` | 1 a 4 | a do perfil (0,2) | Texto com `[n]` |
| 5 | Resposta final, didática, com `[n]` e `[geral]` | `compositor` | forte | `groq:openai/gpt-oss-120b` | 1 | a do perfil (0,2) | Texto |
| 6 | Conferência das afirmações contra os trechos | `verificador` | médio | `gemini:gemini-3.5-flash-lite` | 1 | 0 | JSON |
| 7 | Revalidação dirigida, se o verificador pedir | `revalidacao` | médio | `gemini:gemini-3.5-flash-lite` | 0 ou 1 | 0 | Texto |

Reservas, só no chat: o leve cai para `gemini:gemini-3.5-flash-lite`, o médio para `groq:openai/gpt-oss-20b` e o forte para `gemini:gemini-3.6-flash`. A tentativa que caiu aparece como etapa `sobrecarga` no registro e no depurador.

O teto é de 9 chamadas por pergunta. Uma pergunta típica, sem histórico, faz 5: orquestrador, dois especialistas, compositor e verificador. Sem evidência no escopo, faz 2: o orquestrador e o compositor, que diz que não achou e ensina o conceito geral.

Por que essa divisão (medida de 2026-10-25, na SPEC-042):

- O `gemini-3.8-flash` do perfil tem cota gratuita de 20 requisições por dia, e uma pergunta multiagente gasta até 9.
- A Groq responde em menos de 1 s, mas limita a 8.000 tokens por minuto por modelo. Quatro especialistas em paralelo não cabem nesse limite, por isso a Groq fica com as chamadas pequenas do nível leve.
- O nível médio, com até 6 chamadas por pergunta, vai para o `gemini-3.5-flash-lite`, que respondeu JSON válido em 0,9 s.
- O compositor, uma chamada só, vai para o `groq:openai/gpt-oss-120b` (1.000 por dia): o `gemini-3.6-flash` tem cerca de 20 por dia e fica de reserva (SPEC-042).

## Modo simples (`MODO_MULTIAGENTE=off`) e modo simples por falha

| Etapa | Papel | Modelo | Chamadas | Temperatura |
| --- | --- | --- | --- | --- |
| Reescrita, só com histórico | `reescrita` | a cadeia do papel `resposta`; sem ela, o do perfil (`gemini-3.8-flash`) | 0 ou 1 | 0 |
| Busca no escopo | (núcleo) | EmbeddingGemma 2 | 0 | — |
| Resposta | `resposta` | a cadeia do papel `resposta`; sem ela, o do perfil (`gemini-3.8-flash`) | 0 ou 1 | a do perfil (0,2) |

O modo multiagente cai para este caminho quando o plano vem inválido ou quando todos os especialistas com evidência falham. Nesse caso, a resposta usa o modelo do perfil. O registro marca `simples-por-falha`.

## Como conferir o modelo de uma pergunta

- **No app:** ligue o "Modo desenvolvedor" em Configurações. Cada chamada mostra o papel, o modelo, o nível, os tokens e a latência (SPEC-039).
- **No banco:** `SELECT ordem, papel, esforco, modelo, situacao, latencia_ms FROM consultas_etapas WHERE consulta_id = <id> ORDER BY ordem;`. Cada etapa registra o `provedor:modelo` que respondeu (RNF03).

Quando o mapa do perfil mudar, atualize a tabela do modo multiagente acima.
