# ADR-0005: Organizar o código em portas e adaptadores, com fronteiras checadas pelo import-linter

- **Status:** Aceito
- **Data:** 2026-10-04
- **Requisitos:** RNF01, RNF05, RF02, RF19
- **Origem:** [especificação](../contexto/2026-10-04-especificacao-artefato-rag.md)

## Contexto

O autor pediu separar interface e núcleo. Há três entradas (app, worker, CLI de avaliação) que precisam do mesmo comportamento, e fornecedores (Chroma, Gemini, GitHub) que podem mudar.

## Decisão

O núcleo contém domínio, casos de uso e portas, e não importa Streamlit, Chroma nem o SDK do Gemini. Cada fornecedor entra por um adaptador. Um módulo de composição lê o `.env` e liga adaptadores às portas. O import-linter falha o build se uma fronteira quebrar.

## Alternativas consideradas

- **Código direto no Streamlit, como na POC:** mais rápido no começo, mas impede testar o núcleo e reutilizá-lo no worker e na CLI.

## Consequências

- Trocar um fornecedor é trocar um adaptador.
- A CLI de avaliação usa o mesmo `responder` do app.
- Há mais arquivos e indireção do que num script único.
- Referências: [Cockburn](https://alistaircockburn.com/Articles/Hexagonal-Architecture), [arc42](https://patterns.arc42.org/patterns/hexagonal/).
