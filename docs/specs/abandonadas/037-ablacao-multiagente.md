# SPEC-037: Comparação entre o modo simples e o agêntico: qualidade, custo e agentes por categoria

- **Status:** Abandonada (2026-10-30: decisão do humano, o RAG agêntico é o artefato e a justificativa de desempenho vem da literatura; custo e falhas do modo agêntico foram para a SPEC-031, e os agentes por categoria para a SPEC-012)
- **Tipo:** feat
- **Requisitos:** RF19, RF08, RNF03, RNF09
- **CBBs:** B2, C4, Avaliação
- **ADRs relacionados:** ADR-0004, [ADR-0025](../../adr/0025-modo-multiagente-implementacao-propria.md) e [ADR-0026](../../adr/0026-resposta-aberta-com-atribuicao-de-origem.md) (Propostos)
- **Depende de:** SPEC-010, SPEC-031, SPEC-011
- **Marco:** Avaliação (2026-11-05)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

A partir das saídas da rodada congelada (SPEC-010) e das métricas das SPEC-031 e 011, comparar a configuração RAG agêntico com a RAG simples. A comparação mostra se a orquestração melhora a resposta, a que custo em chamadas, tokens e latência, e se as perguntas de "por quê" passam a acionar o agente do porquê e a trazer a classe A3. A conclusão sustenta, ou não, o modo agêntico como padrão do artefato. Um resultado negativo também vale na DSR.

Reescrita no roadmap de 2026-10-25 (segundo): sai do Bônus para o marco Avaliação, porque o RAG agêntico virou o rumo do projeto, e não roda mais uma rodada própria. As duas configurações rodam na SPEC-010.

## Fora do escopo

- Rodar outra rodada: a SPEC-010 já roda as duas configurações, no mesmo índice congelado.
- Mudar o golden, o orquestrador ou os agentes para melhorar o resultado durante a comparação.
- Ablação por etapa: só a busca por classe com uma chamada, sem os especialistas, sem o verificador. Fica como sugestão, porque custaria mais configurações na rodada.
- Comparar modelos ou embedders.
- Comparar com agentes autônomos (descartada; ver a skill `tcc-rag-fabrica`).

## Pronto quando

- [ ] A comparação lê só as saídas guardadas da rodada e as métricas já calculadas, sem chamar o LLM nem o Chroma (teste).
- [ ] Uma tabela põe lado a lado, nos dois modos, as métricas do RAGAS (SPEC-011) e as sem juiz (SPEC-031), com média e desvio, no total e por categoria do golden (A1, A2, A3, A5 e abstenção) (comando).
- [ ] Custo: chamadas ao LLM, tokens e latência por pergunta nos dois modos, e por papel no modo agêntico, a partir de `consultas_etapas` (teste do cálculo).
- [ ] C4: classes recuperadas e agentes acionados pelo plano, por categoria, nos dois modos (teste do cálculo).
- [ ] Falhas do modo agêntico: quantas perguntas caíram no modo simples por plano inválido, quantas saíram sem verificação e quantas tiveram revalidação, e quanto da resposta veio de `[geral]` (`marcas_gerais`) (teste do cálculo).
- [ ] Um relatório curto em `docs/` traz as tabelas e a conclusão: o agêntico fica como padrão, o simples volta a ser o padrão ou o resultado é inconclusivo.
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Preenchido pelo `/plano`.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Leitura das saídas e das métricas das duas configurações
- [ ] Custo por modo e por papel
- [ ] Classes, agentes e falhas por categoria
- [ ] Relatório e conclusão

## Verificação

Preenchida pelo `/verificar`.

## Revisão acadêmica

Preenchida pelo `/revisar`.

## Desvios e notas

- Comparar o modo atual com o multiagente só é possível depois que a SPEC-039 atualizar a decisão da skill "nenhuma comparação entre RAG e agentes". Feito na SPEC-039: a comparação entre os modos do próprio sistema é permitida.
- Roadmap de 2026-10-25 (segundo): context precision e context recall foram para a SPEC-011, que calcula o RAGAS de todas as configurações. Esta spec só compara.
- Na ordem de corte, se o prazo apertar, ela se reduz à tabela de qualidade e custo, sem a análise de agentes e de falhas por categoria.
