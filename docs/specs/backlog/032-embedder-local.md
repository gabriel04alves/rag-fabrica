# SPEC-032: Embedder local: EmbeddingGemma 2 em CPU, Harrier-0.6b como alternativa e reindexação

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF09 (modelo como configuração), RF02 (reindexação), RNF02, RNF03, RNF05, RNF07
- **CBBs:** Suporte, B2
- **ADRs relacionados:** ADR-0003, ADR-0009, ADR-0019, ADR-0020, ADR-0021, ADR-0023
- **Depende de:** `pendência: ADR-0023`
- **Marco:** Melhoria das respostas (2026-10-26)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Os embeddings deixam de depender da Gemini API: o EmbeddingGemma 2 (só o núcleo de texto, 768 dimensões) roda em CPU no worker e no app, e o Harrier-0.6b fica como alternativa configurada. O worker reindexa repositórios e documentos a partir da camada bruta, sem cota nem chave. Pedido do humano no roadmap de 2026-10-21.

## Fora do escopo

- A checagem de não regressão contra o Gemini (SPEC-033).
- Trocar o embedder pela página de admin, com perfil de indexação versionado (SPEC-027). Aqui a escolha fica na configuração.
- Fallback automático entre embedders na hora da consulta: vetores de modelos diferentes não se comparam (ADR-0019, ADR-0023).
- Os codificadores de imagem e áudio do EmbeddingGemma 2.
- GPU, quantização, ONNX e fine-tuning.
- Apagar as collections do Gemini: a SPEC-033 precisa delas.
- Servir o modelo por API (SPEC-035).

## Pronto quando

- [ ] `EmbedderEmbeddingGemma` implementa a porta `Embedder`, carrega só o núcleo de texto, devolve 768 dimensões normalizadas e usa os prompts de consulta e de documento do modelo (teste com modelo falso; teste `integracao` com os pesos reais).
- [ ] `EmbedderHarrier` implementa a porta `Embedder`, com 1.024 dimensões e a instrução de tarefa só na consulta (mesmos testes).
- [ ] A composição escolhe o embedder pela configuração, e o nome do modelo e a revisão dos pesos só aparecem nos adaptadores e na composição (ADR-0021, teste).
- [ ] Um contrato novo do import-linter impede domínio, portas, aplicação, app e CLIs de importar `torch` e `sentence-transformers` (RNF01, `uv run lint-imports`).
- [ ] Uma collection nunca mistura vetores de dois embedders, e a consulta usa o embedder da collection consultada (teste).
- [ ] O worker reindexa repositórios e documentos a partir da camada bruta, sem chamar o GitHub nem a Gemini. Uma falha ao carregar o modelo falha o job com a mensagem, sem trocar de embedder (RNF02, teste).
- [ ] `consultas` e o resultado da ingestão registram o embedder, a revisão dos pesos e a dimensão (RNF03, teste).
- [ ] A imagem do Compose roda o modelo em CPU, com os pesos num volume, e não precisa de chave para os embeddings (RNF07, passo manual).
- [ ] Passo manual: reindexar o `fabricaTransparencia` com cada um dos dois modelos, registrar tempo e RAM em `aprendizados.md` e responder uma pergunta com ao menos uma fonte clicável.
- [ ] `uv run lint-imports` passa (RNF01) e os testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Dependência `sentence-transformers` com o PyTorch para CPU, versões e revisão dos pesos fixadas
- [ ] Adaptadores `EmbedderEmbeddingGemma` e `EmbedderHarrier`
- [ ] Contrato do import-linter para torch e `sentence-transformers`
- [ ] Escolha do embedder na composição e no `.env.example`
- [ ] Reindexação de repositórios e documentos pela camada bruta
- [ ] Embedder, revisão e dimensão em `consultas` e no resultado da ingestão
- [ ] Dockerfile com o PyTorch para CPU e volume de pesos
- [ ] `visao-geral.md`, `aprendizados.md` e AGENTS.md (stack)

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- O EmbeddingGemma 2 saiu em 2026-10-06. No `/plano`, conferir se `transformers` e `sentence-transformers` já carregam só o núcleo de texto, e qual revisão dos pesos fixar. Se não carregarem, o Harrier vira o padrão, e o ADR-0023 é ajustado antes de codar.
- No `/plano`, medir a RAM com o app e o worker carregando o modelo ao mesmo tempo na máquina de desenvolvimento e no Compose.
- O embedder do índice avaliado é congelado antes da SPEC-010; trocar depois invalida a comparação entre rodadas.
- Reindexar resolve a pendência "Cota diária de embeddings" e a "Cota de embedding dos documentos", se o ADR-0023 for aceito.
