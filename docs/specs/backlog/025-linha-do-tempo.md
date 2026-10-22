# SPEC-025: Linha do tempo e perguntas de histórico

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF15, RF12, RF06, RF08 (perguntas da classe A3)
- **CBBs:** B2, C2
- **ADRs relacionados:** ADR-0003, ADR-0009, ADR-0017
- **Depende de:** SPEC-003, SPEC-007
- **Marco:** Melhoria das respostas (2026-10-26)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Perguntas sobre o histórico de um projeto ("como foi o desenvolvimento?", "o que mudou ao longo do tempo?") passam a ter respostas concisas que cobrem o período inteiro, e não só os oito trechos que caem no top-k. Para isso, a ingestão gera uma linha do tempo por repositório, e os trechos da classe A3 chegam datados e em ordem cronológica.

## Fora do escopo

- Agrupar os commits de um PR integrado no ativo do PR; fica como sugestão.
- Resumir com LLM na ingestão: a linha do tempo sai só de regras, para ser reprodutível (RNF03).
- Busca em várias etapas ou laço decidido pelo modelo: isso faria do sistema um agente (regra 1 da skill `tcc-rag-fabrica`).
- Autoria na linha do tempo (SPEC-008).
- Perguntas de histórico como categoria do golden (pendência do RF08).

## Pronto quando

- [ ] A ingestão gera, por repositório, um ativo da classe A3 de linha do tempo, montado só com regras e sem LLM: por mês, a contagem de commits, os títulos dos PRs integrados e as issues abertas e fechadas, com os títulos mascarados (RF15, RF18, teste).
- [ ] A citação da linha do tempo leva a um link clicável do GitHub, a página de commits filtrada pelo período (RF12, teste).
- [ ] Todo chunk da classe A3 tem a data nos metadados, e o rótulo da fonte mostra a data, como "PR #8, 2024-05-15" (teste).
- [ ] No prompt, os trechos da classe A3 vão em ordem cronológica, e uma regra fixa pede resumo cronológico nas perguntas de histórico (teste).
- [ ] A ablação "sem A3" também tira a linha do tempo, porque ela é da classe A3 (teste).
- [ ] A pergunta "qual o histórico do projeto?" sobre o `fabricaTransparencia` cobre do primeiro ao último mês com commits, citando a linha do tempo (passo manual descrito na Verificação).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Datas nos ativos A3 e nos metadados do chunk
- [ ] Ativo de linha do tempo por repositório, com link do período
- [ ] Rótulo com data e trechos A3 em ordem cronológica no prompt
- [ ] Regra fixa de resumo cronológico
- [ ] Reindexação e passo manual no `fabricaTransparencia`

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- **Origem (roadmap de 2026-10-18):** a verificação da SPEC-003 mostrou que as respostas de histórico acertam, mas só cobrem os oito trechos recuperados. O humano pediu respostas de histórico mais concisas e completas. A linha do tempo segue a ideia de resumos hierárquicos da literatura (RAPTOR) sem LLM na ingestão.
- **Efeito na avaliação:** só aparece nas métricas se o golden tiver perguntas de histórico (pendência do RF08).

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
