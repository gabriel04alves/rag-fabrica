# SPEC-010: Modo avaliação e métricas de recuperação

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF19, RF08, RNF03
- **CBBs:** B2, B3, Avaliação
- **ADRs relacionados:** ADR-0003, ADR-0004, ADR-0005
- **Depende de:** SPEC-004, SPEC-006, SPEC-007, SPEC-008, `pendência: Gerador`, `pendência: RF08`
- **Marco:** Avaliação (2026-11-01)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Uma CLI de avaliação roda o golden nas quatro configurações (Base, RAG, RAG sem A3 e Cruzado) pelo mesmo `responder` do app, com índice congelado, perfil fixo e sincronização pausada, e calcula as métricas que não precisam de juiz. Sai daqui a primeira versão da tabela de resultados.

## Fora do escopo

- Métricas com juiz (SPEC-011).
- Métricas descritivas por CBB e recall do HNSW (SPEC-012).
- Avaliação com bolsistas (SPEC-014 e pendência com o orientador).

## Pronto quando

- [ ] A rodada congela o índice no SHA de cada repositório, fixa uma versão do perfil e recusa jobs de sincronização enquanto dura (RF19, teste).
- [ ] As quatro configurações passam pelo mesmo `responder`, com histórico vazio; "RAG sem A3" é um filtro de classe, e "Cruzado" consulta as collections de outro projeto (teste).
- [ ] Cada configuração roda 3 vezes, e as respostas brutas e os contextos recuperados de cada rodada ficam guardados.
- [ ] O relatório traz recall@k e MRR no nível do ativo e a taxa de abstenção correta, com média e desvio, por configuração e por categoria do golden (RF08).
- [ ] O relatório lista os SHAs, a versão do perfil, o modelo gerador e as versões das bibliotecas (RNF03).
- [ ] Repetir a rodada reproduz as métricas dentro da dispersão (RF19; passo descrito na Verificação).
- [ ] O golden tem 50 perguntas validadas.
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
- [ ] Métricas sem juiz e relatório

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
