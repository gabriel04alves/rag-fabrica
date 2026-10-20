# SPEC-027: Provedor de embeddings trocável: perfil de indexação e reindexação

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF09, RF02, RF11, RF19, RNF02, RNF03, RNF05
- **CBBs:** Suporte, B2
- **ADRs relacionados:** ADR-0003, ADR-0009, ADR-0010, ADR-0019
- **Depende de:** SPEC-026, `pendência: ADR-0019`
- **Marco:** Avaliação (2026-11-01)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O admin escolhe o provedor de embeddings (Gemini, Mistral ou Ollama local) num perfil de indexação versionado, e o worker reindexa a partir da camada bruta. A ingestão deixa de parar na cota de um só provedor, e cada consulta registra qual embedder gerou o índice.

## Fora do escopo

- Fallback automático entre embedders: vetores de modelos diferentes não se comparam (ADR-0019).
- Experimento comparativo entre embedders: continua fora do escopo (ADR-0010).
- Chunking configurável (SPEC-023), que reaproveita o perfil de indexação desta spec.
- O serviço do Ollama no Docker Compose (SPEC-009); aqui ele roda instalado na máquina.
- Provedores além de Gemini, Mistral e Ollama.
- Apagar automaticamente as collections antigas; aqui o admin apaga por um caso de uso.

## Pronto quando

- [ ] Os adaptadores `EmbedderMistral` e `EmbedderOllama` implementam a porta `Embedder`. A `MISTRAL_API_KEY` e o endereço do Ollama ficam só no `.env` e no `.env.example`, lidos pela composição (RNF05, teste com cliente falso).
- [ ] O perfil de indexação (provedor, modelo e dimensão) fica no SQLite com versões imutáveis, e só o admin cria uma versão nova, com o papel conferido no núcleo (RF09, RF11, teste).
- [ ] A página Admin › Modelos (SPEC-026) ganha a seção de embeddings, com o provedor ativo, se a chave existe (nunca o valor) e o estado da reindexação de cada repositório (passo manual).
- [ ] Ativar uma versão do perfil grava um job de reindexação por repositório. O worker gera as collections novas a partir da camada bruta, sem chamar o GitHub, e o app nunca escreve no Chroma (RF02, teste).
- [ ] A collection anterior continua respondendo até a nova ficar completa, e a troca é por repositório (teste).
- [ ] Uma collection nunca mistura vetores de dois perfis, e a consulta usa o embedder do perfil da collection consultada (teste).
- [ ] Uma cota esgotada no meio da reindexação falha o job com a mensagem, sem trocar de provedor, e a collection anterior segue ativa (RNF02, teste).
- [ ] `consultas` e o resultado da ingestão registram a versão do perfil de indexação (RNF03, RF19, teste).
- [ ] Passo manual: reindexar o `fabricaTransparencia` com o Ollama (`bge-m3`) e responder uma pergunta com ao menos uma fonte clicável.
- [ ] `uv run lint-imports` passa (RNF01) e os testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Adaptadores `EmbedderMistral` e `EmbedderOllama` (HTTP com `urllib`)
- [ ] Perfil de indexação versionado e caso de uso de admin
- [ ] Job de reindexação a partir da camada bruta e troca atômica de collection por repositório
- [ ] Consulta com o embedder da collection; perfil em `consultas`
- [ ] Seção de embeddings na página Admin › Modelos
- [ ] `.env.example`, composição, `visao-geral.md` e aprendizados dos provedores

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- Corte se o Núcleo apertar: o embedder é escolhido no `.env`, e a reindexação roda pelo `rag-worker ingerir --reprocessar`, sem a página.
- O embedder da avaliação precisa estar congelado antes da SPEC-010; trocar depois invalida a comparação entre rodadas.
- No `/plano`, conferir os limites atuais do plano gratuito da Mistral e a RAM do `bge-m3` na máquina de desenvolvimento.
