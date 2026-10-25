# SPEC-004: Golden: formato, validador, teste do A3 e primeiras perguntas

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF08
- **CBBs:** B2, Avaliação
- **ADRs relacionados:** ADR-0004
- **Depende de:** SPEC-002, SPEC-003, SPEC-024, `pendência: Golden`, `pendência: RF08`
- **Marco:** Avaliação (2026-11-05)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O golden ganha formato fixo e um validador que confere cada pergunta contra o catálogo, e as primeiras perguntas são escritas sobre os três projetos escolhidos na interface. Isso destrava a avaliação, que é o caminho crítico.

## Fora do escopo

- Rodar a avaliação e calcular métricas (SPEC-010, SPEC-031 e SPEC-011).
- Completar as 50 perguntas: o golden cresce até a SPEC-010.
- Gerar perguntas automaticamente: toda pergunta é escrita ou revisada pelo humano.

## Pronto quando

- [ ] Os três projetos escolhidos na interface e o resultado do teste do A3 (30 ou mais, 10 a 30, ou menos de 10 issues e PRs que explicam decisões) ficam registrados, com a consequência para a distribuição das perguntas (passo manual).
- [ ] O golden é um JSONL versionado no repositório, uma pergunta por linha, com id, projeto, categoria, pergunta, resposta de referência e ativos de referência.
- [ ] Os ativos de referência ficam no nível do ativo (caminho e intervalo de linhas, número da issue ou do PR, documento e página), nunca no id do chunk. Um arquivo é identificado pelo caminho: qualquer versão dele, de qualquer ramo, conta como acerto (revisão da SPEC-024).
- [ ] Um comando de validação rejeita linha fora do esquema, categoria desconhecida e ativo de referência que não existe no catálogo, apontando a linha (teste).
- [ ] O validador mostra a distribuição por projeto e por categoria (A1, A2, A3, A5 e abstenção). A categoria A3 tem 2 ou 3 perguntas de histórico, com a linha do tempo como ativo de referência, entre elas "Qual o histórico do projeto?" (pendência "Perguntas de histórico no golden").
- [ ] O golden tem ao menos 15 perguntas validadas pelo humano.
- [ ] Um conjunto de calibração do limiar, separado do golden e sem perguntas em comum, tem perguntas legítimas e fora do domínio em mais de um projeto; o validador recusa sobreposição com o golden (pendência "Calibração do limiar sem vazamento", revisão da SPEC-007; teste).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Registro dos projetos escolhidos e do teste do A3
- [ ] Esquema do golden e leitura no núcleo
- [ ] Comando de validação
- [ ] Primeiras perguntas, escritas com o humano

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- **Roadmap de 2026-10-18 (ADR-0017):** passa a depender da SPEC-024, porque os ativos de referência podem estar em arquivos que só existem fora do ramo padrão.

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
- Roadmap de 2026-10-25 (segundo): o golden não depende do modo. As mesmas perguntas avaliam o modo agêntico e o simples (SPEC-010), e as referências ficam no nível do ativo. Por isso começa já, em paralelo com a lapidação (SPEC-042 e 044). Ganhou as perguntas de histórico no critério da distribuição.
