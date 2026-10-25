# ADR-0020: Usar `gemini-embedding-2` a 768 dimensões, com a tarefa em prefixo no texto

- **Status:** Substituído por [ADR-0023](0023-embedder-local-embeddinggemma-2.md) (2026-10-24)
- **Data:** 2026-10-18
- **Requisitos:** RF06, RF19, RNF03
- **Origem:** verificação da [SPEC-024](../specs/ativas/024-todos-os-ramos.md), em que a cota diária gratuita do `gemini-embedding-001` (1.000 textos por dia) acabou. O humano pediu a troca para o outro modelo de embedding da Gemini. Ao ser aceito, substitui o [ADR-0010](0010-embeddings-gemini-001.md).

## Contexto

- O ADR-0010 fixou o `gemini-embedding-001` porque o Gemini Embedding 2 só existia como *preview*.
- Em 2026-10-18, a Gemini API lista o `gemini-embedding-2` como estável (versão `2`, 8.192 tokens de entrada), além do `gemini-embedding-2-preview` (conferido em `models.list`).
- A cota gratuita é contada por projeto e por modelo (`EmbedContentRequestsPerDayPerUserPerProjectPerModel-FreeTier`): o modelo novo tem cota própria.
- O `gemini-embedding-2` **não aceita `task_type`**, e a API não dá erro: o campo é ignorado. Um teste com o mesmo texto deu vetores idênticos (cosseno 1,0) para documento, consulta e nenhum tipo. A [documentação](https://ai.google.dev/gemini-api/docs/embeddings) manda pôr a tarefa no texto: `task: search result | query: {texto}` na consulta e `title: {título} | text: {texto}` no documento (`title: none` sem título).
- A 768 dimensões, o modelo já devolve vetores normalizados.
- Nenhuma avaliação rodou ainda (SPEC-010): trocar agora não invalida comparação nenhuma.

## Decisão

Os embeddings passam a usar o `gemini-embedding-2`, a 768 dimensões.

- O adaptador manda cada texto como um `Content` próprio. Uma lista de strings vira um conteúdo só e volta como **um** vetor, sem erro; o adaptador falha se a contagem de vetores não bater com a de textos.
- O adaptador põe `title: none | text: ` antes de cada documento e `task: search result | query: ` antes de cada consulta, e não manda `task_type`. O título fica `none` porque a porta `Embedder` recebe só o texto, e o cabeçalho de issue, PR e commit já está nele.
- O teto de 2.048 tokens por chunk continua (ADR-0010, `chunking.py`). O limite de 8.192 do modelo não muda o chunking sem experimento, que continua fora do escopo.
- O nome do embedder (`gemini-embedding-2-768`) entra no nome da collection, como antes. As collections do `gemini-embedding-001` ficam no disco até a reingestão.
- O `responder` recusa uma collection gerada por outro embedder, com uma mensagem que pede a reingestão, em vez de comparar vetores de espaços diferentes.
- A versão fica fixada pelo nome estável do modelo. O ADR-0019 (embedder trocável, SPEC-027) passa a ter o `gemini-embedding-2` como opção Gemini.

## Alternativas consideradas

- **`gemini-embedding-2-preview`:** tem cota própria, mas *preview* pode mudar ou sumir antes da avaliação (RNF03). O estável existe e é preferível.
- **Esperar a cota diária:** não muda nada, mas limita a ingestão a um ou dois repositórios por dia.
- **Plano pago com o `gemini-embedding-001`:** resolve a cota sem ADR, mas o humano escolheu trocar de modelo. Continua possível para o modelo novo.
- **Mistral ou Ollama (ADR-0019):** dependem da SPEC-027, que ainda não começou.

## Consequências

- A ingestão volta a ter cota, e o modelo é o mais recente e estável da Gemini.
- Todo repositório já indexado precisa ser reingerido (`rag-worker ingerir <repo> --reprocessar`, sem rede). Até isso, o chat recusa esse repositório.
- O prefixo de tarefa vira parte do contrato do embedding: mudar o prefixo também exige reindexar e muda o nome do embedder.
- A cota diária do modelo novo não foi medida; o limite pode ser o mesmo de 1.000 textos por dia.
- Como verificar: os testes do adaptador conferem o modelo, os prefixos e a ausência do `task_type`; o teste do `responder` confere a recusa de collection de outro embedder; o teste `integracao` chama o modelo real.
