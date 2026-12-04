# SPEC-012: Métricas descritivas por CBB do KM e recall do índice

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF15 (acurácia), RF13, RF16
- **CBBs (KM):** A2, B2, B3, B4
- **ADRs relacionados:** ADR-0003, ADR-0004, ADR-0025 (Proposto)
- **Depende de:** SPEC-058, `pendência: Passo manual da SPEC-008`, `pendência: Definição de KM B4`
- **Marco:** Avaliação (cerca de 2026-12-05, a confirmar com o orientador); primeiro corte
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O relatório de avaliação ganha um número medido para cada CBB implementado, o que completa a tabela CBB → métrica do TCC. O KM B4 mostra se as perguntas de "por quê" acionam o agente do porquê e trazem a classe A3.

## Fora do escopo

- Painel de uso na interface (SPEC-013).
- Testes estatísticos: os resultados são descritivos.
- Comparar os modos simples e agêntico (SPEC-037 abandonada).

## Pronto quando

- [ ] KM B2: o relatório traz os ativos capturados por classe e por repositório, separando arquivos (caminhos distintos) de versões de arquivo, mais o número de ramos. As contagens são recalculadas a partir da camada bruta, sem embedding, e gravadas com a rodada (revisão da SPEC-024).
- [ ] KM B3: um comando sorteia uma amostra estratificada por classe para conferência manual e guarda os vereditos, e o relatório traz a acurácia da classificação (RF15).
- [ ] KM A2: o relatório traz a cobertura de proveniência dos arquivos e o acerto nas perguntas de autoria do golden (RF13).
- [ ] KM B4: o relatório traz, por categoria do golden, as classes recuperadas e os agentes acionados pelo plano, a partir de `consultas` e `consultas_etapas` (RF16).
- [ ] Opcional, primeiro corte: o recall do HNSW contra o top-k exato por busca exaustiva, separado do recall da recuperação, com meta acima de 0,95.
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Contagens do KM B2 e cobertura do KM A2
- [ ] Amostra e acurácia do KM B3
- [ ] Classes e agentes por categoria (KM B4)
- [ ] Recall do HNSW, se houver tempo

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- Roadmap de 2026-10-25 (segundo): o KAM C4 (KM B4) ganhou os agentes acionados pelo plano no modo agêntico. Passou a depender do passo manual da SPEC-008, que mede a base do KAM B4 (KM A2).
- Roadmap de 2026-10-30 (segundo): latência e tokens foram para a SPEC-031, que já os calcula por papel. O recall do HNSW virou opcional e é o primeiro corte. Pode ser escrita enquanto a rodada roda.
- Roadmap de 2026-11-22 (segundo): passou a depender da SPEC-058, que guarda as saídas da rodada (as SPEC-010 e 031 foram absorvidas pelas SPEC-057 e 058), e é o primeiro corte, por decisão do humano. O acerto nas perguntas de autoria (KM A2) já sai do Recall@k da categoria A5 na SPEC-057. Sem esta spec, faltam as contagens do KM B2 e a acurácia da classificação do KM B3. O KM B4 segue a pendência "Definição de KM B4"; pelo guia, a fidelidade e a correção factual nas perguntas de A3 já saem da SPEC-057.
