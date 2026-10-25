# SPEC-032: Embedder local: EmbeddingGemma 2 em CPU, Harrier-0.6b como alternativa e reindexação

- **Status:** Concluída (2026-10-25)
- **Tipo:** feat
- **Requisitos:** RF09 (modelo como configuração), RF02 (reindexação), RNF02, RNF03, RNF05, RNF07
- **CBBs:** Suporte, B2
- **ADRs relacionados:** ADR-0003, ADR-0009, ADR-0019, ADR-0020, ADR-0021, ADR-0023
- **Depende de:** ADR-0023 (aceito em 2026-10-24)
- **Marco:** Melhoria das respostas (2026-10-26)
- **Branch:** `feat/032-embedder-local`
- **PR:** [#35](https://github.com/gabriel04alves/rag-fabrica/pull/35)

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

- [x] `EmbedderEmbeddingGemma` implementa a porta `Embedder`, carrega só o núcleo de texto (`vision_config` e `audio_config` nulos), devolve 768 dimensões normalizadas e usa os prompts `SearchQuery` na consulta e `Document` no documento (teste com modelo falso; teste `integracao` com os pesos reais).
- [x] `EmbedderHarrier` implementa a porta `Embedder`, com 1.024 dimensões e a instrução de tarefa só na consulta (`web_search_query`), sem prefixo no documento (mesmos testes).
- [x] A porta `Embedder` expõe a revisão dos pesos e a dimensão, além do `nome`; o `nome` traz o modelo, a dimensão e o início da revisão, e trocar a revisão gera outra collection (teste).
- [x] A composição escolhe o embedder por `RAG_EMBEDDER` (`embeddinggemma`, o padrão, `harrier` ou `gemini`), e o nome do modelo e a revisão dos pesos só aparecem nos adaptadores e na composição (ADR-0021, teste).
- [x] Um contrato novo do import-linter impede domínio, portas, aplicação, app e CLIs de importar `torch`, `transformers` e `sentence_transformers` (RNF01, `uv run lint-imports`).
- [x] Uma collection nunca mistura vetores de dois embedders, e a consulta recusa, com a mensagem, a collection de outro embedder (teste; a guarda `_exigir_mesmo_embedder` já existe e ganha o caso da revisão).
- [x] `rag-worker reindexar` refaz a partir da camada bruta todos os repositórios indexados e todos os documentos, sem chamar o GitHub nem a Gemini, e diz o que falhou. Uma falha ao carregar o modelo falha o job ou o comando com a mensagem, sem trocar de embedder (RNF02, teste).
- [x] `consultas` e o resultado da ingestão e da indexação de documento registram o embedder, a revisão dos pesos e a dimensão (RNF03, migração e teste).
- [x] A imagem do Compose roda o modelo em CPU, com os pesos no volume `modelos`, e não precisa de chave para os embeddings (RNF07, passo manual).
- [x] Passo manual: reindexar o `fabricaTransparencia` com cada um dos dois modelos, registrar tempo e RAM (app e worker juntos) em `aprendizados.md` e responder uma pergunta com ao menos uma fonte clicável.
- [x] `uv run lint-imports` passa (RNF01) e os testes passam.

## Plano

Conferido no `/plano` (2026-10-24): o EmbeddingGemma 2 está no Hugging Face como `google/embeddinggemma-2` (Apache 2.0, sem gate, revisão `914f7f8`), e o card mostra o núcleo de texto carregado pelo `sentence-transformers` com `config_kwargs={"vision_config": None, "audio_config": None}` (270M de parâmetros, 8.192 tokens). O Harrier está em `microsoft/harrier-oss-v1-0.6b` (MIT, revisão `f9b9dc8`). O EmbeddingGemma 2 continua o padrão; o ADR-0023 não muda.

| Parte | Módulos | Serve |
| --- | --- | --- |
| Porta | `portas.Embedder` ganha `revisao: str` e `dimensao: int`; o `EmbedderGemini` e os falsos dos testes acompanham | RNF03, ADR-0021 |
| Adaptador local | `adaptadores/local.py`: base `_EmbedderLocal` (carga preguiçosa do `SentenceTransformer` com `revision` fixada, `device="cpu"`, `normalize_embeddings=True`, lotes pequenos, contagem conferida) e as classes `EmbedderEmbeddingGemma` e `EmbedderHarrier`, que diferem nos argumentos de carga e nos prompts. O modelo, a revisão e a dimensão chegam da composição. O `import sentence_transformers` fica dentro da carga: o app e os testes não pagam o PyTorch quando o embedder é outro | RF09, Suporte |
| Composição | `RAG_EMBEDDER` no `.env` e no `.env.example`; uma função `_embedder(config)` usada por `montar_app` e `montar_worker`, com o id e a revisão dos pesos como constantes daqui. A `GEMINI_API_KEY` continua obrigatória, para a geração | RF09, RNF05 |
| Collection | Sem mudança de esquema: o `nome` do embedder já entra em `nome_colecao` e `nome_colecao_documentos` (ADR-0003). Formato: `embeddinggemma-2-768-914f7f8`. A guarda do `responder` já recusa collection de outro embedder; a mensagem passa a citar `rag-worker reindexar` | ADR-0019, ADR-0023 |
| Reindexação | Caso de uso `ReindexarTudo` em `aplicacao/reindexacao.py`: lista os repositórios do catálogo (menos os pausados) e os documentos, chama `Ingerir(..., reprocessar=True)` e `IndexarDocumento` um a um, e devolve o que deu certo e o que falhou. A CLI ganha `rag-worker reindexar`. Não há fallback: se o modelo não carrega, o primeiro item falha e o comando para com a mensagem. As collections antigas ficam (SPEC-033) | RF02, RNF02 |
| Registro | Migração `017_embedder_consultas.sql`: `consultas.embedder_revisao` e `consultas.embedder_dimensao`. `resultado_da_ingestao` e o resultado da indexação de documento ganham `embedder`, `embedder_revisao` e `embedder_dimensao` | RNF03, B2 |
| Fronteira | Contrato `forbidden` novo: `dominio`, `portas`, `aplicacao`, `app` e `cli` não importam `torch`, `transformers` nem `sentence_transformers` | RNF01 |
| Dependência | `sentence-transformers` (e, com ele, `transformers` e `torch`), com o `torch` vindo do índice de wheels para CPU do PyTorch (`[tool.uv.sources]` e `[[tool.uv.index]]` explícito). Entra porque o ADR-0023 (aceito) pede o modelo no processo; versões fixadas no `uv.lock`, com o mínimo que carrega o Gemma 4 | ADR-0023 |
| Docker | `Dockerfile` sem mudança de base; o `uv sync --locked` puxa o `torch` CPU. Volume novo `modelos` em `/modelos`, com `HF_HOME=/modelos`, nos dois serviços | RNF07 |
| Docs | `visao-geral.md` (diagrama sem embeddings na Gemini, adaptador `local.py`, comando `reindexar`), `aprendizados.md` (tempo e RAM), `AGENTS.md` (stack e comando) | RNF08 |

Como cada critério é verificado:

- Adaptadores: testes com uma fábrica falsa de `SentenceTransformer` injetada, que conferem argumentos de carga, `revision`, prompts, normalização e dimensão; um teste `integracao` por modelo com os pesos reais (similaridade maior entre consulta e documento relacionados que entre não relacionados).
- Composição: teste que monta app e worker com cada valor de `RAG_EMBEDDER` (adaptadores trocados por falsos) e recusa valor desconhecido; teste que procura os ids dos modelos fora de `adaptadores/` e `composicao.py`.
- Reindexação: teste com falsos que confere que o `Ingerir` roda com `reprocessar=True`, que coletor, rastreador e identidades não recebem `atualizar=True`, que a falha da carga para o comando com a mensagem e que pausados ficam de fora.
- Registro: teste do SQLite com a migração e da consulta registrada; teste de `resultado_da_ingestao`.
- Manual: Compose e reindexação do `fabricaTransparencia` com os dois modelos, com `docker stats` e `/usr/bin/time -v`.

Avaliação: a entrega não gera métrica própria. Ela define o embedder do índice que a SPEC-010 congela, e a SPEC-033 confere a não regressão. `consultas.embedder*` permite filtrar as rodadas por embedder (RNF03).

Riscos:

- **RAM:** a máquina de desenvolvimento tem 7 GB, com cerca de 2 GB livres. App e worker carregam o modelo cada um: perto de 2 a 3 GB juntos com o EmbeddingGemma 2 em fp32, e perto de 5 GB com o Harrier. O Harrier pode não caber com os dois processos ao mesmo tempo; o passo manual mede, e o resultado vai para `aprendizados.md`. Meia precisão e ONNX seguem fora do escopo.
- **Tempo de CPU:** chunks de até 2.048 tokens em CPU são lentos; o `fabricaTransparencia` tem 195 chunks no ramo padrão e mais com todos os ramos. Se a reindexação dos 46 repositórios passar de uma noite, registro e aviso antes do marco de 2026-10-26.
- **Biblioteca nova:** o Gemma 4 pode exigir `transformers` recente; se a versão do lock não carregar o núcleo de texto, o Harrier vira o padrão e o ADR-0023 é ajustado antes de seguir.
- **Imagem:** o PyTorch para CPU acrescenta perto de 1 GB à imagem.
- **Pesos na primeira carga:** o download (cerca de 1 GB) acontece na primeira chamada; sem rede, a carga falha com a mensagem. Fixar a revisão garante que o download não muda o modelo.

## Tarefas

- [x] 1. Dependência `sentence-transformers` com o `torch` do índice CPU; `uv.lock`; contrato do import-linter para `torch`, `transformers` e `sentence_transformers`
- [x] 2. Porta `Embedder` com `revisao` e `dimensao`; `EmbedderGemini` e falsos acompanham (testes)
- [x] 3. `adaptadores/local.py` com `EmbedderEmbeddingGemma` e `EmbedderHarrier` (testes com fábrica falsa e testes `integracao`)
- [x] 4. `RAG_EMBEDDER` na composição e no `.env.example`, com os ids e as revisões só ali (testes)
- [x] 5. Migração 017 e registro do embedder, da revisão e da dimensão em `consultas` e nos resultados de ingestão e de documento (testes)
- [x] 6. `ReindexarTudo` e `rag-worker reindexar`; mensagem da guarda do `responder` (testes)
- [x] 7. Compose com o volume `modelos` e `HF_HOME`
- [x] 8. `visao-geral.md`, `AGENTS.md` (stack e comandos) e `.env.example`
- [x] 9. Passo manual: reindexar o `fabricaTransparencia` com os dois modelos, medir tempo e RAM, responder com fonte, registrar em `aprendizados.md`
- [x] 10. Revisão acadêmica: trocar `gemini-embedding-2` pelo embedder local em `AGENTS.md` (tabela de skills, `rag-implementation`) e em `.claude/skills/tcc-rag-fabrica/references/decisoes.md` (escolhas assumidas), citando o ADR-0023

## Verificação

2026-10-25, commit `298cdee`. Segunda rodada, depois da tarefa 10 da revisão, que só mexeu em documentação. `git diff dcf89ad..298cdee -- src tests docker pyproject.toml uv.lock` sai vazio, e por isso os passos manuais da primeira rodada continuam valendo.

| Critério | Como | Resultado |
| --- | --- | --- |
| `EmbedderEmbeddingGemma` (texto só, 768, prompts) | `uv run pytest` (modelo falso); pesos reais no passo manual de 2026-10-24 | Passou. Teste `integracao` não rodado nesta rodada (ver nota) |
| `EmbedderHarrier` (1.024, instrução só na consulta) | idem | Passou, com a mesma ressalva |
| Porta expõe revisão e dimensão; revisão nova gera outra collection | `uv run pytest` | Passou |
| `RAG_EMBEDDER` na composição; nomes só em adaptadores e composição | `uv run pytest` | Passou |
| Contrato do import-linter para `torch`, `transformers`, `sentence_transformers` | `uv run lint-imports` | Passou |
| Collection não mistura embedders; guarda com a revisão | `uv run pytest` | Passou |
| `rag-worker reindexar` e falha ao carregar o modelo | `uv run pytest` | Passou |
| Registro do embedder, revisão e dimensão (RNF03) | `uv run pytest` | Passou |
| Compose em CPU, pesos no volume `modelos`, sem chave | Passo manual, humano | Passou |
| Reindexar com os dois modelos, medir, responder com fonte | Passo manual, humano | Passou, com ressalva: a medição e a resposta passaram (2026-10-24, em "Desvios e notas"); uma nova reindexação nesta rodada derrubou o notebook por falta de RAM |
| `lint-imports` e testes | comandos | Passou |

```
================ 918 passed, 3 deselected, 5 warnings in 38.06s ================
O modelo local só no adaptador (ADR-0023, RNF01) KEPT
Contracts: 8 kept, 0 broken.
```

Notas:

- Os testes `integracao` (pesos reais e Gemini API) não rodaram: havia 2 GB de RAM livre, abaixo do pico medido (2,1 GB no EmbeddingGemma, 2,9 GB no Harrier). Os pesos reais foram exercitados no passo manual de 2026-10-24.
- O humano relatou que o passo manual passou, mas a reindexação seguinte esgotou a memória do notebook (7 GB) e a máquina caiu. Decisão do humano: aceitar a entrega assim. Reforça a sugestão de servir o modelo num processo só (SPEC-035).

## Revisão acadêmica

2026-10-25, primeira rodada no commit `1612909` e segunda no `d1a3ef2`.

- **CBBs:** Suporte, mais B2 (captura e indexação: o índice é refeito a partir da camada bruta, sem cota).
- **Objetivo e DSR:** a entrega avança o objetivo da instanciação (construir o artefato). Na DSR, entra no projeto e no desenvolvimento e prepara a demonstração, porque tira a cota do caminho da ingestão dos 46 repositórios.
- **Passaram sem ressalva:** rastreio (RF09, RF02, RNF02, RNF03, RNF05, RNF07); RAG, não agente (o `responder` não ganhou chamada ao LLM); taxonomia (o `Enum` não foi tocado; o metadado de classe nos chunks continua, e a ablação "RAG sem A3" segue possível); avaliação pelo mesmo `responder`; reprodutibilidade (nome, revisão e dimensão do embedder em `consultas` e no resultado da ingestão); escopo.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| RAM: o app e o worker carregam o modelo cada um, e o notebook de 7 GB caiu ao reindexar (RNF07, demonstração) | Registrar como pendência | `pendencias.md`, ligada à SPEC-035; o texto declara a RAM mínima |
| A skill e o `AGENTS.md` ainda citam o `gemini-embedding-2` | Ajustar nesta entrega | Tarefa 10 |
| (2ª rodada) O `references/arquitetura.md` da skill ainda cita o `gemini-embedding-2` (linhas 27, 39, 49 e 50) | Registrar como pendência | `pendencias.md`, corrigir antes do Cap. 4 |
| O embedder do índice avaliado precisa ser congelado antes da SPEC-010 (vazamento na SPEC-033) | Já registrado | Pendência "Validação do embedder sem vazamento" |

### Para o texto

- **Cap. 4:** o embedder é adaptador da porta `Embedder` (ADR-0021, ADR-0023). Os motivos da escolha: pesos abertos, sem cota nem chave, e roda em CPU dentro do Compose (RNF07). O nome da collection leva o modelo, a dimensão e a revisão, o que impede misturar espaços vetoriais (ADR-0019). Com `rag-worker reindexar`, o índice é refeito a partir da camada bruta.
- **Tabela de custo:** tempo e pico de RAM da reindexação do `fabricaTransparencia`, com o EmbeddingGemma 2 (3 min 12 s, 2,1 GB) e com o Harrier (6 min 37 s, 2,9 GB), mais o fp32 contra o bf16 em CPU. Entra como custo operacional, não como comparação de qualidade, que segue fora do escopo.
- **Delimitação:** a RAM mínima para rodar o app e o worker juntos.
- **Pergunta da banca:** "por que não o Gemini, e o modelo local recupera tão bem quanto?" A resposta é a checagem de não regressão da SPEC-033, sem que ela vire resultado da tese.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- O EmbeddingGemma 2 saiu em 2026-10-06. No `/plano`, conferir se `transformers` e `sentence-transformers` já carregam só o núcleo de texto, e qual revisão dos pesos fixar. Se não carregarem, o Harrier vira o padrão, e o ADR-0023 é ajustado antes de codar.
- No `/plano`, medir a RAM com o app e o worker carregando o modelo ao mesmo tempo na máquina de desenvolvimento e no Compose.
- O embedder do índice avaliado é congelado antes da SPEC-010; trocar depois invalida a comparação entre rodadas.
- Reindexar resolve a pendência "Cota diária de embeddings" e a "Cota de embedding dos documentos", se o ADR-0023 for aceito.
- **Tarefa 1 (2026-10-24):** entra também o `torchvision`, do mesmo índice CPU. O `sentence-transformers` 6.2 monta o processador de vídeo do EmbeddingGemma 2 mesmo com `vision_config` e `audio_config` nulos, e o processador exige o `torchvision` (`ImportError: EmbeddingGemma2VideoProcessor requires the Torchvision library`). Versões no lock: `sentence-transformers` 6.2.0, `transformers` 5.20.2, `torch` 2.14.1+cpu, `torchvision` 0.29.1+cpu.
- **Tarefa 1 (2026-10-24), precisão:** os dois modelos carregam em bf16 por padrão (`dtype` do config). Em CPU, o fp32 foi mais rápido (16 chunks de cerca de 1.500 tokens: 84 s em fp32, 144 s em bf16), com pico de 3,0 GB contra 2,3 GB em lotes de 8. A precisão muda os vetores e fica fixada pela composição em fp32; entra no registro com a revisão. Não é quantização (fora do escopo): é o formato nativo dos pesos.
- **Tarefa 9 (2026-10-24), passo manual:** `rag-worker ingerir fabricadesoftware-ifc/fabricaTransparencia --reprocessar` com `RAG_EMBEDDER=embeddinggemma` (3 min 12 s, 2,1 GB) e `harrier` (6 min 37 s, 2,9 GB), e de novo com `embeddinggemma`, o padrão. A pergunta "Como o projeto desenha os gráficos?", pelo `responder`, respondeu sem abstenção com 7 fontes clicáveis (PR #6, commits e o mapa); a consulta 53 registrou `embeddinggemma-2-768-914f7f8`, a revisão inteira e 768. No Compose: `rag-worker reindexar` reindexou 1 repositório e 4 documentos, sem falhas, e a mesma pergunta pelo contêiner do app citou as mesmas fontes. Medidas em `aprendizados.md`.
- **Sugestão (fora do escopo):** com app e worker carregando o Harrier, a RAM passa de 5 GB. Se o Harrier virar o padrão, vale servir o modelo num processo só (SPEC-035) ou usar meia precisão, que muda os vetores e pede revisão nova no nome da collection.

