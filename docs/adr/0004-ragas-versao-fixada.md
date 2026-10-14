# ADR-0004: Avaliar com RAGAS em versão fixada no lock

- **Status:** Aceito
- **Data:** 2026-10-04
- **Requisitos:** RF08, RF19, RNF03
- **Origem:** [especificação](../contexto/2026-10-04-especificacao-artefato-rag.md)

## Contexto

A avaliação precisa ser reproduzível, e as métricas do RAGAS mudam entre versões.

## Decisão

A avaliação usa RAGAS, com a versão fixada no lock do uv. O juiz é um modelo diferente do gerador, ainda a escolher (ver `memoria/pendencias.md`).

## Consequências

- Atualizar o RAGAS invalida a comparação com rodadas anteriores e exige um ADR novo.
- O relatório de cada rodada registra a versão do RAGAS, o modelo juiz, os SHAs e a versão do perfil.
