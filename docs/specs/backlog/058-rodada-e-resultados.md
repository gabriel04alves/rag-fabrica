# SPEC-058: Rodada de avaliação e coleta dos resultados: cópia dos dados do teste, ingestão de Painel e Fabroku e relatório

- **Status:** Rascunho
- **Tipo:** chore
- **Requisitos:** RF19, RF08, RNF03, RNF09
- **CBBs (KM):** Avaliação
- **ADRs relacionados:** ADR-0004, ADR-0028, ADR-0033 (Proposto)
- **Depende de:** SPEC-057, fechamento do formulário do estudo com os membros da Fábrica (cerca de 2026-12-01)
- **Marco:** Avaliação (cerca de 2026-12-05, a confirmar com o orientador)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Com o código da SPEC-057 pronto, o ambiente local é preparado e a avaliação roda de verdade. Ao fim da semana de teste, os dados da versão em uso são copiados antes de qualquer reingestão. Os sete repositórios de Painel e Fabroku são ingeridos, e o golden roda nas quatro configurações. O relatório reúne os dois resultados: o naturalístico (registros de uso) e o técnico (golden). É a entrega que leva números ao Cap. 5.

## Fora do escopo

- Mudar o código da avaliação. Um defeito achado aqui volta para uma correção da SPEC-057 ou para uma spec nova.
- Analisar o questionário do estudo, que fica fora do software.
- Medir a fidelidade sobre as consultas reais do teste. A cópia do primeiro critério a permite depois, sem spec.
- Repetir a rodada.
- Fazer deploy no Fabroku durante a semana de teste.

## Pronto quando

- [ ] Ao fim da semana de teste, antes de qualquer reingestão, o Chroma e o `catalogo.db` do Fabroku são copiados. A spec registra a data, o tamanho e o hash de cada cópia, que fica fora do git (passo manual, com os comandos de `docs/processo/operacao-servidor.md`).
- [ ] O relatório de uso roda sobre a cópia, no período do teste, e a saída vai para a Verificação, sem texto de pergunta nem de comentário (comando).
- [ ] Os sete repositórios do golden são ingeridos no ambiente local, no commit registrado da rodada: `fabricaPainel_backEnd`, `fabricaPainel_frontEnd`, `Fabroku_BackEnd`, `Fabroku_FrontEnd`, `Fabroku_Docs`, `Fabroku_CLI` e `Fabroku_Plugin`. Os SHAs e a data de coleta ficam na spec (passo manual com `rag-worker ingerir`).
- [ ] O golden passa no validador contra o índice real, e a saída vai para a Verificação. Uma referência que não bate volta ao humano, sem correção pelo agente (comando).
- [ ] A estimativa (`--estimar`) fica registrada, e a rodada única nas quatro configurações termina válida, com o congelamento conferido no fim (comando).
- [ ] O relatório traz as métricas sem juiz: Recall@k, MRR, abstenção correta por origem, latência, chamadas e tokens. A meta do RNF09 é registrada a partir delas (comando).
- [ ] O relatório traz a fidelidade e a correção factual do RAGAS, com o resultado central em destaque: o RAG agêntico contra o sem A3 nas perguntas de A3 (comando).
- [ ] O relatório e o registro da rodada ficam versionados, sem dado pessoal; as saídas brutas ficam no volume, com o caminho registrado.
- [ ] O relatório declara as limitações:
  - limiar do perfil atual, sem calibração separada;
  - rodada única, sem a dispersão que o aceite do RF19 pede;
  - golden escrito pelo autor, com apoio de IA;
  - dois projetos e amostra pequena, com resultados descritivos;
  - ablação sem A3 que mistura conteúdo e caminho;
  - gerador da Base, se diferente do gerador final do agêntico.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Copiar o Chroma e o `catalogo.db` do Fabroku e registrar os hashes
- [ ] Relatório de uso sobre a cópia
- [ ] Ingestão local dos sete repositórios
- [ ] Validação do golden contra o índice real
- [ ] Estimativa e rodada (em segundo plano, retomável)
- [ ] Métricas sem juiz e com juiz
- [ ] Relatório, limitações e registro na spec

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- Criada no roadmap de 2026-11-22 (segundo), a pedido do humano: a segunda das duas specs da avaliação. A primeira (SPEC-057) implementa; esta roda e coleta.
- O humano não congela as implementações antes da avaliação (a SPEC-048 foi abandonada). A rodada registra o SHA do commit do código avaliado em vez de exigir uma tag. O índice e o perfil continuam conferidos durante a rodada (RF19).
- Riscos: o 401 na ingestão do `Fabroku_BackEnd` (`estado.md`) bloqueia o terceiro critério se continuar; a rodada leva de 2 a 3 dias nas cotas gratuitas; a CLI carrega o embedder, então o app e o worker locais ficam parados durante a rodada.
