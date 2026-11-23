# Armazenamento de dados

**Status:** conferido contra o código em 2026-11-02 (SPEC-053), até a migração 023; a migração 025 e a avaliação entraram em 2026-11-22 (SPEC-057).

Este documento registra cada lugar onde o sistema guarda dados: o que é, onde fica, o formato, quem escreve e quem lê, para que serve, se pode ser refeito e que dado sensível guarda. Serve para operar o servidor, para descrever a instanciação no Cap. 4 e para quem assumir o sistema.

Os tamanhos e o crescimento estão em [`capacidade.md`](capacidade.md); o backup e a restauração, em [`operacao-servidor.md`](../processo/operacao-servidor.md). A visão da arquitetura está em [`visao-geral.md`](visao-geral.md).

## Visão geral

Tudo o que não se baixa de novo fica no volume `dados`, montado em `/dados` no app e no worker (`RAG_DIR_DADOS`; fora do Compose, a pasta `dados/` da raiz). Os pesos do embedder local ficam no volume `modelos`. Os dois volumes são do Compose ([ADR-0012](../adr/0012-entrega-docker-compose.md)).

```text
/dados
├── bruto/                      camada bruta (ADR-0009)
│   ├── <owner>/<nome>/         clone do repositório, só o .git
│   ├── <owner>/<nome>.discussoes.json
│   ├── <owner>/<nome>.autores.json
│   └── documentos/             documentos enviados, pelo hash
├── avaliacao/<rodada>/         rodada de avaliação (SPEC-057), só na máquina local
├── chroma/                     índice vetorial (ADR-0003)
└── catalogo.db                 banco operacional, SQLite em WAL (ADR-0008)
/modelos                        pesos do embedder local (ADR-0023)
```

| Armazenamento | Onde | Formato | Escreve | Lê | Pode ser refeito? |
| --- | --- | --- | --- | --- | --- |
| Clones | `/dados/bruto/<owner>/<nome>/` | repositório git sem cópia de trabalho | worker | worker | Sim, do GitHub |
| Issues e PRs | `/dados/bruto/<owner>/<nome>.discussoes.json` | JSON da GraphQL | worker | worker | Sim, do GitHub |
| Autores | `/dados/bruto/<owner>/<nome>.autores.json` | JSON SHA → login | worker | worker | Sim, do GitHub |
| Documentos enviados | `/dados/bruto/documentos/` | original e `<hash>.partes.json` | app (original), worker (partes) | worker | **Não**: o original só existe aqui |
| Camada prata | memória do worker | objetos `Ativo` | worker | worker | Sim, da camada bruta, a cada ingestão |
| Índice | `/dados/chroma/` | ChromaDB (SQLite e segmentos HNSW) | só o worker | app, worker | Sim, da camada bruta (`rag-worker reindexar`) |
| Banco operacional | `/dados/catalogo.db` (com `-wal` e `-shm`) | SQLite | app, worker | app, worker | **Não**: usuários, consultas e perfis só existem aqui |
| Golden | `avaliacao/golden.jsonl`, no repositório | JSONL, uma pergunta por linha | o autor, à mão | CLI de avaliação | Não: versionado no git |
| Rodada de avaliação | `/dados/avaliacao/<rodada>/` | `registro.json`, `saidas.jsonl`, `julgamentos.jsonl`, `relatorio.md` e `relatorio.json` | CLI de avaliação | CLI de avaliação | Em parte: o relatório sai das saídas e do cache sem o LLM; as saídas e os julgamentos custam chamadas ao LLM |
| Pesos do embedder | `/modelos` (`HF_HOME`) | cache do Hugging Face | app, worker (no primeiro uso) | app, worker | Sim, baixam de novo |
| Logs | Docker, `json-file` | texto | app, worker | operador | Não precisam: rotação de 3 arquivos de 10 MB |
| Configuração | `.env` na raiz | `CHAVE=valor` | operador | só `composicao/settings.py` | Não: guarda os segredos |

### Fluxo

```mermaid
flowchart LR
    GH[GitHub<br/>git e GraphQL] -->|worker: clone, fetch, coleta| BR[(Camada bruta<br/>/dados/bruto)]
    UP[Envio de documento<br/>app] -->|original| BR
    BR -->|worker: ativos, classe,<br/>máscara de segredos| PR[Camada prata<br/>memória do worker]
    PR -->|worker: chunking<br/>e embedding| IX[(Índice<br/>/dados/chroma)]
    PR -->|worker: SHA, ramos,<br/>contagens| DB[(catalogo.db)]
    IX -->|app: busca| RE[responder]
    RE -->|resposta com fontes| US[Usuário]
    RE -->|app: registro| CO[(consultas,<br/>consultas_etapas,<br/>mensagens)]
    CO --- DB
```

A CLI de avaliação (`rag-avaliacao`, SPEC-057) usa o mesmo `responder`, só lendo o índice, e grava as consultas com a origem `avaliacao`, fora do painel de uso. O congelamento do índice durante a rodada é conferido no fim, não imposto (RF19); a seção [Avaliação](#avaliação) traz os arquivos.

## Camada bruta

A camada bruta guarda o que veio de fora como veio, para que a ingestão possa ser refeita sem o GitHub ([ADR-0009](../adr/0009-camada-bruta-em-disco.md)). `rag-worker ingerir --reprocessar` e `rag-worker reindexar` leem só daqui. Nada da camada bruta passa pelo app, exceto o original do documento enviado.

### Clones

- **Onde:** `/dados/bruto/<owner>/<nome>/`, gravado por `adaptadores/git.py` (`ColetorGit`).
- **Formato:** clone git com todo o histórico e todos os ramos do remoto, sem cópia de trabalho (`--no-checkout`). Clones antigos podem ter a cópia, que nada lê; [`operacao-servidor.md`](../processo/operacao-servidor.md) mostra como apagá-la.
- **Escreve e lê:** o worker, na ingestão e na sincronização (clone ou `fetch`); ninguém mais.
- **Para quê:** fonte das versões de arquivo de cada ramo do índice, dos commits e das mensagens de commit, dos ramos e das pontas (RF03, RF15; [ADR-0017](../adr/0017-ingerir-todos-os-ramos.md), [ADR-0027](../adr/0027-ramos-principais-e-em-andamento.md)).
- **Refeito:** sim, clonando de novo do GitHub.
- **Dado sensível:** o histórico git traz o e-mail de cada autor de commit. Ele não sai do clone: o worker troca o e-mail por um id opaco (SHA-256 truncado) e depois pelo login do GitHub (RF13, RNF04). O token não fica no clone: vai num cabeçalho HTTP, fora da URL e do `.git/config` (RNF05).

### Issues e PRs (`<nome>.discussoes.json`)

- **Onde:** `/dados/bruto/<owner>/<nome>.discussoes.json`, gravado por `adaptadores/github/rastreador.py`.
- **Formato:** JSON `{"issues": [...], "pullRequests": [...]}`, com os nós como vieram da GraphQL. A sincronização busca só o que mudou desde a última data gravada e mescla; a gravação é atômica (arquivo temporário e `os.replace`).
- **Escreve e lê:** o worker.
- **Para quê:** fonte das issues e dos PRs, das discussões e da linha do tempo (RF03, RF15, classes A3 (Decisão) e A4 (Processo)).
- **Refeito:** sim, pela GraphQL.
- **Dado sensível:** o texto vem sem máscara, como está no GitHub, e pode ter segredo colado; a máscara é aplicada na camada prata (RF18). Os autores aparecem pelo login.

### Autores (`<nome>.autores.json`)

- **Onde:** `/dados/bruto/<owner>/<nome>.autores.json`, gravado por `adaptadores/github/identidades.py`.
- **Formato:** JSON `{sha: login ou null}`, um par por SHA já consultado, acumulado entre sincronizações.
- **Escreve e lê:** o worker.
- **Para quê:** trocar o autor de cada commit pelo handle do GitHub, para a autoria (RF13, classe A5 (Autoria)).
- **Refeito:** sim, pela GraphQL.
- **Dado sensível:** nenhum e-mail; só o login público.

### Documentos enviados

- **Onde:** `/dados/bruto/documentos/`, por `adaptadores/documentos/armazem.py` (`ArmazemEmDisco`).
- **Formato:** o original como `<hash><extensão>` (o hash é o do conteúdo) e as partes extraídas como `<hash>.partes.json`. Cada versão enviada tem o seu hash e o seu original.
- **Escreve e lê:** o app grava o original no envio e enfileira a indexação (RF02); o worker lê o original, grava as partes e indexa.
- **Para quê:** documentos da Fábrica fora dos repositórios, com a classe A2 (Documentação) ou A4 (Processo) (RF04, SPEC-016).
- **Refeito:** o original, **não**: só existe aqui. As partes, sim, do original.
- **Dado sensível:** o original fica como foi enviado e pode ter segredo; as partes já estão mascaradas (RF18).

## Camada prata

- **Onde:** na memória do worker, durante a ingestão. Não fica em disco.
- **Formato:** objetos `Ativo` (`dominio/ingestao/ativo.py`): versões de arquivo dos ramos do índice, issues, PRs, commits, ativos de autoria, o mapa do repositório e a linha do tempo, cada um com a classe (RF15), o texto com segredos mascarados (RF18) e os autores pelo handle. O detalhe de cada tipo de ativo está em [`visao-geral.md`](visao-geral.md#camadas-de-dados).
- **Escreve e lê:** o worker, entre a camada bruta e o índice.
- **Para quê:** dar classe (RF15), máscara de segredos (RF18) e autoria pelo handle (RF13) a cada ativo antes do chunking e do embedding, sem gravar em disco nada que ainda não foi mascarado.
- **Refeito:** sim, a cada ingestão.
- **Dado sensível:** nenhum; é aqui que a máscara de segredos é aplicada.

## Índice (ChromaDB)

- **Onde:** `/dados/chroma/`, pelo cliente persistente do Chroma (`adaptadores/chroma.py`, `IndiceChroma`).
- **Escreve:** só o worker (ingestão, sincronização, indexação de documento, remoção). **Lê:** o app, no `responder`, e a CLI de avaliação, no mesmo `responder` e no validador do golden (um contrato do import-linter impede a avaliação de chegar à ingestão).
- **Para quê:** a busca semântica do `responder` (RF05, RF12) e a fonte clicável de cada resposta.
- **Refeito:** sim, da camada bruta, com `rag-worker reindexar` ([ADR-0009](../adr/0009-camada-bruta-em-disco.md)).
- **Dado sensível:** nenhum segredo (o texto já vem mascarado) e nenhum e-mail (os autores são handles).

### Collections

Uma collection por repositório e uma de documentos, por configuração de embedding e de chunking ([ADR-0003](../adr/0003-chromadb-collection-por-repositorio.md)):

| Collection | Nome | Código |
| --- | --- | --- |
| Repositório | `repo-<owner>-<nome>__<embedder>__<chunking>`, com owner e nome em minúsculas e o que não é letra ou dígito trocado por `-` | `aplicacao/ingestao/colecoes.py`, `nome_colecao` |
| Documentos | `documentos__<embedder>__<chunking>` | `aplicacao/ingestao/indexacao_documentos.py`, `nome_colecao_documentos` |

- `<embedder>` é o nome que o adaptador dá ao modelo. No embedder local, é `<modelo>-<dimensão>-<7 primeiros caracteres da revisão dos pesos>` (`adaptadores/embedder_local.py`): trocar a revisão é trocar de modelo e gera outra collection (RNF03, [ADR-0023](../adr/0023-embedder-local-embeddinggemma-2.md)). No Gemini, é `<modelo>-<dimensão>`.
- `<chunking>` é o nome da janela; o padrão é `janela-60-15` (60 linhas, 15 de sobreposição).
- O nome da collection de cada repositório fica em `repositorios.colecao`; o de cada documento, em `documentos.colecao`.

### O chunk

Cada chunk guarda três coisas:

- **Texto:** o trecho do ativo, já mascarado.
- **Embedding:** o vetor do modelo configurado (768 dimensões no EmbeddingGemma 2 e no Gemini, 1.024 no Harrier). O HNSW gravado na collection vai para o registro da ingestão (RNF03).
- **Id:** `<caminho>@<12 caracteres do blob>:<linha inicial>-<linha final>`; no documento, `doc-<documento_id>:<parte>:<linha inicial>-<linha final>`. A sincronização compara por esse id e só embeda o texto novo ou mudado (SPEC-015).

Os metadados gravados por `_metadados` em `adaptadores/chroma.py`:

| Metadado | Quando | O que é |
| --- | --- | --- |
| `owner`, `repositorio` | chunk de repositório | O repositório de origem |
| `em_andamento` | chunk de repositório | Se veio só de ramo em andamento (SPEC-043) |
| `documento_id`, `documento` | chunk de documento | O id em `documentos` e o nome |
| `parte`, `rotulo_parte` | chunk de documento | A parte extraída (página, seção) e o rótulo dela |
| `documento_versao` | chunk de documento | A versão indexada |
| `caminho` | sempre | Caminho do arquivo ou identificador do ativo (issue, PR, commit, `linha-do-tempo/<início>/<fim>`) |
| `classe` | sempre | Classe do ativo, A1 a A5 (RF15) |
| `tipo_fonte` | sempre | Arquivo, issue, PR, commit, documento etc. |
| `sha` | sempre | SHA da ingestão que gravou o chunk (RNF03) |
| `linha_inicial`, `linha_final` | sempre | Linhas do trecho, para o link |
| `hash_ativo` | sempre | Hash do ativo de origem |
| `blob` | sempre | Blob git da versão do arquivo (SPEC-024) |
| `ramo_citado` | sempre | Ramo usado no link da fonte (ADR-0017, ADR-0027) |
| `ramos` | só se houver | Ramos do índice que contêm a versão; o Chroma recusa lista vazia |
| `autores` | só se houver | Handles do GitHub (RF13) |
| `data` | só se houver | `AAAA-MM-DD` de issue, PR, commit e linha do tempo (SPEC-025) |

Collections anteriores à SPEC-024, à SPEC-043, à SPEC-008 e à SPEC-025 podem não ter `blob`, `ramos`, `ramo_citado`, `em_andamento`, `autores` ou `data`; a leitura aceita a falta.

## Banco operacional (SQLite)

- **Onde:** `/dados/catalogo.db`, com `catalogo.db-wal` e `catalogo.db-shm` ao lado, em WAL para o app e o worker escreverem ao mesmo tempo ([ADR-0008](../adr/0008-sqlite-wal.md)). Os adaptadores estão em `adaptadores/sqlite/`.
- **Esquema:** as migrações de `adaptadores/sqlite/migracoes/`, aplicadas em ordem na abertura (`database.py`); a versão fica em `PRAGMA user_version`. `repositorios_nova` é só temporária da migração 002.
- **Refeito:** **não**. É o único dado que precisa de backup de verdade ([`operacao-servidor.md`](../processo/operacao-servidor.md#backup-e-restauração)).

| Tabela | Conteúdo | Escreve | Lê | Para quê | Dado sensível |
| --- | --- | --- | --- | --- | --- |
| `repositorios` | owner, nome, SHA, collection, chunks por classe, data da ingestão, pausa | worker; app (pausa) | app, worker | Escopo da busca e estado da ingestão (RF03, RNF03) | — |
| `repositorios_ramos` | ramos do remoto na última ingestão, com ponta, classe e se entrou no índice | worker | app, worker | Citação do ramo e ramo nomeado na pergunta (ADR-0027, SPEC-044) | — |
| `inventario` | levantamento dos repositórios da organização: linguagem, tamanho, README, docs, ADRs, discussões, datas | worker | app | Escolher o que ingerir (SPEC-002) | — |
| `inventario_ramos` | ramos de cada repositório levantado | worker | app | Idem | — |
| `projetos` | nome e visibilidade (aberto ou restrito) | app | app, worker | Agrupar repositórios e documentos (SPEC-028) | — |
| `projeto_repositorios` | vínculo projeto ↔ repositório | app | app | Escopo da conversa | — |
| `projetos_usuarios` | membros do projeto restrito | app | app | Permissão por projeto (ADR-0016) | **e-mail** |
| `usuarios` | e-mail, papel, ativo, versão do termo aceita | app | app | Entrada e papel (RF11, SPEC-014) | **e-mail** |
| `perfis` | versões do perfil: modelo, temperatura, `top_k`, limiar, modelos por papel, política; só INSERT | app | app | Comportamento editável e reprodutível (SPEC-006, SPEC-017) | — |
| `jobs` | fila: tipo, parâmetros, status, quem pediu, datas, resultado, erro, progresso | app e worker (enfileiram); worker (executa) | app, worker | Trabalho longo fora da interface (RF02) | **e-mail** em `solicitado_por` (auditoria do admin) |
| `agenda_sincronizacao` | uma linha: ativa, intervalo, última execução, quem alterou | app; worker (última execução) | app, worker | Sincronização periódica (SPEC-015) | **e-mail** em `alterada_por` |
| `documentos` | documento enviado: hash, nome, formato, classe, tamanho, collection, partes, chunks, descrição, versão atual | app; worker (indexação) | app, worker | Documentos fora dos repositórios (RF04, SPEC-016) | — |
| `documentos_versoes` | cada versão enviada, com o hash | app | app, worker | Versões do documento | — |
| `documentos_projetos` | vínculo documento ↔ projeto | app | app | Escopo e permissão | — |
| `conversas` | escopo fixo e título | app | app | Chat com histórico (SPEC-007) | usuário pseudônimo |
| `mensagens` | histórico da conversa, com a resposta e as fontes | app | app | Idem | — |
| `compartilhamentos` | link de conversa: hash do token, conversa, última mensagem incluída, criação e revogação; no máximo um ativo por conversa; sai em cascata com a conversa | app | app | Conversa compartilhada só leitura (RF20, SPEC-056, ADR-0034) | — (sem e-mail nem quem recebeu; o token só existe no link) |
| `consultas` | registro de cada pergunta: escopo, ativos recuperados, perfil, modelo, embedder com a revisão, latência, tokens, resposta, fontes, abstenção e origem, modo, plano, veredito, ramo; desde a migração 025, a `origem` (`chat` ou `avaliacao`) e o `contexto` fixo lido (mapa e linha do tempo, no formato de `ativos`, separado dos recuperados) | app; CLI de avaliação | app (painel, só as de `chat`); relatório de uso | Reprodutibilidade e métricas (RNF03, RF14, RF19, SPEC-013, SPEC-057) | usuário pseudônimo |
| `consultas_etapas` | uma linha por chamada ao LLM no modo multiagente | app | app | Explicar o caminho da resposta (SPEC-039) | erro mascarado |
| `feedback` | um voto por consulta, com o comentário | app | app | Avaliação pelo usuário (SPEC-018) | usuário pseudônimo; comentário mascarado |

O detalhe das colunas está nas migrações, com um comentário por coluna.

## Pesos do embedder

- **Onde:** volume `modelos`, montado em `/modelos` (`HF_HOME`), dividido pelo app e pelo worker.
- **Formato:** cache do Hugging Face, com a revisão fixada na composição ([ADR-0023](../adr/0023-embedder-local-embeddinggemma-2.md)).
- **Escreve e lê:** quem carrega o embedder primeiro baixa; os dois leem. Com `RAG_EMBEDDER=gemini`, nada vai para cá.
- **Para quê:** calcular os embeddings em CPU, no worker para indexar e no app para a pergunta, sem depender de API externa (ADR-0023).
- **Refeito:** sim, baixa de novo. A revisão fixada garante o mesmo vetor (RNF03).
- **Dado sensível:** nenhum.

## Logs

- **Onde:** no Docker, com o driver `json-file` e rotação de 3 arquivos de 10 MB por contêiner (`docker/compose.yaml`). Lidos com `docker compose logs`.
- **Escreve:** o app e o worker (progresso da ingestão no stderr, erros). **Lê:** o operador.
- **Para quê:** acompanhar o worker e diagnosticar falhas na operação ([`operacao-servidor.md`](../processo/operacao-servidor.md)); o registro de cada pergunta fica em `consultas`, não aqui.
- **Refeito:** não precisa; não é dado do sistema.
- **Dado sensível:** nenhum por regra: segredos são mascarados antes de qualquer registro e o token não aparece (RF18, RNF05).

## Configuração (`.env`)

- **Onde:** `.env` na raiz do projeto, fora do Git; o Compose o entrega aos contêineres.
- **Escreve:** o operador. **Lê:** só `composicao/settings.py` (RNF05).
- **Para quê:** chaves das APIs, token do GitHub (só leitura), sal do pseudônimo, modo de login, embedder, `RAG_DIR_DADOS`, `MODO_MULTIAGENTE`.
- **Refeito:** não; guarde-o fora do servidor. Perder o sal do pseudônimo quebra o vínculo entre o usuário e as suas conversas, consultas e votos.
- **Dado sensível:** todos os segredos do sistema.

## Avaliação

O golden é do autor e fica versionado em `avaliacao/golden.jsonl`, com o formato em `avaliacao/README.md`; `RAG_GOLDEN` aponta para outro arquivo. A rodada (SPEC-057) roda na máquina local, com o app e o worker parados, e grava em `RAG_DIR_DADOS/avaliacao/<rodada>/`:

| Arquivo | Conteúdo | Escreve | Lê | Para quê | Dado sensível |
| --- | --- | --- | --- | --- | --- |
| `registro.json` | o commit do código, a versão do perfil com o limiar, o top-k, a temperatura e o mapa papel → modelo, a política (se houver), o hash das instruções de cada configuração, as bibliotecas, o HNSW de cada collection, o embedder, a data de coleta das discussões, o escopo de cada pergunta em cada configuração e o congelamento (SHAs, ramos, documentos e perfil) no início e no fim, com a situação | `rag-avaliacao rodar` | `rodar`, `julgar`, `relatorio` | Reproduzir a rodada (RNF03, RF19) | — |
| `saidas.jsonl` | uma linha por tentativa de configuração e pergunta: a resposta bruta, os trechos por agente com o texto, o contexto fixo com o texto, as notas do núcleo, o plano, as etapas, a latência e os tokens; a pendente fica com o erro | `rodar` | `julgar`, `relatorio` | Métricas sem juiz e entrada do juiz, sem chamar o LLM nem o Chroma | — (o texto já vem mascarado da ingestão; autoria pelo handle) |
| `julgamentos.jsonl` | o cache do juiz: a chave da entrada (pergunta, resposta e contexto ou referência), a métrica, o valor, o juiz com a versão do RAGAS, a temperatura e o hash dos prompts, e o que o tratamento tirou | `rag-avaliacao julgar` | `julgar`, `relatorio` | Fidelidade e correção factual (ADR-0004, ADR-0035) | — |
| `relatorio.md`, `relatorio.json` | as métricas por configuração e categoria, o resultado central e o custo por papel | `rag-avaliacao relatorio` | o autor | Cap. 5 | — |

O relatório de uso do estudo naturalístico (`rag-avaliacao uso`) lê uma cópia do `catalogo.db` da versão de teste, só para leitura (`mode=ro`) e sem migrar, e imprime as contagens em Markdown, sem o texto das perguntas nem dos comentários (RNF04). A SPEC-058 versiona o registro e o relatório da rodada real.

## Dados sensíveis

| Dado | Onde fica | Regra |
| --- | --- | --- |
| E-mail de usuário | `usuarios`, `projetos_usuarios`, `jobs.solicitado_por`, `agenda_sincronizacao.alterada_por` | Nunca no log de consultas, nas conversas nem no voto, que usam o pseudônimo (RNF04) |
| E-mail de autor de commit | Só no histórico do clone | O índice e a resposta usam o handle do GitHub (RF13, RNF04) |
| Usuário pseudônimo | `consultas`, `conversas`, `feedback` | HMAC-SHA256 com o sal do `.env` (`adaptadores/sistema/pseudonimo.py`). O relatório de uso só conta os distintos |
| Segredo em código, issue ou documento | Clone, `.discussoes.json` e original do documento, como vieram | Mascarado na camada prata, antes do embedding; nunca no índice nem na resposta (RF18) |
| Chaves e token | `.env` | Só `composicao/settings.py` lê (RNF05) |

## Ciclo de vida

O que cada operação do worker apaga ou mantém. Todas rodam como job da fila (RF02) ou pela CLI do worker.

| Operação | Camada bruta | Índice | SQLite |
| --- | --- | --- | --- |
| Primeira ingestão | Clona e coleta issues, PRs e autores | Cria a collection | Grava `repositorios` e `repositorios_ramos` |
| Sincronização (job `ingestao`, manual ou pela agenda) | `fetch` no clone; mescla o que mudou no `.discussoes.json`; acrescenta SHAs novos ao `.autores.json` | Aplica só a diferença: acrescenta, substitui e apaga pelo id do chunk. O que só estava em ramo que saiu do conjunto sai (expurgo, [ADR-0027](../adr/0027-ramos-principais-e-em-andamento.md)). Se a collection não existe, é criada | Atualiza SHA, ramos, contagens e data |
| Reprocessamento (`ingerir --reprocessar`) | Só lê, sem o GitHub | Refaz a collection inteira (`substituir`) | Idem |
| Reindexação (`rag-worker reindexar`) | Só lê | Grava as collections do embedder novo para cada repositório e documento. As do embedder anterior **ficam** (SPEC-033) e ocupam disco até uma remoção manual | Atualiza `colecao` em `repositorios` e `documentos` |
| Remoção de repositório (job `remocao`) | **Fica** no disco; a limpeza é manual | Apaga a collection | A linha de `repositorios` fica, sem SHA, collection nem data, porque o `inventario` aponta para ela; saem `repositorios_ramos` e `projeto_repositorios`. `consultas` e `mensagens` antigas ficam |
| Envio de nova versão de documento | O app grava o original da versão; os anteriores ficam | O worker troca os chunks do documento | Linha nova em `documentos_versoes`; `documentos.versao` sobe |
| Remoção de documento (job `remocao_documento`) | Apaga o original e as partes de **todas** as versões | Apaga os chunks do documento | Apaga `documentos` e, em cascata, `documentos_versoes` e `documentos_projetos` |
| Expurgo de ramos | Fica no clone (o histórico é do git) | Sai na próxima sincronização, como na linha acima | `repositorios_ramos.no_indice` vira 0 |

Nada apaga `consultas`, `consultas_etapas`, `conversas`, `mensagens` nem `compartilhamentos` (o link revogado fica, com a data): o registro é a base da avaliação e do painel (RNF03, RF19). Em `feedback`, só o voto retirado pelo usuário apaga a linha (`FeedbacksSqlite.retirar`). `perfis` também não se apaga, por gatilho.

## Manter este documento

Ao criar uma migração, um metadado de chunk ou um arquivo novo no volume, atualize este documento. A conferência da SPEC-053 diz o que falta:

```sh
for t in $(grep -hoP "CREATE TABLE \K\w+" src/rag_fabrica/adaptadores/sqlite/migracoes/*.sql | grep -v _nova | sort -u); do grep -q "\`$t\`" docs/arquitetura/dados.md || echo "falta tabela $t"; done
for m in $(sed -n '/^def _metadados/,/return metadados/p' src/rag_fabrica/adaptadores/chroma.py | grep -oP '"\K[a-z_]+(?=")' | sort -u); do grep -q "\`$m\`" docs/arquitetura/dados.md || echo "falta metadado $m"; done
```
