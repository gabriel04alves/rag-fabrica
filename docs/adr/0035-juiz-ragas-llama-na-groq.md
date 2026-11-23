# ADR-0035: Julgar a avaliação com o Llama 3.3 70B na Groq, fora do mapa de papéis

- **Status:** Proposto
- **Data:** 2026-11-22
- **Requisitos:** RF19, RNF03
- **Origem:** `/plano` da [SPEC-057](../specs/ativas/057-avaliacao-implementada.md), decisão do humano; fecha a pendência "Juiz do RAGAS" e complementa o [ADR-0004](0004-ragas-versao-fixada.md)

## Contexto

O ADR-0004 fixou o RAGAS e deixou o juiz para depois. No roadmap de 2026-11-22 (segundo), o humano decidiu que o juiz fica fora do mapa de papéis da rodada, com temperatura 0 e prompt congelado. Faltava o modelo.

Ficam de fora os modelos que a rodada usa:

- os primários do mapa: `groq:qwen/qwen3.8-27b`, `gemini:gemini-3.5-flash-lite` e `groq:openai/gpt-oss-120b`;
- as reservas: `groq:openai/gpt-oss-20b` e `gemini:gemini-3.6-flash`;
- o modelo do perfil, `gemini-3.8-flash`, que responde na queda para o modo simples.

A estimativa do `/plano` é de cerca de 700 chamadas do juiz na rodada, com 2 a 3 milhões de tokens: 2 por resposta na fidelidade e 4 na correção factual. A chamada da fidelidade leva os trechos de todos os agentes, até cerca de 15 mil tokens.

A Mistral AI chegou a ser escolhida neste `/plano`, mas saiu, porque a API dela é paga.

## Decisão

O juiz do RAGAS é o `groq:llama-3.3-70b-versatile`, chamado pela API da Groq compatível com a da OpenAI, com a `GROQ_API_KEY` que o projeto já usa. O identificador fica em `RAG_MODELO_JUIZ`, no `.env`.

- **Por que ele:** é o melhor modelo de chat da Groq que a rodada não usa. É de outra família (Meta) e de outro dono que os modelos dos papéis, o que reduz o viés de autoavaliação. Está como Production na Groq, com contexto de 131 mil tokens.
- **Parâmetros:** temperatura 0.
- **Prompts:** os da versão fixada do RAGAS, em inglês e sem a adaptação automática ao português, que os reescreveria com um LLM. O hash dos prompts vai para o registro.
- **Fronteira:** só o adaptador do juiz importa o RAGAS. O núcleo conhece uma porta `Juiz`, e um contrato do import-linter proíbe o `ragas`, o `instructor` e o `langchain` fora dos adaptadores.
- **Separação:** o caso de uso recusa o juiz igual a qualquer modelo do mapa da versão do perfil da rodada ou ao modelo do perfil.
- **Registro:** o modelo, a temperatura, a versão do RAGAS e o hash dos prompts vão para o relatório e para a chave do cache dos julgamentos.
- **Plano B:** se a cota da Groq não comportar o julgamento, nem no plano gratuito nem no Developer, o juiz passa a ser o `gemini:gemini-3.1-flash-lite` (estável e fora do mapa). A troca é antes do primeiro julgamento, e o texto declara o viés de mesma família dos especialistas.

## Alternativas consideradas

- **Mistral AI:** a API é paga.
- **`gemini:gemini-3.1-flash-lite`:** cabe no plano gratuito, mas é da mesma família do `gemini-3.5-flash-lite`, que faz os especialistas e o verificador, e é um juiz mais fraco. Ficou como plano B.
- **`gemini:gemini-3.1-pro-preview`:** é preview, com limite menor e cobrança provável.
- **Ollama local:** sem cota, mas lento em CPU com contextos de 15 mil tokens, e disputa a RAM com o embedder.

## Consequências

- O juiz não compartilha modelo nem família com os papéis da rodada. Não entra provedor nem chave nova.
- **Cota:** a Groq não publica mais os limites gratuitos por modelo; o valor da conta está no console. Fontes de terceiros falam em cerca de 12 mil tokens por minuto e 100 mil por dia. Com isso, uma chamada de fidelidade de 15 mil tokens pode passar do limite por minuto, e a rodada levaria semanas. As saídas são o plano Developer da Groq, pago por uso e de poucos dólares para a rodada, ou o plano B.
- **Retomada:** o julgamento é retomável, com cache por pergunta, resposta, contexto e versão do juiz, e `julgar --estimar` mostra as chamadas e os tokens antes de rodar.
- **Dependências:** o RAGAS traz o `openai`, o `instructor` e o `langchain` como dependências transitivas. Eles ficam num grupo de dependências da avaliação, fora da imagem Docker.
- **Trocas:** trocar o modelo do juiz depois do primeiro julgamento invalida a comparação, como trocar o RAGAS (ADR-0004), e exige registrar a troca.
- **Verificação:** um teste recusa o juiz igual a um modelo do mapa, e `uv run lint-imports` confere a fronteira do RAGAS.
