# SPEC-011: Métricas com juiz (RAGAS)

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF19, RNF03
- **CBBs:** B2, Avaliação
- **ADRs relacionados:** ADR-0004
- **Depende de:** SPEC-010, `pendência: Juiz do RAGAS`
- **Marco:** Avaliação (2026-11-01)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

As respostas guardadas pela SPEC-010 são julgadas com RAGAS em versão fixada, por um juiz diferente do gerador, e o relatório ganha faithfulness, relevância da resposta e correção factual. A correção factual é o que permite comparar o RAG com a Base.

## Fora do escopo

- Trocar a versão do RAGAS depois da primeira rodada, que exige ADR novo.
- Métricas descritivas por CBB (SPEC-012).

## Pronto quando

- [ ] O RAGAS está fixado no lock do uv, e o relatório registra a versão (ADR-0004).
- [ ] O juiz é um modelo diferente do gerador, com modelo, prompt e temperatura congelados e registrados no relatório (teste que recusa juiz igual ao gerador).
- [ ] O relatório traz faithfulness e relevância da resposta para as configurações com contexto, e correção factual para as quatro, com média e desvio das 3 rodadas.
- [ ] Os julgamentos ficam em cache por pergunta, resposta, contexto e versão do juiz; recalcular o relatório não chama o LLM de novo (teste).
- [ ] O relatório sai também por categoria do golden (RF08).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] RAGAS no lock e adaptador do juiz
- [ ] Cache dos julgamentos
- [ ] Métricas com juiz no relatório

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
