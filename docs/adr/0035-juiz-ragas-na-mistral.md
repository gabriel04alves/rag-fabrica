# ADR-0035: Julgar a avaliação com um modelo da Mistral AI, fora do mapa de papéis

- **Status:** Proposto
- **Data:** 2026-11-22
- **Requisitos:** RF19, RNF03
- **Origem:** `/plano` da [SPEC-057](../specs/ativas/057-avaliacao-implementada.md), decisão do humano; fecha a pendência "Juiz do RAGAS" e complementa o [ADR-0004](0004-ragas-versao-fixada.md)

## Contexto

O ADR-0004 fixou o RAGAS e deixou o juiz para depois. No roadmap de 2026-11-22 (segundo), o humano decidiu que o juiz fica fora do mapa de papéis da rodada, com temperatura 0 e prompt congelado. Faltava o modelo.

Os modelos já medidos no projeto não servem:

- `groq:qwen/qwen3.8-27b`, `groq:openai/gpt-oss-120b`, `groq:openai/gpt-oss-20b`, `gemini:gemini-3.5-flash-lite` e `gemini:gemini-3.6-flash` estão no mapa de papéis, como primários ou reservas.
- O `gemini-3.8-flash` é o modelo do perfil, que responde na queda para o modo simples, e tem cerca de 20 chamadas por dia.
- A Groq gratuita limita a 8.000 tokens por minuto, e a chamada da fidelidade leva os trechos de todos os agentes, até cerca de 15 mil tokens.

A estimativa do `/plano` é de cerca de 700 chamadas do juiz na rodada, com 2 a 3 milhões de tokens: 2 por resposta na fidelidade e 4 na correção factual.

## Decisão

O juiz do RAGAS é um modelo da Mistral AI, chamado pela API de chat compatível com a da OpenAI (`https://api.mistral.ai/v1`), com o identificador `mistral:<modelo>` em `RAG_MODELO_JUIZ` e a chave em `MISTRAL_API_KEY`, ambos no `.env`.

- **Modelo:** o melhor que o plano gratuito aceitar, sempre com versão fixa e nunca com o apelido `-latest`. Em 2026-11-22, a documentação traz como ativos o Mistral Large 4 (`mistral-large-4-0`) e o Mistral Small 4 (`mistral-small-2603`). O Medium 3.5 e o Large 3 estão obsoletos desde 2026-10-31. A ordem de escolha é o Large 4 e, se a chave gratuita não o aceitar, o Small 4. A primeira chamada real da SPEC-057 confere isso, e o modelo escolhido fica registrado na spec.
- **Parâmetros:** temperatura 0. No Large 4, o esforço de raciocínio fica no padrão da API (`high`) e é registrado.
- **Prompts:** os da versão fixada do RAGAS, em inglês e sem a adaptação automática ao português, que os reescreveria com um LLM. O hash dos prompts vai para o registro.
- **Fronteira:** só o adaptador do juiz importa o RAGAS. O núcleo conhece uma porta `Juiz`, e um contrato do import-linter proíbe o `ragas`, o `instructor` e o `langchain` fora dos adaptadores.
- **Separação:** o caso de uso recusa o juiz igual a qualquer modelo do mapa da versão do perfil da rodada ou ao modelo do perfil.
- **Registro:** o modelo, a temperatura, a versão do RAGAS e o hash dos prompts vão para o relatório e para a chave do cache dos julgamentos.

## Alternativas consideradas

- **Escolher o juiz só na SPEC-058:** o humano preferiu decidir o provedor agora; só a confirmação do modelo exato fica para a primeira chamada real.
- **Ollama local:** sem cota e com pesos fixos, mas lento em CPU com contextos de 15 mil tokens, e disputa a RAM com o embedder.
- **Groq ou Gemini fora do mapa:** os modelos conhecidos estão no mapa ou são o do perfil, e o limite por minuto da Groq gratuita não comporta a fidelidade.
- **Gemini pago:** rápido, mas com custo em dinheiro, e o modelo precisaria ficar fora do mapa e do perfil.

## Consequências

- O juiz não compartilha modelo nem provedor com os papéis da rodada. Isso reduz o viés de autoavaliação.
- Entra um provedor só para a avaliação. A Mistral não vai para o mapa de papéis nem para o chat.
- **Limites desconhecidos:** a Mistral não publica mais os limites do plano gratuito, e a chave pode exigir ativar a cobrança. Por isso o julgamento é retomável, com cache por pergunta, resposta, contexto e versão do juiz, e `julgar --estimar` mostra as chamadas antes de rodar.
- **Dados:** o juiz recebe trechos dos repositórios do Painel e do Fabroku e o golden. Antes do julgamento, conferir se o plano gratuito usa os dados para treino (pendência).
- **Dependências:** o RAGAS traz o `openai`, o `instructor` e o `langchain` como dependências transitivas. Eles ficam num grupo de dependências da avaliação, fora da imagem Docker.
- **Trocas:** trocar o modelo do juiz depois do primeiro julgamento invalida a comparação, como trocar o RAGAS (ADR-0004), e exige registrar a troca.
- **Verificação:** um teste recusa o juiz igual a um modelo do mapa, e `uv run lint-imports` confere a fronteira do RAGAS.
