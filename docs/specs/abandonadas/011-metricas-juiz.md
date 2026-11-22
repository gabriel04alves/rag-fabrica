# SPEC-011: Métricas com juiz (RAGAS): fidelidade e correção factual

- **Status:** Abandonada (2026-11-22): absorvida pelas [SPEC-057](../backlog/057-avaliacao-implementada.md) (implementação contra saídas falsas) e [SPEC-058](../backlog/058-rodada-e-resultados.md) (rodada e resultados), por pedido do humano no roadmap de 2026-11-22 (segundo)
- **Tipo:** feat
- **Requisitos:** RF19, RNF03
- **CBBs (KM):** B5, Avaliação
- **ADRs relacionados:** ADR-0004
- **Depende de:** SPEC-010, `pendência: Juiz do RAGAS`, `pendência: Conhecimento geral na avaliação`, `pendência: Diagrama no golden e nas métricas`, `pendência: Nota fixa de ramo em andamento e a fidelidade`
- **Marco:** Avaliação (cerca de 2026-11-08, a confirmar com o orientador)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

As respostas guardadas pela SPEC-010 são julgadas com o RAGAS em versão fixada, por um juiz diferente dos modelos da rodada, e o relatório ganha a fidelidade e a correção factual. A correção factual é o que permite comparar o RAG agêntico com a Base e mostrar o efeito de tirar a classe A3.

## Fora do escopo

- Trocar a versão do RAGAS depois da primeira rodada, que exige ADR novo.
- Context precision e context recall: o Recall@k e o MRR da SPEC-031 já medem a recuperação (roadmap de 2026-10-30, segundo).
- Relevância da resposta, que favorece o modelo genérico (`avaliacao.md` da skill). Entra só se o `/plano` mostrar que custa pouco.
- Métricas por CBB (SPEC-012).

## Pronto quando

- [ ] O RAGAS está fixado no lock do uv, e o relatório registra a versão (ADR-0004).
- [ ] O juiz é diferente de todos os modelos dos papéis da rodada, com modelo, prompt e temperatura congelados e registrados (teste que recusa juiz igual a algum deles).
- [ ] O relatório traz a fidelidade para as configurações com contexto e a correção factual para as quatro, no total e por categoria do golden (RF08), com média e desvio onde houve repetição.
- [ ] Os contextos dados ao juiz são os trechos recuperados por todos os agentes, mais o mapa e a linha do tempo quando entraram como contexto fixo, e o relatório declara isso (pendência "Mapa no registro da consulta"; teste).
- [ ] As frases com `[geral]`, o bloco mermaid e a nota fixa de ramo em andamento recebem, antes do juiz da fidelidade, o tratamento decidido nas pendências. O relatório declara a regra e quanto de cada resposta saiu (teste).
- [ ] Os julgamentos ficam em cache por pergunta, resposta, contexto e versão do juiz; recalcular o relatório não chama o LLM de novo (teste).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] RAGAS no lock e adaptador do juiz
- [ ] Tratamento de `[geral]`, mermaid e nota de ramo antes da fidelidade
- [ ] Cache dos julgamentos
- [ ] Métricas com juiz no relatório

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- Roadmap de 2026-10-25 (segundo): o juiz precisa ser diferente de todos os modelos dos papéis, não só do gerador.
- Roadmap de 2026-10-30 (segundo): ficou com a fidelidade e a correção factual; saíram context precision, context recall e relevância da resposta. São quatro configurações, sem a RAG simples. Na ordem de corte, o juiz roda só na rodada completa, sem as repetições.
- Cota: de 2 a 4 chamadas do juiz por resposta. O `/plano` estima o total antes de escolher o juiz.
