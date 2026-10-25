# SPEC-010: Modo avaliação: rodada congelada e retomável nas cinco configurações

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF19, RNF03
- **CBBs:** B2, B3, Avaliação
- **ADRs relacionados:** ADR-0003, ADR-0004, ADR-0005, [ADR-0025](../../adr/0025-modo-multiagente-implementacao-propria.md) e [ADR-0026](../../adr/0026-resposta-aberta-com-atribuicao-de-origem.md) (Propostos)
- **Depende de:** SPEC-004, SPEC-033 (ou o corte registrado), SPEC-039, SPEC-042, SPEC-044 (ou o adiamento registrado), `pendência: Gerador` (mapa de modelos por papel, SPEC-042), `pendência: Calibração do limiar sem vazamento`, `pendência: "RAG sem A3" no modo multiagente`
- **Marco:** Avaliação (2026-11-05)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Uma CLI de avaliação roda o golden pelo mesmo `responder` do app, com índice congelado, perfil e modelos fixos e sincronização pausada, e guarda as respostas, os contextos, o plano e as etapas de cada rodada. O modo agêntico é o artefato avaliado; o modo simples entra como ablação. As métricas ficam nas SPEC-031, 011, 012 e 037.

| Configuração | Modo | Índice consultado | O que demonstra |
| --- | --- | --- | --- |
| Base | — | Nenhum: LLM puro | O chat genérico que o artefato precisa superar |
| RAG agêntico | agêntico | Projeto certo, todas as classes | O artefato (B2) |
| RAG agêntico sem A3 | agêntico | Projeto certo, sem a classe A3 | O resultado central |
| Cruzado | agêntico | Collections de outro projeto | Segregação (B3) e controle de assimetria de corpus |
| RAG simples | simples | Projeto certo, todas as classes | Ablação do modo agêntico (SPEC-037) |

Reescrita no roadmap de 2026-10-25 (segundo), quando o RAG agêntico virou o rumo do projeto. Se o orientador preferir o modo simples como artefato principal, a mesma rodada serve: as duas configurações com todas as classes rodam juntas.

## Fora do escopo

- Métricas sem juiz: recuperação, abstenção, latência e reprodutibilidade (SPEC-031).
- Métricas com juiz (SPEC-011).
- Métricas descritivas por CBB e recall do HNSW (SPEC-012).
- A comparação entre os modos (SPEC-037).
- "Sem A3" e Cruzado no modo simples, e a ablação por etapa do modo agêntico (busca por classe sem LLM, sem verificador): ficam como sugestão.
- Avaliação com bolsistas (SPEC-014 e pendência com o orientador).

## Pronto quando

- [ ] A rodada congela o índice no SHA de cada repositório e o escopo de documentos (id, versão e hash). Ela fixa uma versão do perfil, com o limiar calibrado no conjunto de calibração da SPEC-004 e nunca no golden. Enquanto dura, recusa jobs de sincronização, reingestão e remoção do escopo e mudanças nos documentos dele (RF19, teste).
- [ ] As cinco configurações passam pelo mesmo `responder`, com histórico vazio. "Sem A3" segue a regra decidida na pendência; a proposta é desligar o agente do porquê, a linha do tempo e a revalidação A3. "Cruzado" consulta as collections de outro projeto (teste).
- [ ] Cada configuração roda 3 vezes. Ficam guardados as respostas brutas, os trechos recuperados por agente, o plano, as etapas e o mapa e a linha do tempo, quando entraram como contexto fixo, separados dos trechos.
- [ ] O registro da rodada lista os SHAs, a data de coleta das issues e dos PRs, os repositórios do escopo de cada pergunta, a versão do perfil, o mapa papel → modelo, o estilo da resposta, as versões das bibliotecas e o hash das instruções, que também fica em cada consulta (RNF03; pendências "Comportamento fixo sem registro", "Data de coleta das discussões" e "Escopo do golden e da rodada").
- [ ] A rodada pode ser retomada. Uma pergunta que falha por cota ou sobrecarga fica pendente e é refeita na execução seguinte, com os mesmos modelos e sem fallback (SPEC-042). `--estimar` mostra as chamadas previstas por modelo antes de rodar (teste com gerador falso).
- [ ] O golden tem 50 perguntas validadas.
- [ ] Cada consulta grava a origem, chat ou avaliação, e as da avaliação ficam fora do painel de uso (pendência "Campos que faltam em `consultas`").
- [ ] A CLI só lê o Chroma (contrato do import-linter ou teste).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Modo avaliação: congelamento do índice, dos documentos e do perfil, e pausa da sincronização
- [ ] Configurações como parâmetros do `responder`, com o modo e a exclusão de classe
- [ ] Execução retomável das rodadas, estimativa e armazenamento das saídas
- [ ] Origem da consulta e registro da rodada

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- Revisão da SPEC-038 (2026-10-24), decidido pelo humano: a configuração Base não recebe o mapa do repositório; continua sendo o LLM sem contexto. O mapa é contexto fixo só das configurações com RAG.
- Roadmap de 2026-10-21: o índice avaliado usa o embedder congelado pela SPEC-033 (EmbeddingGemma 2, Harrier ou Gemini, ADR-0023). Reindexar com outro embedder depois da rodada invalida a comparação.
- Roadmap de 2026-10-25 (segundo):
  - passam a ser cinco configurações, com o modo agêntico como artefato e o simples como ablação;
  - a busca híbrida (SPEC-020) voltou ao Bônus e não entra na rodada;
  - a SPEC-043 (classes de ramo e expurgo) vem depois da avaliação, porque muda o índice;
  - a persona (SPEC-040) também vem depois, e a rodada usa o estilo didático, o padrão da SPEC-039.
- Custo estimado: cerca de 650 chamadas de geração por rodada (Base 1, agêntico 5, sem A3 cerca de 4, Cruzado cerca de 2, simples 1, vezes 50 perguntas), perto de 2.000 nas 3 rodadas, mais o juiz da SPEC-011. Com as cotas gratuitas, a rodada leva de 2 a 3 dias; por isso ela pode ser retomada.
- RAM: a CLI carrega o embedder, como o app e o worker (pendência "RAM do embedder local"). Rodar a avaliação com o app parado.
