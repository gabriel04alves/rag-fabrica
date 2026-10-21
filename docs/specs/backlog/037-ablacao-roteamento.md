# SPEC-037: Ablação do roteamento de consultas

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF19, RF08, RNF03
- **CBBs:** B2, Avaliação
- **ADRs relacionados:** ADR-0004, ADR-0025 (a propor)
- **Depende de:** SPEC-036, SPEC-004 (com a coluna `fonte_esperada`)
- **Marco:** Bônus
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Medir no mesmo golden, com o índice congelado e o mesmo `responder` (RF19), se o roteamento de consultas (SPEC-036) melhora o contexto recuperado, e concluir se ele fica, sai ou se o resultado é inconclusivo. Um resultado negativo também vale na DSR.

## Fora do escopo

- Mudar o golden além da coluna `fonte_esperada`.
- Mudar o roteador para melhorar o resultado durante a ablação.
- Comparar modelos ou embedders.

## Pronto quando

- [ ] A CLI de avaliação roda o golden com `ROTEAMENTO_ATIVO` desligado e ligado, com o mesmo índice congelado e as mesmas versões fixadas de modelo e de RAGAS (comando).
- [ ] A acurácia do roteador contra `fonte_esperada` é calculada, com a matriz de confusão das três rotas (teste do cálculo).
- [ ] O RAGAS mede context precision, context recall, faithfulness e answer relevancy nos dois modos (rodada registrada).
- [ ] A latência média por pergunta sai nos dois modos (rodada registrada).
- [ ] Os resultados saem desagregados por tipo de pergunta (categoria do golden e `fonte_esperada`).
- [ ] Um relatório curto em `docs/` traz a tabela comparativa e a conclusão: mantém, descarta ou inconclusivo. Sem ganho, a flag fica desligada.
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Preenchido pelo `/plano`.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Leitura de `fonte_esperada` e acurácia do roteador
- [ ] Rodada nos dois modos
- [ ] Desagregação e relatório

## Verificação

Preenchida pelo `/verificar`.

## Revisão acadêmica

Preenchida pelo `/revisar`.

## Desvios e notas
