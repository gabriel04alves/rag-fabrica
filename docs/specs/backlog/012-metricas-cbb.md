# SPEC-012: Métricas descritivas por CBB e recall do índice

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF15 (acurácia), RF13, RF16
- **CBBs:** C1, C2, B4, C4
- **ADRs relacionados:** ADR-0003, ADR-0004
- **Depende de:** SPEC-010, SPEC-031, `pendência: Passo manual da SPEC-008`
- **Marco:** Avaliação (2026-11-05)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O relatório de avaliação ganha um número medido para cada CBB implementado e o recall do HNSW, o que completa a tabela CBB → métrica do TCC.

## Fora do escopo

- Painel de uso na interface (SPEC-013).
- Testes estatísticos: os resultados são descritivos.

## Pronto quando

- [ ] C1: o relatório traz os ativos capturados por classe e por repositório, separando arquivos (caminhos distintos) de versões de arquivo, mais o número de ramos. As contagens são recalculadas a partir da camada bruta, sem embedding, e gravadas com a rodada, porque a ingestão direta pela CLI só as imprime (revisão da SPEC-024).
- [ ] C2: um comando sorteia uma amostra estratificada por classe para conferência manual e guarda os vereditos, e o relatório traz a acurácia da classificação (RF15).
- [ ] B4: o relatório traz a cobertura de proveniência dos arquivos e o acerto nas perguntas de autoria do golden (RF13).
- [ ] C4: o relatório traz as classes recuperadas por tipo de pergunta, os agentes acionados pelo plano no modo agêntico, a latência e os tokens, a partir de `consultas` e `consultas_etapas` (RF16).
- [ ] O relatório traz o recall do HNSW contra o top-k exato por busca exaustiva, separado do recall da recuperação, com meta acima de 0,95.
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Contagens do C1 e cobertura do B4
- [ ] Amostra e acurácia do C2
- [ ] Analítica do C4 a partir de `consultas`
- [ ] Recall do HNSW

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
- Roadmap de 2026-10-25 (segundo): o C4 ganhou os agentes acionados pelo plano no modo agêntico, o que mostra se as perguntas de "por quê" acionam o agente do porquê. Passou a depender do passo manual da SPEC-008, que mede a base do B4.
