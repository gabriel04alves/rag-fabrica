# SPEC-043: Ramos principais sempre ingeridos, ramos em andamento limitados e expurgo automático

- **Status:** Concluída (2026-10-27)
- **Tipo:** feat
- **Requisitos:** RF02, RF12, RF15, RNF02, RNF03; toca RF06, RF13, RF14
- **CBBs:** C1, C2, B2
- **ADRs relacionados:** [ADR-0027](../../adr/0027-ramos-principais-e-em-andamento.md) (Aceito, 2026-10-26), [ADR-0017](../../adr/0017-ingerir-todos-os-ramos.md), [ADR-0003](../../adr/0003-chromadb-collection-por-repositorio.md)
- **Depende de:** SPEC-024, SPEC-039, [SPEC-044](../finalizadas/044-ramo-nomeado-na-pergunta.md) (integrada à `dev`, PR #42); ADR-0027 aceito em 2026-10-26
- **Marco:** antecipada pelo humano em 2026-10-26 (F1): a plataforma vem antes dos mecanismos de avaliação, e o índice congelado da SPEC-010 já terá a regra de ramos
- **Branch:** `feat/043-ramos-principais-e-em-andamento`
- **PR:** [#43](https://github.com/gabriel04alves/rag-fabrica/pull/43) (rascunho)

## Objetivo

O principal (`main` ou `master`) e o `dev` de cada repositório são sempre ingeridos e têm prioridade na resposta. Os outros ramos são tratados como implementação em andamento: só os 5 mais recentes entram no índice, e o resto sai sozinho. Os chunks de commit, PR e issue passam a guardar o ramo, para que a trajetória de um ramo se separe da dos outros.

Roadmap de 2026-10-25 (segundo): o ramo nomeado na pergunta, a normalização do nome e o aviso de onde o conteúdo está foram para a [SPEC-044](044-ramo-nomeado-na-pergunta.md), que não muda o índice e entra antes do congelamento. Esta spec ficou com o que muda o índice e o ADR-0017.

## Contexto

Dois casos do passo manual da SPEC-039, no `fabricaTransparencia`, saíram como abstenção ("Não encontrei isso nos repositórios do escopo"):

- "Desenhe um diagrama do projeto com base no que está rodando na dev";
- "O que já tem desenvolvido na dev do repo?".

"Está rodando" e "tem desenvolvido" pedem o mesmo: o que existe naquele ramo. O ramo existe e foi ingerido. Conferido nos dados: o clone tem `origin/dev`, o catálogo o lista, e 166 chunks de código e 9 de documentação trazem `dev` em `ramos`. A falha é que a recuperação não conhece ramo:

- a pergunta não é ligada ao ramo que ela nomeia, e a busca é só semântica, sem filtro nem prioridade por ramo;
- os chunks de commit, PR e issue não guardam o ramo, então a trajetória do `dev` não se separa da dos outros;
- no `fabricaTransparencia`, `dev` e `master` têm os mesmos 31 arquivos (o último commit do `dev` é a fusão do `master`), e o `feature/new-version` tem 89, com o `docker-compose.yml`; a abstenção também não diz que há trabalho em outro ramo.

Outro dado: o `FabricaAD_backend` tem 56 ramos, e os repositórios usam `dev`, `Dev`, `develop` e `development`.

## Decisões (fechadas no `/plano`, 2026-10-26)

| Tema | Proposta | Alternativa |
| --- | --- | --- |
| Quem é o principal | `origin/HEAD`, mais `main` e `master` se existirem (no `fabricaNeeds` o padrão é `development` e existe `main`) | só `origin/HEAD` |
| Nomes de integração | `dev`, `develop`, `development`, sem distinguir maiúsculas | só `dev` |
| "Últimos 5" | os 5 ramos em andamento de commit mais recente (`for-each-ref`) | por idade, sem teto |
| Commits e linha do tempo (A3) | continuam de todos os ramos: são baratos e dão a trajetória; só os arquivos seguem a regra | também limitar |
| Espaço no clone da camada bruta | medir antes; o grosso é o Chroma, e os objetos do git são compartilhados | apagar refs expurgadas |

O humano aceitou o ADR-0027 como está em 2026-10-26, e o Plano segue a coluna "Proposta". Dois ajustes da leitura do código:

- **Issue não tem ramo.** Ela é do repositório; o GitHub não liga issue a ramo. Fica sem `ramos` e passa por qualquer filtro de ramo, como hoje. PR guarda o ramo de origem e o de destino; commit, os ramos do remoto que o contêm.
- **Quando o em andamento entra.** Sem ramo nomeado, a busca roda primeiro só com os arquivos do principal e da integração; os arquivos em andamento entram numa segunda busca, com o mesmo vetor, só quando a primeira não traz nenhum arquivo (código ou documentação) abaixo do limiar. Issues, PRs e commits sozinhos não bastam: o caso do `docker-compose.yml` no `feature/new-version` seria respondido só com PRs.

## Fora do escopo

- Ramo nomeado na pergunta, nome oficial do ramo e aviso de onde o conteúdo está (SPEC-044). Aqui, o filtro por ramo da SPEC-044 passa a valer também para os commits.
- Sincronização incremental e agendada (SPEC-015); aqui o expurgo roda na ingestão que já existe.
- Escolher o ramo por usuário ou por projeto.
- Busca híbrida (SPEC-020) e mudança de chunking.
- Apagar repositórios ou documentos.

## Pronto quando

- [x] Cada ramo do remoto tem classe (principal, integração ou em andamento), calculada no núcleo e gravada no catálogo junto com "está no índice" (teste com repositório git falso: `master` + `Dev` + 8 ramos de feature).
- [x] A ingestão sempre indexa o principal e o de integração, e dos demais só os 5 de commit mais recente (teste).
- [x] Expurgo: a ingestão seguinte remove do Chroma os chunks que só existem em ramos que saíram do conjunto e atualiza a lista de ramos dos chunks que ficam; um ramo apagado no remoto também sai (teste com Chroma real em `tmp_path`). Só o worker escreve.
- [x] O registro da ingestão guarda a classe de cada ramo e os que entraram ou saíram (RNF03; teste), e a página de repositórios os mostra (`AppTest`).
- [x] Na busca sem ramo nomeado, os arquivos do principal e da integração vêm primeiro; os do ramo em andamento só entram se a primeira busca não traz arquivo abaixo do limiar, e o rótulo da fonte e uma nota fixa no texto dizem "em andamento" com o nome do ramo (RF12; teste no `responder` simples e no multiagente).
- [x] Chunks de commit e PR passam a guardar os ramos a que pertencem (commit: os ramos que o contêm; PR: origem e destino), a issue fica sem ramo, e a pergunta que nomeia um ramo (SPEC-044) também filtra os commits e PRs dele (teste e migração do metadado pela reindexação).
- [x] Um ramo que saiu do índice, quando nomeado na pergunta, recebe o aviso de que existe e não está no índice (RF14; teste).
- [x] `ramo_citado` do chunk prefere principal, depois integração, depois o mais recente (teste).
- [x] Reindexação: `rag-worker reindexar` aplica a regra aos repositórios já ingeridos, e o `--estimar` mostra quantos textos a nova regra poupa (comando).
- [ ] Passo manual (adiado pelo humano em 2026-10-27, vira pendência em "Ambiente e verificação adiada"): no `fabricaTransparencia`, perguntar pelo `feature/new-version`, que ficou fora do índice, e conferir o aviso "existe, mas não está no índice"; perguntar pelo `FEAT-27` e conferir que vem rotulado "em andamento"; no `FabricaAD_backend` (56 ramos), anotar quantos ramos ficam no índice e quantos textos a regra poupa. (Ajustado na verificação de 2026-10-26, por decisão do humano: o `feature/new-version` é o ramo em andamento mais antigo.)
- [x] `uv run lint-imports` passa (RNF01).
- [x] Testes passam.

## Plano

A regra do ADR-0027 fica no núcleo; o adaptador git só entrega os ramos e os commits de cada ramo. Sem dependência nova, sem porta nova e sem contrato novo no import-linter: as mudanças ficam nas camadas que já existem.

### 1. Classe do ramo, no domínio (RF15, C1)

- `dominio/ramos.py`: `ClasseRamo` (`principal`, `integracao`, `em_andamento`), `NOMES_INTEGRACAO = ("dev", "develop", "development")` (separado de `NOMES_DE_INTEGRACAO`, que só serve ao reconhecimento da SPEC-044), `LIMITE_EM_ANDAMENTO = 5` e `classificar(ramos) -> list[Ramo]`, função pura:
  - principal: o padrão (`origin/HEAD`) e `main` e `master`, se existirem; o padrão vence o nome de integração (no `fabricaNeeds`, `development` é o padrão);
  - integração: os nomes acima, sem distinguir caixa (`Dev` entra);
  - em andamento: os demais; só os 5 de commit mais recente ficam no índice, com empate decidido pelo nome, para ser reproduzível.
- `Ramo` (em `dominio/inventario.py`) ganha `classe: ClasseRamo | None = None` e `no_indice: bool = True`. Os padrões mantêm o inventário e os registros antigos como estão.
- `ramo_citavel` passa a preferir principal, depois integração, depois o mais recente (critério do `ramo_citado`).

### 2. Ingestão, seleção e expurgo (RF02, RNF02, C1)

- `aplicacao/ingerir.py`: depois do `capturar`, o núcleo classifica os ramos e filtra a captura (`selecionar(captura)`). Ficam as versões de arquivo que estão em ao menos um ramo do índice, com `ramos` cortado para esses ramos. A árvore do mapa continua sendo a do padrão.
- **Expurgo:** o `IndiceChroma.substituir` já recria a collection a cada ingestão. Um chunk que só existia em ramos que saíram não volta, e os que ficam vêm com a lista de ramos nova; o ramo apagado no remoto já sai pelo `fetch --prune`. Nada novo escreve no Chroma, e só o worker chama o `ingerir`.
- Metadado novo no chunk: `em_andamento` (verdadeiro quando o arquivo só está em ramos em andamento). Ele é gravado em todo chunk do repositório, falso nos que não são arquivo, porque o Chroma não casa condição com chave ausente.
- Catálogo: migração `020_classe_ramos.sql` em `repositorios_ramos` (`classe TEXT`, `no_indice INTEGER NOT NULL DEFAULT 1`). A lista continua com todos os ramos do remoto. Linha antiga, sem classe, é classificada na leitura.
- Registro (RNF03): `ResultadoIngestao` ganha `ramos` (nome, classe, no índice), `ramos_entraram` e `ramos_sairam`, pela diferença com o catálogo anterior (`listar_repositorios`). Tudo vai para o resultado do job em `jobs`.
- `Estimativa` ganha `ramos_no_indice` e `textos_todos_os_ramos`: o `--estimar` monta os chunks com e sem a regra, sem embedding, e o worker imprime quantos textos a regra poupa.
- `rag-worker reindexar` já chama `ingerir(reprocessar=True)`: a regra vale sem mudar o comando, e a reindexação grava o metadado novo nas collections.

### 3. Ramo nos commits e PRs (RF13, C2, A3)

- `ColetorGit.mensagens`: `MensagemCommit.ramos` com os ramos do remoto que contêm o commit (`git rev-list` por ramo, num mapa sha → ramos). Os commits continuam vindo de todos os ramos, como a linha do tempo.
- GitHub: `headRefName` e `baseRefName` na consulta de PRs (`DISCUSSOES_PRS`); `Discussao.ramos` com os dois. A camada bruta antiga não tem esses campos: o PR fica sem ramo até a próxima ingestão com rede (risco abaixo).
- `aplicacao/ativos.py` passa `ramos` ao ativo de commit e ao de PR; a issue fica sem.
- `IndiceChroma.buscar` com `ramo`: passa o chunk que tem o ramo em `ramos` ou cujo tipo não tem ramo (issue, mapa, linha do tempo, autoria, documento). Commit e PR de outro ramo deixam de ocupar o top-k (pendência "A3 e o ramo nomeado no modo simples").

### 4. Prioridade na busca e rótulo "em andamento" (RF12, RF14, RF06, B2)

- A porta `IndiceVetorial.buscar` ganha `em_andamento: bool | None = None`. Nulo: sem filtro. Falso: só os arquivos estáveis e os tipos sem ramo. Verdadeiro: só os arquivos em andamento. Os fakes de teste acompanham.
- `aplicacao/simples.py`: `buscar_por_classe`, compartilhada pelo `recuperar` e pelo `Ferramentas.buscar` do multiagente. Sem ramo nomeado, roda a busca estável; se ela não traz arquivo abaixo do limiar, roda a busca em andamento com o mesmo vetor (uma consulta a mais ao Chroma, sem embedding nem LLM). Com ramo nomeado, vale o filtro da SPEC-044, sem as duas etapas.
- `Chunk.fonte` e `Fonte`: `em_andamento` no rótulo ("caminho, L1–L9 (ramo feature/x, em andamento)") e no cabeçalho do trecho no contexto (`aplicacao/prompt.py`), para o modelo saber.
- Nota fixa, sem LLM, no fim da resposta que tem fonte em andamento: "Parte desta resposta vem de ramos em andamento (feature/x), que ainda não estão no principal nem na integração." As `INSTRUCOES` não mudam.
- `_com_aviso_do_ramo`: ramo do catálogo fora do índice recebe `SituacaoRamo.FORA_DO_INDICE` e o aviso "O ramo X existe em <repo>, mas não está no índice: entram o principal, a integração e os 5 ramos em andamento mais recentes." O filtro continua, e os commits do ramo ainda aparecem.

### 5. Interface (RNF03)

- Admin › Repositórios: a tabela de ramos (`tabela_ramos`) ganha "Classe" e "No índice", e o resumo do job mostra os ramos que entraram e saíram. Só leitura, sem caso de uso novo.

### Verificação de cada critério

| Critério | Como |
| --- | --- |
| Classe e "no índice" | teste do domínio e teste com repositório git falso (`master`, `Dev` e 8 features) no `ColetorGit` mais `Ingerir` |
| Principal e integração sempre, 5 em andamento | teste do `Ingerir` com o repositório falso |
| Expurgo | teste com `IndiceChroma` em `tmp_path`: duas ingestões; um ramo novo empurra o sexto para fora, e um ramo apagado sai |
| Registro e página | teste do resultado do job e `AppTest` da página de repositórios |
| Prioridade e rótulo | testes do `recuperar`, do `Ferramentas.buscar` e do `responder` nos dois modos, com índice falso |
| Ramo em commit e PR, filtro | testes do coletor, dos ativos e do filtro com o Chroma real |
| Aviso fora do índice | teste do `responder` |
| `ramo_citado` | teste de `ramo_citavel` |
| Reindexar e estimar | comando real no `fabricaTransparencia` e no `FabricaAD_backend` |
| Passo manual | roteiro em `docs/testes-manuais/043-ramos.md` |
| `lint-imports` e testes | `uv run lint-imports` e `uv run pytest` |

### Riscos

- **Índice antigo sem `em_andamento`:** a busca estável filtra por esse metadado. Sem reindexar, ela não traz arquivo, e tudo cai na segunda busca. O `/verificar` roda `rag-worker reindexar` antes do passo manual, e a nota vai para o `aprendizados.md`.
- **PR da camada bruta antiga sem ramo:** com ramo nomeado, esse PR sai do filtro até a próxima ingestão com rede. É aceitável: são os PRs que a SPEC-044 já não filtrava.
- **Commit em muitos ramos:** a lista de `ramos` cresce (até 56 no `FabricaAD_backend`). O Chroma aceita lista no metadado; o passo manual mede o tamanho da collection.
- **Muda o índice antes do congelamento:** é decisão do humano (2026-10-26). O golden e a SPEC-010 já nascem com a regra, e a abstenção que motivou a SPEC-044 fica medida no índice novo.

Requisitos e CBBs de cada parte: seleção e expurgo (RF02, RNF02, C1); classe e rótulo (RF12, RF15, B2); ramo nos A3 (RF13, C2); registro (RNF03); aviso (RF14). Métricas: a taxa de abstenção errônea nas perguntas com ramo e o Recall@k do golden, que conta qualquer versão do caminho como acerto (pendência do golden).

## Tarefas

- [x] 1. Domínio: `ClasseRamo`, `classificar`, campos `classe` e `no_indice` em `Ramo`, `ramo_citavel` por classe (testes do domínio).
- [x] 2. Catálogo: migração 020, com leitura e gravação de `classe` e `no_indice` em `repositorios_ramos` (teste do SQLite).
- [x] 3. Ingestão: seleção dos arquivos pelos ramos do índice, metadado `em_andamento`, registro dos ramos que entraram e saíram (testes do `Ingerir` com repositório git falso e do expurgo com Chroma em `tmp_path`).
- [x] 4. Estimativa: textos com e sem a regra no `--estimar` (testes do `Ingerir.estimar` e do worker).
- [x] 5. Ramo nos commits: `MensagemCommit.ramos` no `ColetorGit` e nos ativos (testes do coletor e dos ativos).
- [x] 6. Ramo nos PRs: `headRefName` e `baseRefName` no GitHub e nos ativos (testes do adaptador com resposta gravada e dos ativos).
- [x] 7. Filtro do Chroma: `ramo` sobre commit e PR, e o parâmetro `em_andamento` na porta, no adaptador e nos fakes (testes com Chroma real).
- [x] 8. Busca em duas etapas no modo simples e no multiagente (testes do `recuperar` e do `Ferramentas.buscar`).
- [x] 9. Rótulo "em andamento" na fonte e no contexto, e a nota fixa na resposta (testes do domínio, do `prompt` e do `responder` nos dois modos).
- [x] 10. Aviso do ramo fora do índice e `SituacaoRamo.FORA_DO_INDICE` (teste do `responder`).
- [x] 11. Interface: classe e "no índice" na tabela de ramos, e os ramos que entraram e saíram no job (`AppTest`).
- [x] 12. Documentos: `visao-geral.md`, `aprendizados.md` e o roteiro do passo manual em `docs/testes-manuais/043-ramos.md`.

## Verificação

**2026-10-26, commit `7994846`**, no Windows nativo, com `RAG_EMBEDDER=embeddinggemma` e `MODO_MULTIAGENTE=on`.

| Critério | Como | Resultado |
| --- | --- | --- |
| Classe e "no índice" no catálogo | `test_classe_ramo.py`, `test_ingerir_ramos.py` (`master`, `Dev` e 8 features), `test_sqlite.py`; no banco real, os 8 ramos do `fabricaTransparencia` com classe | Passou |
| Principal e integração sempre, 5 em andamento | `test_ingerir_ramos.py`; no real, `master` e `dev` mais os 5 em andamento mais recentes | Passou |
| Expurgo | `test_expurgo_no_chroma_real` (Chroma em `tmp_path`: ramo empurrado e ramo apagado saem, a lista de ramos do README muda) | Passou |
| Registro e página | `test_registro_traz_ramos_que_entraram_e_sairam`, `AppTest` `test_pagina_mostra_quantos_ramos_ficaram_no_indice` | Passou |
| Prioridade e rótulo "em andamento" | `test_busca_em_andamento.py` (simples e multiagente), `test_em_andamento_resposta.py` (nota fixa nos dois modos) | Passou |
| Ramo em commit e PR, filtro | `test_git.py` (ramos do commit com git real), `test_rastreador.py`, `test_ativos.py`, `test_chroma.py` (Chroma real e falso); na reindexação real, os 121 commits têm `ramos`, e os 26 PRs não, porque a camada bruta é anterior aos campos `headRefName` e `baseRefName` (risco previsto no Plano) | Passou |
| Aviso do ramo fora do índice | `test_ramo_fora_do_indice_avisa_que_existe_e_nao_foi_ingerido` | Passou |
| `ramo_citado` por classe | `test_citado_prefere_principal_depois_integracao_depois_o_mais_recente` | Passou |
| Reindexar e estimar | `rag-worker ingerir --estimar --reprocessar` nos dois repositórios e `rag-worker reindexar` (2 repositórios, 0 documentos, 0 falhas, 10 min 28 s); todos os 266 chunks do `fabricaTransparencia` com `em_andamento`, 58 arquivos em andamento | Passou |
| Passo manual | Roteiro [`043-ramos.md`](../../testes-manuais/043-ramos.md) | **Não feito:** o humano adiou ("mais tarde vejo isso"); só a parte do `FabricaAD_backend` foi anotada, pela estimativa |
| `lint-imports` | `uv run lint-imports` | Passou (9 contratos) |
| Testes | `uv run pytest` com `PYTHONUTF8=1` | Passou, com as 5 falhas conhecidas do Windows (link simbólico no `test_git.py`, lançador no `test_servidor.py`), as mesmas de antes da entrega |

Estimativas (sem embedding):

| Repositório | Ramos no índice | Textos a embeddar | Textos poupados |
| --- | --- | --- | --- |
| `fabricaTransparencia` | 7 de 8 | 256 | 93 de 349 (27%) |
| `FabricaAD_backend` | 7 de 56 | 327 | 170 de 497 (34%) |

Ramos do `fabricaTransparencia` depois da reindexação: `master` (principal), `dev` (integração), `2025-08`, `FEAT-27`, `REFACTOR-29`, `FEAT-25` e `FEAT-22` (em andamento, no índice) e `feature/new-version` (em andamento, **fora**: o último commit é de 2024-09-01, o mais antigo dos em andamento). O `docker-compose.yml` saiu do índice com ele. O `FabricaAD_backend` está só na camada bruta, fora do catálogo; por isso a reindexação não passou por ele.

```
5 failed, 1220 passed, 4 deselected, 8 warnings in 210.67s (0:03:30)
Contracts: 9 kept, 0 broken.
reindexado: fabricadesoftware-ifc/fabricaNeeds_backEnd
reindexado: fabricadesoftware-ifc/fabricaTransparencia
2 repositórios, 0 documentos, 0 falhas
```

## Revisão acadêmica

**2026-10-27, commit `7e479b2`.**

**Objetivos e CBBs:** objetivos específicos 3 (identificação, captura e classificação, com a regra de ramos) e 4 (a recuperação rotula a origem e avisa quando o ramo está fora), na etapa de projeto e desenvolvimento da DSR. CBBs C1 (captura seletiva e expurgo), C2 (classe do ramo e ramo nos A3) e B2 (prioridade, rótulo e aviso). RF02, RF12, RF14, RF15, RNF02 e RNF03.

Passaram sem ressalva: rastreio, RAG e não agente (a segunda busca vai ao Chroma, sem LLM), taxonomia e A3, avaliação honesta (um só caminho no `responder`, nos dois modos) e divergências com a skill.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| Ramo antigo com conteúdo exclusivo fica fora do índice (`feature/new-version`) | Aceitar como está; o aviso `fora_do_indice` evita a abstenção muda | Aceito, como delimitação no texto; pendência fechada em `pendencias.md` |
| Passo manual da spec ficou aberto | Registrar como pendência e seguir para o `/pr` | Pendência "Passo manual da SPEC-043", em "Ambiente e verificação adiada" |
| O limite de 5 ramos não tem justificativa empírica; a poupança é de 27 a 34% e a cota não pesa com o embedder local | Aceitar como parâmetro fixo; justificar pela precisão | Aceito, como delimitação; pendência "Limite de 5 ramos e relatório da rodada" |
| A nota fixa distorce a fidelidade; ramo em andamento e ramo fora do índice sem pergunta no golden | Estender as pendências | Pendência "Nota fixa de ramo em andamento e a fidelidade" (SPEC-011) e pendência do golden (SPEC-004) |
| O conjunto de ramos depende da data da ingestão | O relatório da SPEC-010 lista os ramos indexados, com classe e SHA | Pendência "Limite de 5 ramos e relatório da rodada" (SPEC-010) |

**Para o texto:**

- **Cap. 4:** a regra de três classes de ramo (principal, integração, em andamento) com a justificativa pela precisão, e a tabela de poupança (`fabricaTransparencia`: 7 de 8 ramos e 93 de 349 textos poupados; `FabricaAD_backend`: 7 de 56 ramos e 170 de 497). Também a busca em duas etapas, com o rótulo "em andamento" e a nota fixa. O motivo de cada escolha está no ADR-0027.
- **Delimitações:** o 5 é parâmetro fixo, e o ramo antigo com conteúdo exclusivo fica fora, com aviso.
- **Cap. 5:** a taxa de abstenção errônea nas perguntas que nomeiam ramo, antes (SPEC-044) e depois da regra. Depende do golden.
- **Perguntas da banca:** "por que 5 ramos?", "a regra não perde o trabalho que só existe num ramo antigo?" e "a nota de ramo em andamento entra na fidelidade?".

## Desvios e notas

- Altera a parte "todos os ramos" do ADR-0017 (Aceito); por isso o ADR-0027 nasce Proposto. Medir, com `rag-worker ingerir --estimar`, quanto a regra poupa de embeddings no `FabricaAD_backend` (56 ramos).
- Sugestão fora do escopo: oferecer no admin o limite de ramos em andamento (hoje 5, fixo).
- Roadmap de 2026-10-25 (segundo): dividida. Saíram para a SPEC-044 o ramo nomeado na pergunta, o nome oficial do ramo e o aviso de onde o conteúdo está; os critérios passaram de 13 para 10. Vai para depois da avaliação, porque muda o índice avaliado (pendência "Ramos e prazo").
- Tarefa 1: `ClasseRamo`, `classificar` e os nomes ficaram em `dominio/inventario.py`, ao lado de `Ramo`, e não em `dominio/ramos.py` como dizia o Plano: lá, `inventario` importaria a classe de `ramos`, e `ramos` importaria `Ramo` de `inventario`.
- Tarefa 2: o ramo registrado antes da migração 020 volta com `classe` nula e `no_indice` verdadeiro, sem ser classificado na leitura, como dizia o Plano. Assim o catálogo devolve o que gravou, e o `no_indice` verdadeiro é o fato daquela ingestão (ADR-0017). Quem precisa da classe de um ramo antigo a calcula pelo nome, como o `ramo_citavel`.
- Tarefa 8: a busca estável filtra `em_andamento` com `$ne: True`, e não com `= falso`. No Chroma 1.5.9, o `$ne` casa também a chave ausente (conferido; vai para o `aprendizados.md`). Assim uma collection anterior à SPEC-043 fica toda estável e a busca não volta vazia antes do `rag-worker reindexar`, o que muda o primeiro risco do Plano: sem reindexar, nada se perde, só não há a separação. A função compartilhada se chama `buscar_nos_repositorios`, não `buscar_por_classe`.
- Tarefa 11: o resumo do job na página não mudou. Ele já lista todas as chaves do resultado, e `ramos_entraram`, `ramos_sairam`, `classe_dos_ramos` e `ramos_fora_do_indice` aparecem por ali. O expansor de ramos ganhou as colunas "Classe" e "No índice", o título "Ramos (N, M no índice)" quando algum ramo ficou fora e uma legenda com a regra.
- Verificação (2026-10-26): o `feature/new-version`, o ramo do `docker-compose.yml` que motivou a spec, é o em andamento mais antigo (2024-09-01) e ficou fora do índice pela regra dos 5 mais recentes. O humano manteve a regra e ajustou o passo manual (aviso no `feature/new-version`, rótulo no `FEAT-27`). Ficou como pendência para a revisão: um ramo antigo com conteúdo exclusivo fica de fora.
