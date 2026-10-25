# SPEC-010: Modo avaliação: rodada congelada nas quatro configurações

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF19, RNF03
- **CBBs:** B2, B3, Avaliação
- **ADRs relacionados:** ADR-0003, ADR-0004, ADR-0005
- **Depende de:** SPEC-004, SPEC-006, SPEC-007, SPEC-008, SPEC-032, SPEC-033, SPEC-038, SPEC-025, SPEC-020 (ou o adiamento dela registrado), `pendência: Gerador`, `pendência: Calibração do limiar sem vazamento`
- **Marco:** Avaliação (2026-11-01)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Uma CLI de avaliação roda o golden nas quatro configurações (Base, RAG, RAG sem A3 e Cruzado) pelo mesmo `responder` do app, com índice congelado, perfil fixo e sincronização pausada, e guarda as respostas e os contextos de cada rodada. As métricas sem juiz ficam na SPEC-031, dividida desta no roadmap de 2026-10-20.

## Fora do escopo

- Métricas sem juiz: recuperação, abstenção, latência e reprodutibilidade (SPEC-031).
- Métricas com juiz (SPEC-011).
- Métricas descritivas por CBB e recall do HNSW (SPEC-012).
- Avaliação com bolsistas (SPEC-014 e pendência com o orientador).

## Pronto quando

- [ ] A rodada congela o índice no SHA de cada repositório, fixa uma versão do perfil com o limiar calibrado no conjunto de calibração da SPEC-004, nunca no golden, e recusa jobs de sincronização enquanto dura (RF19, teste).
- [ ] As quatro configurações passam pelo mesmo `responder`, com histórico vazio; "RAG sem A3" é um filtro de classe, e "Cruzado" consulta as collections de outro projeto (teste).
- [ ] Cada configuração roda 3 vezes, e as respostas brutas e os contextos recuperados de cada rodada ficam guardados.
- [ ] O registro da rodada lista os SHAs, a versão do perfil, o modelo gerador, as versões das bibliotecas e o hash do comportamento fixo (instruções do prompt, limite por repositório, histórico e temperatura da reescrita), que também fica em cada consulta (RNF03; pendência "Comportamento fixo sem registro").
- [ ] O golden tem 50 perguntas validadas.
- [ ] Cada consulta grava a origem, chat ou avaliação, e as da avaliação ficam fora do painel de uso (pendência "Campos que faltam em `consultas`").
- [ ] A CLI só lê o Chroma (contrato do import-linter ou teste).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Modo avaliação: congelamento do índice e pausa da sincronização
- [ ] Configurações como parâmetros do `responder`
- [ ] Execução das rodadas e armazenamento das saídas
- [ ] Origem da consulta e registro da rodada

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- Revisão da SPEC-038 (2026-10-24), decidido pelo humano: a configuração Base não recebe o mapa do repositório; continua sendo o LLM sem contexto. O mapa é contexto fixo só das configurações com RAG.

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- Roadmap de 2026-10-21: o índice avaliado usa o embedder congelado pela SPEC-033 (EmbeddingGemma 2, Harrier ou Gemini, ADR-0023). Reindexar com outro embedder depois da rodada invalida a comparação.
