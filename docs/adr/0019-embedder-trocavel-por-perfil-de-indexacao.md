# ADR-0019: Tornar o embedder trocável por um perfil de indexação versionado, com Mistral e Ollama como alternativas

- **Status:** Proposto
- **Data:** 2026-10-18
- **Requisitos:** RF02, RF09, RF11, RF19, RNF02, RNF03, RNF05
- **Origem:** `/roadmap` de 2026-10-18, depois de o humano atingir o limite de embeddings da Gemini API; entrega na [SPEC-027](../specs/backlog/027-provedor-embeddings.md). Ao ser aceito, substitui o [ADR-0010](0010-embeddings-gemini-001.md) e ajusta o [ADR-0003](0003-chromadb-collection-por-repositorio.md).

## Contexto

O ADR-0010 fixa o `gemini-embedding-001` a 768 dimensões. No plano gratuito, a cota é de 100 textos por minuto, e a cota diária acabou. A SPEC-024 multiplica os textos a embeddar: 472 no `FabricaAD_backend` e 625 no `fabricaHackathon_frontEnd`. O humano quer trocar o provedor de embeddings pelo painel de admin.

Diferente da geração (ADR-0018), os embeddings não admitem fallback automático. Vetores de modelos diferentes não se comparam: uma collection precisa ter um só modelo, e a pergunta precisa ser embeddada com o modelo da collection consultada.

O que já existe ajuda:

- O nome da collection já inclui o embedder e a janela (`nome_colecao` em `aplicacao/ingerir.py`), e as collections de modelos diferentes já não se misturam.
- Reindexar lê só a camada bruta em disco (`--reprocessar`, ADR-0009), sem chamar o GitHub.

## Decisão

O embedder ativo passa a ser parte de um perfil de indexação versionado (provedor, modelo e dimensão), escolhido pelo admin. Trocar o perfil reindexa por job, e a troca de collection só acontece quando a nova está completa.

- Provedores suportados: Gemini (`gemini-embedding-2`, o atual desde o ADR-0020), Mistral (`mistral-embed`, API com chave no `.env`) e Ollama local (`bge-m3`, multilíngue, sem cota e sem chave). Os três são chamados por HTTP; Mistral e Ollama por `urllib`, sem dependência Python nova.
- Cada collection guarda o perfil que a gerou, e a consulta usa o embedder desse perfil.
- Não há fallback no meio de uma ingestão: se a cota acabar, o job falha com a mensagem e a collection anterior continua servindo.
- `consultas` e as rodadas de avaliação registram a versão do perfil de indexação.
- O embedder da avaliação é escolhido e congelado antes da SPEC-010. Trocar depois invalida a comparação entre rodadas.
- O Ollama entra no Docker Compose como serviço opcional, junto com a SPEC-009.

## Alternativas consideradas

- **Fallback automático entre embedders:** inviável, porque misturaria espaços vetoriais.
- **Só pagar o plano da Gemini:** resolve a cota, mas o humano quer poder trocar de provedor. Continua possível, e o Gemini segue como opção.
- **Voyage, Jina, OpenAI ou Cohere:** também são APIs simples. Ficam de fora para conter o escopo: uma API comercial (Mistral) e uma local (Ollama) cobrem os dois casos. A porta permite acrescentá-las depois.
- **`sentence-transformers` no processo:** sem cota, mas traz PyTorch como dependência e pesa na RAM do worker e do app. O Ollama isola o modelo num serviço.

## Consequências

- A ingestão deixa de depender da cota de um só provedor; com o Ollama, não depende de cota nenhuma.
- Cada perfil novo dobra temporariamente as collections em disco e na RAM do HNSW, até as antigas serem apagadas.
- A dimensão deixa de ser fixa em 768 (`mistral-embed` e `bge-m3` usam 1024). O limite de 2.048 tokens por chunk continua.
- O texto do TCC precisa dizer qual embedder gerou o índice avaliado.
- Como verificar: um teste confere que a collection nunca tem vetores de dois perfis e que a consulta usa o embedder da collection; `consultas` sempre tem a versão do perfil de indexação.
