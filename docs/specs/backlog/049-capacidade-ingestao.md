# SPEC-049: Capacidade de ingestão em repositórios grandes e dimensionamento do servidor da Fábrica

- **Status:** Rascunho
- **Tipo:** test
- **Requisitos:** RNF02, RNF07, RNF09; toca RF02 e RF03
- **CBBs:** C1, Suporte
- **ADRs relacionados:** ADR-0003, ADR-0012, ADR-0023, ADR-0027
- **Depende de:** SPEC-048 (mede o código que será congelado)
- **Marco:** Avaliação (cerca de 2026-11-08, a confirmar com o orientador), antes da rodada da SPEC-010
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Medir quanto custa ingerir e consultar repositórios grandes, já que até aqui só os pequenos foram ingeridos, e projetar a operação com os 46 repositórios no servidor da Fábrica. Sai daqui um relatório de capacidade e um guia de operação. Se a máquina local não aguentar um repositório grande, a falha também é resultado: fica registrada, e a projeção sai das medidas parciais. Pedido do humano no roadmap de 2026-10-30 (segundo).

## Fora do escopo

- Otimizar a ingestão ou a busca. Um gargalo ou defeito encontrado vira sugestão nesta spec, um `/hotfix` ou uma spec nova.
- Instalar ou configurar o servidor da Fábrica, e o HTTPS (pendência "HTTPS no endereço público").
- Mudar o embedder, o chunking ou o limite de ramos (ADR-0023, ADR-0027).
- Mexer nas collections dos três projetos do golden: a medida usa outros repositórios.
- Rodar a medida durante a rodada da SPEC-010, porque as duas disputariam a CPU.

## Pronto quando

- [ ] O `rag-worker ingerir --estimar` roda nos 46 repositórios da organização, e uma tabela traz os textos a embeddar por repositório, com e sem o limite de 5 ramos em andamento (comando, sem embedding).
- [ ] Dois ou três repositórios grandes são escolhidos pela tabela. Se a organização não tiver um grande o bastante, entra um repositório público externo como teste de carga, com o motivo registrado (passo manual).
- [ ] Na ingestão real de cada um ficam medidos:
  - o tempo total e o de cada etapa (coleta, leitura dos ramos, chunking, embedding, gravação);
  - os textos por segundo do embedder em CPU;
  - o pico de RAM do worker;
  - o disco da camada bruta e do Chroma.
  O comando e a saída ficam no relatório.
- [ ] Com os índices grandes carregados, ficam medidas a latência da busca e do `responder` nos dois modos e a RAM do app, em ao menos 5 perguntas (RNF09).
- [ ] Uma sincronização incremental depois de um commit novo é medida num dos repositórios grandes (RF03).
- [ ] O relatório `docs/arquitetura/capacidade.md` projeta, a partir das medidas, o tempo da ingestão inicial dos 46 repositórios, o disco, a RAM e o custo diário da sincronização. Declara a máquina usada (CPU, RAM, disco) e, se houve falha, a saída real (RNF02).
- [ ] O guia `docs/processo/operacao-servidor.md` traz CPU, RAM e disco mínimos, a ordem da ingestão inicial pela fila, a janela da agenda de sincronização, a RAM dos dois processos com o embedder e o backup do volume `dados` (RNF07).
- [ ] O dado de RAM fica anotado na pendência "RAM do embedder local", sem decidi-la.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Estimativa nos 46 repositórios e escolha dos grandes
- [ ] Instrumento de medida (tempo por etapa, pico de RAM, disco), sem mudar comportamento
- [ ] Ingestão e consulta medidas nos grandes
- [ ] Sincronização incremental medida
- [ ] Relatório de capacidade e guia de operação

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- Criada no roadmap de 2026-10-30 (segundo). Cabe enquanto o humano monta o golden (SPEC-004).
- O progresso da SPEC-029 já grava etapa e textos embeddados. O `/plano` decide se basta para o tempo por etapa ou se o resultado do job ganha os tempos. Medir o pico de RAM por fora (`/usr/bin/time -v` ou `docker stats`) não muda o código.
- Rende para o texto: a viabilidade operacional do artefato (RNF07), a justificativa da collection por repositório (ADR-0003) e do limite de ramos pela poupança medida (pendência "Limite de 5 ramos e relatório da rodada").
