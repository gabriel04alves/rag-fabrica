# ADR-0025: Responder em modo multiagente com implementação própria atrás de portas e um adaptador compatível com a OpenAI

- **Status:** Proposto
- **Data:** 2026-10-25
- **Requisitos:** RF06, RF09, RF12, RF13, RF14, RF19, RNF01, RNF03, RNF05, RNF09
- **Origem:** roadmap de 2026-10-25 (o modo multiagente substitui o roteamento de consultas) e `/plano` da [SPEC-039](../specs/ativas/039-modo-multiagente.md), em 2026-10-25, com as decisões do humano

## Contexto

- O `responder` faz no máximo duas chamadas ao LLM: reescrever a pergunta, se há histórico, e responder. Uma busca só traz o top-k de todas as classes juntas.
- O humano julga a qualidade das respostas ruim ("Qualidade da resposta", revisão da SPEC-038):
  - versões de ramos diferentes misturadas;
  - estrutura repetida;
  - setas sem apoio no diagrama;
  - a linha do tempo fora do top-k em "Qual o histórico do projeto?" (consulta 54).
- O humano quer um orquestrador com agentes especializados, a resposta verificada antes da entrega e vários modelos conforme o esforço da tarefa. Tudo em planos gratuitos, para servir à comunidade da Fábrica.
- A cota gratuita de geração do `gemini-3.8-flash` é de 20 chamadas por dia (`aprendizados.md`, 2026-10-19). Um fluxo de 5 a 9 chamadas não cabe só nela.
- O ADR-0021 (aceito) proíbe acoplar a aplicação a um modelo ou provedor e recusou LangChain e LiteLLM como segunda camada de abstração.
- A skill `tcc-rag-fabrica` fechou "RAG, não agente" e "nenhuma comparação entre RAG e agentes". O humano aprovou reabrir as duas no roadmap de 2026-10-25.

## Decisão

O `responder` ganha um modo multiagente, escolhido pela flag `MODO_MULTIAGENTE` na composição. É uma implementação própria no núcleo, que só chama portas, sem framework de agentes. Um adaptador `GeradorOpenAICompativel`, só com `urllib`, traz a Groq e o Ollama ao lado da Gemini.

- **Papéis:**
  - orquestrador;
  - quatro especialistas, um por classe: código e mapa (A1), documentação e documentos (A2/A4), o porquê com a linha do tempo (A3) e autoria (A5);
  - compositor;
  - verificador.
- **Fluxo:** é um pipeline planejado.
  1. O orquestrador devolve um plano em JSON: agentes, subperguntas e as ferramentas `mapa` e `historico`.
  2. O núcleo executa as ferramentas de leitura: busca filtrada por `tipo_fonte`, mapa e linha do tempo.
  3. Os especialistas analisam em paralelo.
  4. O compositor junta as partes.
  5. O verificador confere cada afirmação contra o trecho citado.
  6. Na dúvida, o verificador aciona o especialista de uma classe, uma única vez, com uma busca dirigida.
- **Ferramentas:** são leituras determinísticas escolhidas no plano e executadas uma vez pelo núcleo. Não há tool calling nativo nem laço decidido pelo modelo.
- **Limite:** 9 chamadas ao LLM por pergunta, com a reescrita. É uma constante no código, e cada chamada passa por um orçamento. Ao estourar, a resposta sai com as partes prontas ou se abstém.
- **Esforço:** cada papel tem um nível fixo no código:
  - orquestrador: leve;
  - especialistas e verificador: médio;
  - compositor: forte.

  A composição mapeia cada nível para `provedor:modelo` (`RAG_MODELO_LEVE`, `MEDIO` e `FORTE`) por uma porta `SeletorModelos`. Nenhum nome de modelo ou provedor entra no núcleo.
- **Regras fixas:** valem as mesmas do modo simples. A citação é renumerada contra o conjunto de trechos recuperados pelos agentes (RF12). A abstenção acontece quando nenhum agente tem trecho abaixo do limiar (RF14). A saída de um agente é dado para o seguinte.
- **Fallback:** com plano inválido ou falha do orquestrador, a pergunta segue o modo simples. A falha de um especialista tira só a parte dele. A falha do verificador entrega a resposta sem verificação e registra isso.
- **Registro:** `consultas` grava o modo, o plano, o veredito, as chamadas e o hash das instruções. A tabela `consultas_etapas` grava papel, esforço, modelo, tokens, latência e situação de cada etapa (RNF03, RNF09).

## Alternativas consideradas

- **semantic-router:** roteia por similaridade de embeddings, local e sem custo. Só substitui o orquestrador, não gera subperguntas e pede frases de exemplo por rota, que ainda não existem. Fica como sugestão para a SPEC-037, atrás da mesma interface.
- **LlamaIndex `RouterRetriever`:** só escolhe retrievers. Exige embrulhar o Chroma e o `Gerador` nos tipos do LlamaIndex, e a dependência é grande. Era o ADR-0025 do roteamento, superado.
- **Haystack `TransformersZeroShotTextRouter`:** classificador zero-shot local que só roteia. Põe mais um modelo na RAM, e a pendência "RAM do embedder local" já registra a queda de um notebook de 7 GB.
- **LangGraph:** grafo de estados com laços limitados e checkpoints, e os nós podem chamar as nossas portas. Mas o SDK não pode entrar no núcleo, e o fluxo, que é regra de negócio, iria para um adaptador, longe dos testes com dublês.
- **Google ADK:** voltado à Gemini, e outros modelos só via LiteLLM. Acopla ao provedor, contra o ADR-0021.
- **CrewAI:** prompts longos e muitas chamadas, ruim para cota gratuita. Pouco determinístico, difícil de limitar e com telemetria ligada por padrão.
- **Agente com tool calling nativo (ReAct):** exige function calling na porta `Gerador`, que cada provedor faz de um jeito. Não é determinístico, gasta mais cota e é mais difícil de avaliar.
- **SDKs oficiais da Groq ou da OpenAI:** dependência nova para algo que o `urllib` faz, como no `github.py`.

## Consequências

- O que fica mais fácil:
  - Cada classe tem as próprias vagas na busca, e o A3 deixa de perder espaço para o código nas perguntas de "por quê".
  - A resposta passa por verificação antes da entrega.
  - Groq, Ollama local, OpenRouter, LM Studio e vLLM entram pelo mesmo adaptador. Um provedor novo compatível é configuração, não código.
  - A SPEC-026 herda a porta `SeletorModelos` e o mapa de esforço. Acrescenta a página de admin, o mapa no perfil versionado e a cadeia de fallback por esforço no 429.
- **Trabalho futuro (decisão do humano):** cada usuário escolhe os modelos e informa a própria chave de geração, numa configuração por conta. A qualidade passa a acompanhar o que o aluno ou o professor pode pagar. Isso exige um ADR próprio:
  - hoje as chaves ficam só no `.env` (RNF05), e a chave por usuário precisa de guarda cifrada no banco;
  - o provedor escolhido pelo usuário recebe o conteúdo dos repositórios do escopo, o que toca a permissão por projeto (ADR-0016).
- O que fica mais difícil ou vira risco:
  - Uma pergunta típica sobe de 1 ou 2 para 5 chamadas, com teto de 9. A latência estimada passa de 5 a 12 s para 15 a 25 s (RNF09).
  - As cotas gratuitas, como os tokens por minuto da Groq com especialistas em paralelo, pedem modelos leves e repetição no 429.
  - Provedores gratuitos recebem o código dos repositórios, inclusive os privados, e alguns usam os dados do plano gratuito para treino.
  - O enquadramento "RAG, não agente" muda na skill e no texto, e o orientador ainda não opinou (pendência "Modo multiagente com o orientador").
  - O esforço por papel vem do `.env` até a SPEC-026: trocá-lo não cria versão do perfil, embora cada etapa registre o modelo.
- Como verificar:
  - um contrato do import-linter impede o núcleo, a interface e as CLIs de importar frameworks de agentes;
  - nenhum nome de modelo aparece em `dominio/`, `aplicacao/` e `portas/`;
  - um teste confere o teto de chamadas;
  - com a flag desligada, a suíte atual do `responder` passa sem mudança.

## Resultado do spin-off

Em 2026-10-25, o humano considerou o spin-off um sucesso: as respostas saem com qualidade, e o projeto volta o rumo para o RAG agêntico. O status segue Proposto até o humano aceitá-lo. O risco de cota se confirmou: a Gemini responde sobrecarregada, o que abre a [SPEC-042](../specs/finalizadas/042-modelos-por-agente.md).
