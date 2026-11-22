# SPEC-057: Avaliação implementada contra saídas falsas: golden, rodada congelada, métricas sem juiz e com juiz, relatório de uso

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF08, RF19, RNF03, RNF09; toca RF16 (origem da consulta) e RF17 (leitura dos votos no relatório de uso)
- **CBBs (KM):** A4, B3, B4 (provisório), B5, Avaliação
- **ADRs relacionados:** ADR-0003, ADR-0004, ADR-0005, ADR-0028, [ADR-0025](../../adr/0025-modo-multiagente-implementacao-propria.md) e [ADR-0026](../../adr/0026-resposta-aberta-com-atribuicao-de-origem.md) (Propostos)
- **Depende de:** `pendência: Gerador final igual entre as configurações`, `pendência: Juiz do RAGAS` (só a escolha do modelo; as restrições estão decididas)
- **Marco:** Avaliação (cerca de 2026-12-05, a confirmar com o orientador)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Todo o código da avaliação fica pronto e testado contra saídas falsas, para que a rodada real (SPEC-058) comece logo depois do fechamento do formulário, por volta de 2026-12-01. Entram a leitura e a validação do golden, a CLI que roda as quatro configurações pelo mesmo `responder` do app, as métricas sem juiz, as métricas com o juiz do RAGAS e o relatório de uso do estudo naturalístico.

Absorve as antigas SPEC-004 (golden), 010 (modo avaliação), 031 (métricas sem juiz) e 011 (métricas com juiz), abandonadas no roadmap de 2026-11-22 (segundo). Os detalhes que continuam valendo estão nelas e nas pendências citadas abaixo.

### A avaliação tem dois resultados

| Resultado | Instrumento | Onde |
| --- | --- | --- |
| Naturalístico | Questionário aos membros da Fábrica (fora do software) e registros de uso (`consultas` e `feedback`) da versão de teste em 12 projetos | O relatório de uso desta spec, rodado sobre a cópia da SPEC-058 |
| Técnico | Golden de 50 perguntas do autor em dois projetos, Painel e Fabroku: 12 de A1, 12 de A2, 16 de A3, 5 de A5 e 5 de abstenção | A rodada e as métricas desta spec, rodadas na SPEC-058 |

### Configurações (uma rodada, sem repetições)

| Configuração | Índice consultado | Papel no texto (guia de conceitos, seção 6.1) |
| --- | --- | --- |
| Base | Nenhum, nem o mapa | Piso de referência |
| RAG agêntico | Projeto da pergunta, todas as classes | O artefato avaliado |
| Agêntico sem A3 | Projeto da pergunta, sem o especialista do porquê, sem a classe A3 (issues, PRs, commits) e sem a revalidação A3; a linha do tempo fica | Resultado central: ablação da classe Decisão e do seu caminho, com os fatores confundidos |
| Cruzado | As perguntas do Painel vão ao escopo do Fabroku, e as do Fabroku ao do Painel, com os documentos do outro projeto | Controle negativo: segregação (KM B3) e abstenção |

O resultado central é a diferença entre o RAG agêntico e o sem A3 nas perguntas de A3.

## Fora do escopo

- Rodar a avaliação contra o índice real, a cópia dos dados do teste e a coleta dos resultados (SPEC-058).
- Repetições da rodada e a dispersão entre elas (decisão do humano; limitação do RF19 declarada na SPEC-058).
- Calibrar o limiar: vale o do perfil atual, declarado como limitação.
- Métricas por CBB (SPEC-012, primeiro corte).
- Context precision, context recall e relevância da resposta (motivos na antiga SPEC-011).
- Bloquear jobs durante a rodada: o congelamento é conferido, não imposto.
- Testes estatísticos: os resultados são descritivos.
- Escrever ou corrigir perguntas do golden; a spec só lê, valida e aponta.

## Pronto quando

- [ ] **Leitura do golden.** O esquema fica no núcleo. A leitura do JSONL recusa linha fora dele, `id` repetido e categoria desconhecida, apontando a linha. Ela aceita `ramo`, `esperado` e `diretorio` opcional no ativo de autoria, e resolve o SHA curto por prefixo, recusando prefixo ambíguo. O golden do humano sai de `docs/eval/golden.jsonl` para `avaliacao/golden.jsonl` e passa na leitura, com a distribuição por projeto e por categoria (teste).
- [ ] **Validador contra o catálogo.** Um comando confere cada ativo de referência contra o catálogo do índice: caminho em algum ramo, issue, PR, commit por prefixo, período da linha do tempo e diretório de autoria. Com `esperado = fora_do_indice`, o ativo do ramo pode faltar (teste com catálogo falso).
- [ ] **CLI de avaliação.** Um comando roda as quatro configurações acima, uma vez, pelo mesmo `responder` do app, com histórico vazio, a versão do perfil fixada e sem fallback entre modelos (RF19, ADR-0028). Ele aplica a regra do sem A3 e a troca de escopo do Cruzado da tabela, e a Base não recebe índice nem mapa (teste com gerador falso).
- [ ] **Congelamento conferido.** A rodada não começa com job pendente ou em execução. Ela grava no início e confere no fim os SHAs de cada repositório, o escopo de documentos (id, versão e hash) e a versão do perfil, e uma divergência a marca como inválida. O limiar do perfil fica registrado, e o texto da política vai para o registro se não for vazio (teste).
- [ ] **Registro da rodada (RNF03).** Grava o SHA do commit do código avaliado, os SHAs e os ramos indexados com a classe, a data de coleta das issues e dos PRs, os repositórios do escopo de cada pergunta, a versão do perfil e o mapa papel → modelo, o hash das instruções, as versões das bibliotecas e os parâmetros do HNSW (teste).
- [ ] **Saídas guardadas e retomada.** Ficam guardados a resposta bruta, os trechos recuperados por agente, o plano e as etapas. O mapa e a linha do tempo, quando entram como contexto fixo, ficam separados dos trechos. Uma pergunta que falha por cota ou sobrecarga fica pendente e é refeita na execução seguinte, com os mesmos modelos. `--estimar` mostra as chamadas previstas por modelo (teste).
- [ ] **Origem da consulta.** Cada consulta grava a origem, chat ou avaliação, e as da avaliação ficam fora do painel de uso (teste).
- [ ] **Métricas sem juiz.** São calculadas das saídas guardadas, sem chamar o LLM nem o Chroma (teste com saídas falsas):
  - Recall@k e MRR no nível do ativo, por configuração e por categoria. Qualquer versão do mesmo caminho conta como acerto. A linha do tempo conta pela presença no contexto fixo. A autoria conta com algum ativo A5 do repositório ou, havendo `diretorio`, do diretório. O tamanho efetivo do conjunto recuperado vai ao lado.
  - Taxa de abstenção correta separada pela origem (`limiar` e `modelo`; `politica` não conta como acerto nem como erro), nas perguntas de abstenção, no Cruzado e nos casos com `esperado`: `fora_do_indice` acerta com o aviso, e `em_andamento`, com o rótulo.
  - O campo `esperado` prevalece sobre a categoria na pontuação.
  - Latência média e p95, chamadas ao LLM e tokens por configuração e por papel (`consultas_etapas`).
- [ ] **Juiz do RAGAS.** O RAGAS fica fixado no lock (ADR-0004). O juiz fica fora do mapa de papéis da rodada, com temperatura 0 e prompt congelado, e os três ficam registrados (teste que recusa juiz igual a algum papel). Antes do juiz da fidelidade, saem as frases com `[geral]`, o bloco mermaid e a nota fixa de ramo em andamento, e o relatório registra quanto saiu de cada resposta. O juiz recebe os trechos de todos os agentes mais o contexto fixo (teste).
- [ ] **Relatório.** Traz a fidelidade nas configurações com contexto e a correção factual nas quatro, no total e por categoria, com o RAG agêntico contra o sem A3 nas perguntas de A3 em destaque. Os julgamentos ficam em cache por pergunta, resposta, contexto e versão do juiz; recalcular o relatório não chama o LLM (teste).
- [ ] **Relatório de uso do estudo naturalístico.** Um comando lê uma cópia do `catalogo.db` num período e traz as consultas de origem chat por projeto, os usuários distintos pelo pseudônimo, a abstenção por origem, as respostas avaliadas e a taxa de votos positivos. Não mostra o texto das perguntas nem dos comentários (RNF04, decisão da SPEC-013; teste com banco falso).
- [ ] O `docs/arquitetura/dados.md` registra o golden, as rodadas, os julgamentos e os relatórios (pendência "`dados.md` e a avaliação"). A CLI só lê o Chroma (contrato do import-linter), `uv run lint-imports` passa (RNF01) e os testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Decidir com o humano o gerador da Base (pendência "Gerador final igual entre as configurações") e o modelo do juiz
- [ ] Esquema, leitura e validador do golden; mover o golden para `avaliacao/`
- [ ] Configurações como parâmetros do `responder` (sem A3 e Cruzado)
- [ ] Congelamento conferido, registro da rodada e origem da consulta
- [ ] Execução retomável, estimativa e armazenamento das saídas
- [ ] Métricas sem juiz
- [ ] RAGAS, tratamento da resposta antes da fidelidade e cache
- [ ] Relatório de avaliação e relatório de uso
- [ ] `dados.md` e docs

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- Criada no roadmap de 2026-11-22 (segundo), a pedido do humano, que quis a preparação da avaliação em só duas specs: esta implementa, e a SPEC-058 roda e coleta. Tem 12 critérios, acima dos cerca de 10 da regra, por esse pedido. Se o `/plano` achar grande demais, o corte natural é separar o RAGAS (os dois últimos critérios de métrica).
- Decisões do humano neste roadmap, que fecham pendências: o limiar é o do perfil atual, sem calibração separada; o sem A3 tira o especialista do porquê, a classe A3 e a revalidação, e a linha do tempo fica; `[geral]`, mermaid e a nota de ramo saem antes do juiz da fidelidade; a rodada é única; o golden cobre dois projetos.
- O golden tem duas perguntas de A3 com `esperado` (`painel-a3-008`, `fora_do_indice`; `fabroku-a3-008`, `em_andamento`). Como o `esperado` prevalece, o resultado central fica com 14 perguntas de A3.
- As perguntas de abstenção têm `resposta_referencia` vazia; o `/plano` decide se a correção factual as exclui e as mede só pela abstenção correta.
- Custo previsto na rodada: cerca de 600 chamadas ao LLM (Base 1, agêntico cerca de 5, sem A3 cerca de 4, Cruzado cerca de 2, por pergunta) e de 2 a 4 chamadas do juiz por resposta julgada. O `/plano` estima antes de escolher o juiz.
- Sugestão fora do escopo, da antiga SPEC-031: as falhas do modo agêntico (quedas para o modo simples, respostas sem verificação, revalidações) como descrição do artefato.
- RAM: a CLI carrega o embedder, como o app e o worker. A rodada roda com o app e o worker parados.
