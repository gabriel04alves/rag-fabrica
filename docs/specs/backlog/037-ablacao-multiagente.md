# SPEC-037: Ablação do modo multiagente

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF19, RF08, RNF03, RNF09
- **CBBs:** B2, C4, Avaliação
- **ADRs relacionados:** ADR-0004, ADR-0025 (a propor)
- **Depende de:** SPEC-039, SPEC-004, SPEC-011, SPEC-031
- **Marco:** Bônus
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Medir no mesmo golden, com o índice congelado e o mesmo `responder` (RF19), se o modo multiagente (SPEC-039) melhora a resposta em relação ao modo atual, e a que custo em chamadas, tokens e latência. A conclusão diz se o modo fica, sai ou se o resultado é inconclusivo. Um resultado negativo também vale na DSR.

Substitui a ablação do roteamento de consultas (roadmap de 2026-10-25).

## Fora do escopo

- Mudar o golden para favorecer um dos modos.
- Mudar o orquestrador ou os agentes para melhorar o resultado durante a ablação.
- Comparar modelos ou embedders.

## Pronto quando

- [ ] A CLI de avaliação roda o golden com `MODO_MULTIAGENTE` desligado e ligado, com o mesmo índice congelado e as mesmas versões fixadas de modelo e de RAGAS (comando).
- [ ] O RAGAS mede context precision, context recall, faithfulness e answer relevancy nos dois modos (rodada registrada).
- [ ] As métricas sem juiz da SPEC-031 (recuperação no nível do ativo e abstenção) saem nos dois modos (rodada registrada).
- [ ] As classes recuperadas por categoria de pergunta (C4) saem nos dois modos, para ver se as perguntas de "por quê" passam a trazer mais A3 (teste do cálculo).
- [ ] Chamadas ao LLM, tokens e latência média por pergunta saem nos dois modos (rodada registrada).
- [ ] Os resultados saem desagregados pela categoria do golden (A1, A2, A3, A5 e abstenção).
- [ ] Um relatório curto em `docs/` traz a tabela comparativa e a conclusão: mantém, descarta ou inconclusivo. Sem ganho, a flag fica desligada.
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Preenchido pelo `/plano`.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Rodada nos dois modos
- [ ] Classes por categoria, chamadas, tokens e latência
- [ ] Desagregação e relatório

## Verificação

Preenchida pelo `/verificar`.

## Revisão acadêmica

Preenchida pelo `/revisar`.

## Desvios e notas

- Comparar o modo atual com o multiagente só é possível depois que a SPEC-039 atualizar a decisão da skill "nenhuma comparação entre RAG e agentes".
