# SPEC-036: Roteamento de consultas por tipo de fonte

- **Status:** Abandonada (substituída pela SPEC-039, modo multiagente, a pedido do humano no roadmap de 2026-10-25)
- **Tipo:** feat
- **Requisitos:** Bônus; toca RF06, RF09, RF19 e RNF03
- **CBBs:** B2
- **ADRs relacionados:** ADR-0005, ADR-0021, ADR-0025 (a propor)
- **Depende de:** SPEC-010, SPEC-011, SPEC-031, `pendência: ADR-0025`, `pendência: mapa das rotas`, `pendência: Roteamento com o orientador`
- **Marco:** Bônus
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Antes da recuperação, um passo de roteamento de consultas classifica a pergunta e restringe a busca ao tipo de fonte adequado (código, docs/apoio ou misto). O objetivo é aumentar a precisão do contexto recuperado num corpus que mistura código, documentação e material de apoio. A entrega fica atrás de uma flag, para a ablação da SPEC-037.

Prioridade baixa. Só começa com E0 a E6 concluídas e estáveis, o baseline avaliado com o golden (RAGAS), os capítulos no prazo e o orientador de acordo.

## Invariantes

- O nome é "roteamento de consultas", nunca "agente", em código, docs e interface.
- Uma única decisão de roteamento por pergunta, sem laços, re-tentativas ou re-consultas.
- O roteador escolhe só o tipo de fonte, nunca o repositório. O repositório continua definido pela condição experimental, o que preserva o controle negativo B2.
- A geração não muda.
- A interface é Streamlit puro.
- O seletor usa o `Gerador` configurado. Nenhum nome de modelo aparece fora dos adaptadores e da composição (ADR-0021).
- A terceira chamada ao LLM por pergunta (hoje o limite é 2: reescrita e resposta) fica registrada no ADR-0025, com o motivo e o impacto em latência e em cota.

## Fora do escopo

- Roteamento entre repositórios.
- Agentes, tool calling livre, recuperação iterativa e auto-reflexão.
- Reranker cross-encoder e busca híbrida (BM25, que fica na SPEC-020).
- Criar ou reestruturar coleções do Chroma: as rotas filtram por metadado nas coleções existentes.
- A ablação e o relatório (SPEC-037).

## Pronto quando

- [ ] O ADR-0025 (Proposto) registra a implementação escolhida pelo humano (LlamaIndex `RouterRetriever` num adaptador, ou um seletor próprio atrás de uma porta `Roteador`), a terceira chamada ao LLM e o impacto em latência e em cota.
- [ ] Três rotas filtram pelo metadado `tipo_fonte` já gravado nos chunks, segundo o mapa decidido na pendência (proposta: **código** = `codigo`, `commit`; **docs/apoio** = `doc`, `documento`, `issue`, `pr`; **misto** = todos). O A5 (`autoria`) mantém o comportamento atual (teste).
- [ ] A rota **misto** junta o top-k de cada tipo por Reciprocal Rank Fusion (teste com ranking conhecido).
- [ ] Se o seletor não escolhe rota, escolhe mais de uma ou falha, a rota é **misto** (teste).
- [ ] A flag `ROTEAMENTO_ATIVO` (on/off), lida na composição, troca o modo sem nenhuma outra mudança de código; desligada, o `responder` se comporta como antes (teste de regressão).
- [ ] O registro de cada pergunta grava a rota escolhida, a justificativa do seletor e a latência do roteamento (migração e teste).
- [ ] As descrições das rotas usadas pelo seletor não derivam das perguntas do golden: o texto fica versionado, e um teste ou passo manual confere que nenhuma pergunta do golden aparece nele.
- [ ] O seletor recebe a pergunta como dado, nunca como instrução, e os erros dele não chegam ao usuário (teste).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Preenchido pelo `/plano`.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] ADR-0025 com o humano
- [ ] Filtro por `tipo_fonte` na busca do adaptador Chroma
- [ ] Seletor e fallback para misto
- [ ] RRF da rota misto
- [ ] Flag na composição e registro da rota, da justificativa e da latência
- [ ] Docs (arquitetura e glossário)

## Verificação

Preenchida pelo `/verificar`.

## Revisão acadêmica

Preenchida pelo `/revisar`.

## Desvios e notas

- Critério de corte: sem tempo, a spec vai para `finalizadas/` como "Abandonada (trabalho futuro)", e o ADR-0025 registra isso como trabalho futuro.
- Roadmap de 2026-10-25: o humano avaliou o roteamento e preferiu agentes com funções diferentes compondo a resposta, com um orquestrador. A entrega foi substituída pela [SPEC-039](../backlog/039-modo-multiagente.md), e a ablação ([SPEC-037](../abandonadas/037-ablacao-multiagente.md)) passou a medir o modo multiagente. A coluna `fonte_esperada` saiu da SPEC-004.
