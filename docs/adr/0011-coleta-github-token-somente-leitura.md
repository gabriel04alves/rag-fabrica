# ADR-0011: Coletar pela API do GitHub com token somente leitura, mais git

- **Status:** Proposto (assumido, confirmar)
- **Data:** 2026-10-04
- **Requisitos:** RF03, RF13, RNF05
- **Origem:** [especificação](../contexto/2026-10-04-especificacao-artefato-rag.md)

## Contexto

O autor tem acesso de membro à organização. O código vem por git; issues e PRs, pela API.

## Decisão

O worker usa um token do GitHub somente leitura, guardado no `.env`, e `git` para clones e para o `git log` da autoria.

## Consequências

- Um token vazado não permite escrita na organização.
- A política sobre repositórios privados segue pendente (ver `memoria/pendencias.md`).
