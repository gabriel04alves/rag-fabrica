# SPEC-010: Modo avaliação: rodada congelada e retomável nas quatro configurações

- **Status:** Abandonada (2026-11-22): absorvida pelas [SPEC-057](../backlog/057-avaliacao-implementada.md) (implementação contra saídas falsas) e [SPEC-058](../backlog/058-rodada-e-resultados.md) (rodada e resultados), por pedido do humano no roadmap de 2026-11-22 (segundo)
- **Tipo:** feat
- **Requisitos:** RF19, RNF03
- **CBBs (KM):** B3, B5, Avaliação
- **ADRs relacionados:** ADR-0003, ADR-0004, ADR-0005, ADR-0028, [ADR-0025](../../adr/0025-modo-multiagente-implementacao-propria.md) e [ADR-0026](../../adr/0026-resposta-aberta-com-atribuicao-de-origem.md) (Propostos)
- **Depende de:** SPEC-004, `pendência: Calibração do limiar sem vazamento`, `pendência: "RAG sem A3" no modo multiagente`, `pendência: Gerador final igual entre as configurações`
- **Marco:** Avaliação (cerca de 2026-11-08, a confirmar com o orientador)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Uma CLI de avaliação roda o golden pelo mesmo `responder` do app, com histórico vazio, índice conferido, perfil e modelos fixos e o worker parado. Ela guarda as respostas, os trechos de cada agente, o plano e as etapas de cada rodada. O RAG agêntico é o artefato avaliado. As métricas ficam nas SPEC-031, 011 e 012.

| Configuração | Índice consultado | O que demonstra |
| --- | --- | --- |
| Base | Nenhum: LLM puro | O chat genérico que o artefato precisa superar |
| RAG agêntico | Projeto certo, todas as classes | O artefato (KM B5) |
| RAG agêntico sem A3 | Projeto certo, sem a classe A3 | O resultado central |
| Cruzado | Collections de outro projeto | Segregação (KM B3) e controle de assimetria de corpus |

Repetições (decisão do humano, roadmap de 2026-10-30, segundo): as quatro configurações rodam uma vez, e o RAG agêntico e o sem A3 rodam mais duas, para a dispersão e o RF19.

## Fora do escopo

- Métricas sem juiz (SPEC-031), com juiz (SPEC-011) e por CBB (SPEC-012).
- A configuração RAG simples e a comparação entre os modos: o agêntico é o artefato, e a justificativa de desempenho vem da literatura (SPEC-037 abandonada).
- Bloquear jobs durante a rodada: o congelamento é conferido, não imposto (abaixo).
- Avaliação com bolsistas.

## Pronto quando

- [ ] Um comando novo da CLI de avaliação roda as configurações pelo mesmo `responder`, com histórico vazio. "Sem A3" segue a regra da pendência; a proposta é desligar o agente do porquê, a linha do tempo e a revalidação A3. "Cruzado" consulta as collections de outro projeto (teste).
- [ ] Congelamento conferido: a rodada não começa com job pendente ou em execução. Ela grava no início e confere no fim os SHAs de cada repositório, o escopo de documentos (id, versão e hash) e a versão do perfil. Uma divergência marca a rodada como inválida (RF19, teste).
- [ ] A versão do perfil fica fixada, sem fallback, com o limiar decidido na pendência. Se a política de resposta da versão não for vazia, o texto dela vai para o registro (pendência "Política não vazia na rodada"; teste).
- [ ] Ficam guardados as respostas brutas, os trechos recuperados por agente, o plano, as etapas e o mapa e a linha do tempo, quando entraram como contexto fixo, separados dos trechos (pendência "Mapa no registro da consulta").
- [ ] O registro da rodada lista:
  - os SHAs, os ramos indexados com a classe e a data de coleta das issues e dos PRs;
  - os repositórios do escopo de cada pergunta;
  - a versão do perfil e o mapa papel → modelo;
  - as versões das bibliotecas e o hash das instruções.
  (RNF03; pendências "Comportamento fixo sem registro", "Data de coleta das discussões", "Escopo do golden e da rodada" e "Limite de 5 ramos e relatório da rodada".)
- [ ] A rodada pode ser retomada. Uma pergunta que falha por cota ou sobrecarga fica pendente e é refeita na execução seguinte, com os mesmos modelos. `--estimar` mostra as chamadas previstas por modelo antes de rodar (teste com gerador falso).
- [ ] Cada consulta grava a origem, chat ou avaliação, e as da avaliação ficam fora do painel de uso (pendência "Campos que faltam em `consultas`"; teste).
- [ ] A CLI só lê o Chroma (contrato do import-linter).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Configurações como parâmetros do `responder`, com a exclusão de classe
- [ ] Conferência do congelamento no início e no fim
- [ ] Execução retomável, estimativa e armazenamento das saídas
- [ ] Origem da consulta e registro da rodada
- [ ] Execução da rodada (passo manual, em segundo plano)

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- Revisão da SPEC-038 (2026-10-24), decidido pelo humano: a configuração Base não recebe o mapa do repositório; continua sendo o LLM sem contexto. O mapa é contexto fixo só das configurações com RAG.
- O índice avaliado usa o EmbeddingGemma 2 (ADR-0023). A SPEC-033 foi abandonada: o embedder fica justificado pela literatura, sem checagem de não regressão. Reindexar com outro embedder depois da rodada invalida a comparação.
- A busca híbrida (SPEC-020) e a persona (SPEC-040) foram abandonadas e não entram na rodada, que usa o estilo didático, o padrão da SPEC-039.
- Roadmap de 2026-10-30 (segundo):
  - a configuração RAG simples saiu, e as repetições passaram de 3 completas para 1 completa mais 2 do agêntico e do sem A3;
  - o congelamento passou a ser conferido (SHAs no início e no fim, sem jobs ativos, worker parado) em vez de imposto pela fila, o que cobre o aceite do RF19 com menos código;
  - o critério do golden com 50 perguntas saiu: o tamanho é do humano (SPEC-004).
- Custo estimado: cerca de 9 chamadas por pergunta nas quatro configurações (Base 1, agêntico 5, sem A3 cerca de 4, Cruzado cerca de 2, mas o Cruzado tende à abstenção), mais as duas repetições. Com as cotas gratuitas, de 1 a 2 dias; por isso a rodada pode ser retomada.
- RAM: a CLI carrega o embedder, como o app e o worker (pendência "RAM do embedder local"). Rodar a avaliação com o app e o worker parados.
- Recomenda-se que o commit da rodada seja uma tag (`/release` depois da SPEC-048).
