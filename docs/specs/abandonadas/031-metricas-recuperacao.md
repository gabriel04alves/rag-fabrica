# SPEC-031: Métricas sem juiz: recuperação, abstenção, custo, latência e reprodutibilidade

- **Status:** Abandonada (2026-11-22): absorvida pelas [SPEC-057](../backlog/057-avaliacao-implementada.md) (implementação contra saídas falsas) e [SPEC-058](../backlog/058-rodada-e-resultados.md) (rodada e resultados), por pedido do humano no roadmap de 2026-11-22 (segundo)
- **Tipo:** feat
- **Requisitos:** RF19, RF08, RNF03, RNF09
- **CBBs (KM):** B3, B4, B5, Avaliação
- **ADRs relacionados:** ADR-0003, ADR-0004, ADR-0025 (Proposto)
- **Depende de:** SPEC-010, `pendência: RF08`
- **Marco:** Avaliação (cerca de 2026-11-08, a confirmar com o orientador)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O relatório de avaliação ganha as métricas que não precisam de juiz, calculadas das respostas e dos contextos guardados pela SPEC-010: Recall@k, MRR, taxa de abstenção correta, latência, chamadas e tokens, por configuração e por categoria do golden. Sai daqui a primeira versão da tabela de resultados. As métricas de custo descrevem o RAG agêntico; não o comparam com o modo simples.

## Fora do escopo

- Executar as rodadas (SPEC-010).
- Métricas com juiz (SPEC-011) e por CBB (SPEC-012).
- Comparar o modo simples com o agêntico (SPEC-037 abandonada).
- Testes estatísticos: os resultados são descritivos.

## Pronto quando

- [ ] As métricas são calculadas das saídas guardadas da rodada, sem chamar o LLM nem o Chroma de novo (teste).
- [ ] O relatório traz Recall@k e MRR no nível do ativo, com qualquer versão do mesmo caminho contando como acerto, por configuração e por categoria do golden (RF08, teste).
- [ ] A recuperação avaliada é a união dos trechos dos especialistas, e o relatório traz ao lado o tamanho efetivo desse conjunto (teste).
- [ ] A taxa de abstenção correta sai separada por `origem_abstencao` (`limiar`, `modelo` e `politica`, que não conta como abstenção correta nem como erro), nas perguntas `abstencao` e no Cruzado (pendência "Origem `politica` na abstenção correta"; teste).
- [ ] O relatório traz a latência média e o p95, as chamadas ao LLM e os tokens por configuração e por papel (`consultas_etapas`), e a meta do RNF09 fica registrada a partir deles (teste do cálculo).
- [ ] O relatório traz as falhas do modo agêntico: quedas para o modo simples por plano inválido, respostas sem verificação, revalidações e a parte da resposta com `[geral]` (`marcas_gerais`) (teste do cálculo).
- [ ] As duas repetições do agêntico e do sem A3 reproduzem as métricas dentro da dispersão, com média e desvio no relatório (RF19; passo descrito na Verificação).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Leitura das saídas guardadas da rodada
- [ ] Recall@k, MRR e abstenção correta por configuração e categoria
- [ ] Custo, latência e falhas do modo agêntico
- [ ] Relatório e passo de reprodução

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- Roadmap de 2026-10-25 (segundo): saiu a comparação com e sem `BUSCA_HIBRIDA`; entrou o tamanho efetivo do conjunto recuperado no modo agêntico.
- Roadmap de 2026-10-30 (segundo): a SPEC-033 foi abandonada, e a função de Recall@k e MRR nasce aqui. Da SPEC-037 (abandonada) vieram o custo por papel e as falhas do modo agêntico, como descrição do artefato. O modelo de cada etapa se mede por `consultas_etapas.modelo`, não por `consultas.modelo` (pendência "Modelo da consulta e modelo das etapas"). Pode ser escrita enquanto a rodada roda, contra saídas falsas.
