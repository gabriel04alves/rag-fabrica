# SPEC-031: Métricas sem juiz: recuperação, abstenção, latência e reprodutibilidade

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF19, RF08, RNF03, RNF09
- **CBBs:** B2, B3, Avaliação
- **ADRs relacionados:** ADR-0003, ADR-0004
- **Depende de:** SPEC-010, `pendência: RF08`
- **Marco:** Avaliação (2026-11-05)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O relatório de avaliação ganha as métricas que não precisam de juiz, calculadas a partir das respostas e dos contextos guardados pela SPEC-010: recall@k, MRR, taxa de abstenção correta e latência, por configuração e por categoria do golden. Sai daqui a primeira versão da tabela de resultados. Veio da divisão da SPEC-010 no roadmap de 2026-10-20.

## Fora do escopo

- Executar as rodadas e congelar índice e perfil (SPEC-010).
- Métricas com juiz (SPEC-011).
- Métricas descritivas por CBB e recall do HNSW (SPEC-012).
- Testes estatísticos: os resultados são descritivos.

## Pronto quando

- [ ] As métricas são calculadas das saídas guardadas da rodada, sem chamar o LLM nem o Chroma de novo (teste).
- [ ] O relatório traz recall@k e MRR no nível do ativo e a taxa de abstenção correta, separada por `origem_abstencao` (limiar ou modelo), com média e desvio, por configuração e por categoria do golden (RF08, teste).
- [ ] No modo agêntico, a recuperação avaliada é a união dos trechos dos especialistas, e o relatório traz ao lado o tamanho efetivo desse conjunto em cada configuração. Assim a comparação com o modo simples não toma mais vagas por busca melhor (teste).
- [ ] O relatório traz a latência média e o p95 por configuração, e por papel no modo agêntico (`consultas_etapas`), e a meta do RNF09 fica registrada a partir delas.
- [ ] Repetir a rodada reproduz as métricas dentro da dispersão (RF19; passo descrito na Verificação).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Leitura das saídas guardadas da rodada
- [ ] Recall@k, MRR e abstenção correta por configuração e categoria
- [ ] Latência média e p95, e a meta do RNF09
- [ ] Relatório e passo de reprodução

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- Roadmap de 2026-10-21: a SPEC-033 cria o cálculo de Recall@k e MRR no módulo de avaliação. Esta spec reaproveita a função em vez de escrever outra.
- Roadmap de 2026-10-25 (segundo): saiu o critério da comparação com e sem `BUSCA_HIBRIDA`, porque a SPEC-020 voltou ao Bônus e não entra na rodada. Entrou o tamanho efetivo do conjunto recuperado no modo agêntico: cada especialista tem as próprias k vagas, e a união pode chegar a 4k trechos, contra k no modo simples.
