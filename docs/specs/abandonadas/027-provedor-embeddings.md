# SPEC-027: Embedder trocável pelo admin: perfil de indexação e reindexação

- **Status:** Abandonada (2026-10-30: fase de finalização; o embedder já se troca pela configuração e pelo rag-worker reindexar, SPEC-032; trabalho futuro)
- **Tipo:** feat
- **Requisitos:** RF09, RF02, RF11, RF19, RNF02, RNF03
- **CBBs:** Suporte, B2
- **ADRs relacionados:** ADR-0003, ADR-0009, ADR-0019, ADR-0023
- **Depende de:** SPEC-026, SPEC-032, `pendência: ADR-0019`
- **Marco:** Complementos
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O admin escolhe o embedder (EmbeddingGemma 2, Harrier-0.6b ou Gemini) num perfil de indexação versionado, e o worker reindexa a partir da camada bruta. A troca, que na SPEC-032 fica na configuração, passa para a página de admin, e cada consulta registra a versão do perfil que gerou o índice. Reescrita no roadmap de 2026-10-21: os adaptadores locais vêm da SPEC-032, e Mistral e Ollama saem (ADR-0023).

## Fora do escopo

- Os adaptadores dos embedders: já existem desde a SPEC-032.
- Fallback automático entre embedders: vetores de modelos diferentes não se comparam (ADR-0019, ADR-0023).
- Experimento comparativo entre embedders: continua fora do escopo dos requisitos.
- Chunking configurável (SPEC-023), que reaproveita o perfil de indexação desta spec.
- Mistral, Ollama e outros provedores.
- Apagar automaticamente as collections antigas; aqui o admin apaga por um caso de uso.

## Pronto quando

- [ ] O perfil de indexação (embedder, revisão dos pesos e dimensão) fica no SQLite com versões imutáveis, e só o admin cria uma versão nova, com o papel conferido no núcleo (RF09, RF11, teste).
- [ ] A página Admin › Modelos (SPEC-026) ganha a seção de embeddings, com o embedder ativo e o estado da reindexação de cada repositório e documento (passo manual).
- [ ] Ativar uma versão do perfil grava um job de reindexação por repositório e por documento. O worker gera as collections novas a partir da camada bruta, sem chamar o GitHub, e o app nunca escreve no Chroma (RF02, teste).
- [ ] A collection anterior continua respondendo até a nova ficar completa, e a troca é por repositório (teste).
- [ ] Uma collection nunca mistura vetores de dois perfis, e a consulta usa o embedder do perfil da collection consultada (teste).
- [ ] Uma falha no meio da reindexação (modelo que não carrega, falta de RAM ou cota da Gemini) falha o job com a mensagem, sem trocar de embedder, e a collection anterior segue ativa (RNF02, teste).
- [ ] `consultas` e o resultado da ingestão registram a versão do perfil de indexação (RNF03, RF19, teste).
- [ ] Passo manual: trocar do EmbeddingGemma 2 para o Harrier pela página, reindexar o `fabricaTransparencia` e responder uma pergunta com ao menos uma fonte clicável.
- [ ] `uv run lint-imports` passa (RNF01) e os testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Perfil de indexação versionado e caso de uso de admin
- [ ] Job de reindexação a partir da camada bruta e troca atômica de collection por repositório e documento
- [ ] Consulta com o embedder da collection; perfil em `consultas`
- [ ] Seção de embeddings na página Admin › Modelos
- [ ] `visao-geral.md` e aprendizados

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- Corte se o tempo apertar: o embedder continua escolhido na configuração (SPEC-032), e a reindexação roda pelo `rag-worker`, sem a página.
- O embedder da avaliação é congelado antes da SPEC-010 (SPEC-033); trocar depois invalida a comparação entre rodadas.
- O ADR-0019 ainda lista Mistral e Ollama. Ao aceitá-lo, ajustar a lista para os embedders do ADR-0023.
- Reescrita em 2026-10-21. A versão anterior previa os adaptadores Mistral e Ollama por `urllib`, a `MISTRAL_API_KEY` no `.env` e o passo manual com o `bge-m3`.
