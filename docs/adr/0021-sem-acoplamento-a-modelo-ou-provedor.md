# ADR-0021: Não acoplar a aplicação a um modelo nem a um provedor de embedding ou de geração

- **Status:** Aceito (2026-10-18)
- **Data:** 2026-10-18
- **Requisitos:** RNF01, RNF03, RF09, RF19
- **Origem:** pedido do humano na verificação da [SPEC-024](../specs/ativas/024-todos-os-ramos.md), em 2026-10-18, depois da troca do `gemini-embedding-001` pelo `gemini-embedding-2` (ADR-0020). Generaliza o [ADR-0005](0005-portas-e-adaptadores.md) e é a regra que o [ADR-0018](0018-geracao-com-fallback-entre-provedores.md) e o [ADR-0019](0019-embedder-trocavel-por-perfil-de-indexacao.md) implementam.

## Contexto

- Em um dia, as cotas gratuitas da Gemini acabaram duas vezes: a de geração no chat e a de embeddings na ingestão. A troca de modelo de embedding (ADR-0020) foi rápida porque o núcleo só conhece a porta `Embedder`.
- O desacoplamento ainda é incompleto:
  - o modelo de embedding é uma constante no adaptador (`MODELO_EMBEDDING` em `adaptadores/gemini.py`), e trocá-lo é mudar código;
  - o gerador vem do `.env` (`GEMINI_MODELO_GERADOR`), mas só da Gemini;
  - a composição só sabe montar adaptadores da Gemini.
- O humano quer que a aplicação não dependa de um modelo nem de um provedor específico, e que uma interface permita trocá-los.

## Decisão

A aplicação não fica acoplada a um modelo nem a um provedor de embedding ou de geração. A troca acontece por uma interface, sem mudar o núcleo.

- O núcleo (`dominio/`, `aplicacao/`, `portas/`) só conhece as portas `Embedder` e `Gerador`. Nenhum nome de modelo ou de provedor aparece nele, e o import-linter continua impedindo SDK de provedor no núcleo.
- Provedor é adaptador: um provedor novo é um adaptador novo das mesmas portas, sem mudar caso de uso.
- Modelo é configuração: o adaptador recebe o modelo e a dimensão de fora, e a composição os lê da configuração. Hoje a configuração é o `.env`; com as SPEC-026 e SPEC-027, é o perfil versionado que o admin edita.
- O que identifica o embedder (provedor, modelo, dimensão e prefixo de tarefa) entra no nome da collection e no registro da consulta (RNF03), e a consulta só usa uma collection gerada pelo mesmo embedder.
- Reprodutibilidade continua acima da troca: a avaliação congela o modelo de embedding e o gerador antes da SPEC-010 (RF19, ADR-0004).

## Alternativas consideradas

- **Manter o modelo fixo em constante, como no ADR-0010:** simples, mas cada troca é uma mudança de código e uma entrega, como aconteceu na SPEC-024.
- **Uma biblioteca de abstração de provedores (LiteLLM, LangChain):** troca de provedor sem escrever adaptador, mas traz dependência grande e uma segunda camada de abstração sobre as portas. As portas já fazem esse papel.

## Consequências

- Trocar de modelo passa a ser configuração, e trocar de provedor, um adaptador; o caso de uso não muda.
- Lacunas até as SPEC-026 e SPEC-027: o modelo de embedding como constante no adaptador e a composição só com a Gemini. Uma spec nova não deve acrescentar acoplamento desses tipos.
- Como verificar: o import-linter mantém o núcleo sem SDK de provedor; nenhum nome de modelo aparece em `dominio/`, `aplicacao/` e `portas/`; um teste confere que a consulta recusa collection de outro embedder (já existe no `responder`).
