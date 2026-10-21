# SPEC-009: Entrega com Docker Compose

- **Status:** Concluída (2026-10-20)
- **Tipo:** chore
- **Requisitos:** RNF07
- **CBBs:** Suporte
- **ADRs relacionados:** ADR-0012
- **Depende de:** SPEC-002
- **Marco:** Núcleo (2026-10-25)
- **Branch:** `chore/009-docker-compose`
- **PR:** [#22](https://github.com/gabriel04alves/rag-fabrica/pull/22)

## Objetivo

App e worker sobem numa máquina limpa com um comando, com volumes para ChromaDB, SQLite e a camada bruta. É a forma de entrega do artefato ao orientador e à banca.

## Fora do escopo

- HTTPS e endereço público (SPEC-014).
- Infraestrutura de nuvem própria (fora do escopo dos requisitos).
- Serviço da CLI de avaliação no Compose: a CLI chega com a SPEC-010, que acrescenta o serviço ou o comando avulso.
- Publicar a imagem num registro (GHCR, Docker Hub): a entrega é o repositório mais o `docker compose up`.
- Porta aberta para a rede: até o login da SPEC-014, todo acesso é o admin local, então o app só escuta em `127.0.0.1`.
- Migrar os dados locais de `dados/` para o volume: fica uma instrução no README, sem script.

## Pronto quando

- [x] `docker compose up` sobe o app e o worker numa máquina sem Python instalado, a partir do repositório e de um `.env` (RNF07). O app responde em `http://localhost:8501` e o worker consome um job da fila (passo manual descrito na Verificação; nesta máquina, em contêiner, sem o `.venv` do host).
- [x] ChromaDB, SQLite e a camada bruta ficam em volume e sobrevivem a `docker compose down` seguido de `up` (passo manual: o inventário e o projeto criados antes continuam lá).
- [x] O `.env` não entra na imagem; as chaves chegam só em tempo de execução (RNF05). Conferido no CI: a imagem é construída com um `.env` falso plantado no contexto, e nem o arquivo nem o valor aparecem na imagem nem no `docker image inspect`.
- [x] App e worker usam a mesma imagem, construída com `uv sync --locked` e Python 3.13 (RNF08). O teste de ambiente roda dentro da imagem e passa.
- [x] O `.env.example`, sem valores, lista as variáveis que a composição lê, conferido por teste contra a lista `CHAVES`; o README explica como subir com o Compose.
- [x] O CI continua verde e passa a construir a imagem e validar o `compose.yaml`.

## Plano

Serve o RNF07 (sobe com um comando), o RNF08 (mesmo lock e Python 3.13) e o RNF05 (segredo só em tempo de execução), no CBB Suporte. Não toca nenhuma métrica da avaliação, mas é a forma como o orientador e a banca reproduzem o artefato, o que sustenta o argumento de reprodutibilidade do Cap. 4. Não muda código do núcleo, porta, adaptador, tabela nem contrato do import-linter.

### O que já existe e é reaproveitado

- `carregar_configuracao` já dá precedência às variáveis do processo sobre o `.env` (lista `CHAVES`). No contêiner não há `.env`: o Compose passa as variáveis com `env_file`, e o `dotenv_values` de um arquivo ausente devolve vazio.
- O worker já marca como erro, ao subir, o job que ficou em execução (`recuperar_interrompidos`). Um `docker compose down` no meio de uma ingestão não deixa job preso.
- O Chroma é aberto com `embedding_function=None` (aprendizados de 2026-10-18), então a imagem não baixa modelo ONNX.
- O `ColetorGit` chama o binário `git`: a imagem precisa dele.

### Arquivos novos

| Arquivo | Conteúdo |
| --- | --- |
| `Dockerfile` | Base `python:3.13-slim-bookworm`, com `git` e `ca-certificates` do apt. O `uv` vem copiado da imagem `ghcr.io/astral-sh/uv` na versão fixada (0.13.1, a mesma do desenvolvimento). Duas etapas de `uv sync --locked --no-dev`: primeiro só as dependências, a partir de `pyproject.toml` e `uv.lock` (camada em cache), depois o projeto. `UV_COMPILE_BYTECODE=1`, `UV_LINK_MODE=copy`, `PATH` com o `.venv`. Usuário sem privilégio (`rag`), dono de `/dados`, para o volume nascer com o dono certo. `RAG_DIR_DADOS=/dados`. Sem `CMD` de serviço: cada serviço do Compose diz o seu. |
| `.dockerignore` | `.env`, `.env.*` (menos o `.env.example`), `dados/`, `.venv/`, `.git/`, caches, `.claude/` e `docs/`. O contexto de build fica pequeno e sem segredo. |
| `compose.yaml` | Dois serviços com a mesma imagem (`build: .`, `image: rag-fabrica`): `app` (`streamlit run src/rag_fabrica/app/main.py --server.address=0.0.0.0 --server.headless=true`, porta `127.0.0.1:8501:8501`, `STREAMLIT_SERVER_FILE_WATCHER_TYPE=none`, healthcheck em `/_stcore/health`) e `worker` (`rag-worker executar`). Os dois com `env_file: .env`, `environment: RAG_DIR_DADOS=/dados` (sobrepõe o `dados` relativo do `.env` do desenvolvimento), `restart: unless-stopped` e o volume nomeado `dados` em `/dados`, que guarda `bruto/`, `chroma/` e `catalogo.db`. |
| `tests/test_entrega.py` | Sem rede e sem Docker: o `.env.example` tem exatamente as chaves de `CHAVES` e nenhum valor além do `RAG_DIR_DADOS` padrão; o `.dockerignore` exclui `.env` e `dados/`. |

### Arquivos alterados

- `.env.example`: revisar os comentários para o uso com o Compose (o `RAG_DIR_DADOS` é sobreposto no contêiner).
- `README.md`: seção "Como rodar com Docker Compose" (copiar o `.env.example`, `docker compose up --build`, abrir `localhost:8501`, `docker compose run --rm worker rag-worker ingerir <owner/repo>`, onde ficam os dados, como copiar um `dados/` local para o volume e como apagar com `down -v`). Tirar o aviso de que o código não começou e o de que o Compose chega com a SPEC-009.
- `AGENTS.md`: comandos do Compose na seção Comandos.
- `.github/workflows/ci.yml`: job novo `imagem`, que planta um `.env` com valor sentinela, constrói a imagem, confere que nem `/app/.env` nem o sentinela estão na imagem (`docker run ... ls` e `docker image inspect`/`docker history` com `grep`), roda `pytest tests/test_ambiente.py` dentro dela e valida o `compose.yaml` com `docker compose config --quiet`.
- `docs/arquitetura/visao-geral.md`: a seção Contêineres ganha o volume e a imagem única.

### Decisões dentro do ADR-0012

- **Volume nomeado, não bind mount de `./dados`.** O SQLite em WAL precisa de lock e memória compartilhada entre os dois contêineres; num bind mount sobre `/mnt/c` (WSL) ou com UID diferente do host isso falha ou dá erro de permissão. Um volume só, porque o `catalogo.db` é um arquivo dentro de `dados/` e mudar o caminho mexeria na composição sem ganho. O ADR fala em volumes para os três; os três ficam no mesmo volume.
- **Uma imagem para app e worker.** Garante o mesmo lock e o mesmo Python por construção (RNF08), e a CLI de avaliação da SPEC-010 reaproveita a mesma imagem.
- **Sem dependência Python nova.** O `uv` e o `git` entram só na imagem.

### Como cada critério será verificado

| Critério | Verificação |
| --- | --- |
| Sobe com um comando | Nesta máquina: `docker compose up --build -d`, `curl localhost:8501/_stcore/health`, pedir o inventário no app e ver o worker consumir o job no `docker compose logs worker`. |
| Volume sobrevive | `docker compose down` e `up -d`; o inventário e um projeto criado antes continuam no app. |
| `.env` fora da imagem | Job `imagem` do CI, com o sentinela; repetido localmente. |
| Mesmo lock e Python 3.13 | `uv sync --locked` no Dockerfile (falha se o lock estiver desatualizado) e `test_ambiente.py` dentro da imagem, no CI. |
| `.env.example` e README | `tests/test_entrega.py` e leitura do README. |
| CI verde | Os dois jobs do CI no PR. |

### Riscos

- **Cota da Gemini API no passo manual:** a ingestão real pode parar na cota diária (SPEC-005). O passo manual usa o inventário, que só chama o GitHub, e só tenta uma ingestão pequena se houver cota.
- **SQLite entre contêineres:** WAL em volume nomeado funciona no mesmo host (mesmo kernel). No Docker Desktop do Windows ou Mac o volume fica na VM, o que também funciona; bind mount em `/mnt/c` não. O README avisa.
- **Parada no meio do job:** o `docker compose down` manda SIGTERM, e o worker termina sem concluir o job. O `recuperar_interrompidos` o marca como erro na subida seguinte, e o admin repete pela tela. Tratar o SIGTERM com parada limpa fica como sugestão.
- **Tamanho da imagem:** ChromaDB, Streamlit e pandas passam de 1 GB. Aceitável para entrega local.
- **Podman:** esta máquina tem Docker e Podman; a verificação usa o Docker. O `compose.yaml` não usa nada específico do Docker, mas o Podman não é verificado.

## Tarefas

1. [x] Teste de entrega (`tests/test_entrega.py`): `.env.example` contra `CHAVES` e `.dockerignore` sem `.env` nem `dados/`; ajuste do `.env.example`.
2. [x] `Dockerfile` e `.dockerignore`: imagem única com `git`, `uv` fixado, `uv sync --locked --no-dev`, usuário sem privilégio e `/dados`.
3. [x] `compose.yaml`: serviços `app` e `worker`, `env_file`, `RAG_DIR_DADOS=/dados`, volume `dados`, porta em `127.0.0.1`, healthcheck do app.
4. [x] CI: job `imagem` com o `.env` sentinela, `test_ambiente.py` dentro da imagem e `docker compose config`.
5. [x] Documentação: README (como subir, dados, migração de `dados/`), `AGENTS.md` (comandos) e `visao-geral.md` (contêineres).
6. [x] Pasta `docker/` com o `Dockerfile`, o `Dockerfile.dockerignore` e o `compose.yaml`, a pedido do humano; caminhos do CI, do teste e da documentação ajustados.
7. [x] `PYTHONUNBUFFERED=1` na imagem, para a saída do worker chegar ao `docker compose logs` (defeito da verificação de 2026-10-20), com teste em `tests/test_entrega.py`.
8. [x] Imagem base fixada por digest (`python:3.13-slim-bookworm@sha256:...`), para o ambiente do sistema operacional ser reproduzível (revisão acadêmica, ponto 6a); teste em `tests/test_entrega.py`.
9. [x] Chaves fora das variáveis do contêiner: trocar o `env_file` pelo `.env` montado só para leitura em `/app/.env`, que a composição já lê, para que o `docker inspect` do contêiner não mostre segredo (revisão acadêmica, ponto 6b). Teste do `compose.yaml` sem `env_file` e, na verificação, `docker inspect` sem as chaves.

## Verificação

2026-10-20, commit `64af8f5` (segunda rodada, depois da tarefa 7), nesta máquina (Fedora, Docker 29.5.3, Compose v5.1.4), com `COMPOSE_FILE=docker/compose.yaml` e `RAG_PORTA=8502` (a 8501 estava com o `streamlit run` do desenvolvimento). A primeira rodada, em `43e5d10`, passou nos critérios, mas achou o `docker compose logs worker` vazio; a tarefa 7 corrigiu.

| Critério | Como | Resultado |
| --- | --- | --- |
| Sobe com um comando | `docker compose up -d --build`; `curl localhost:8502/_stcore/health`; inventário enfileirado pelo `solicitar_inventario` dentro do contêiner do app | Passou: health `ok`; o worker consumiu o job, e o log mostra `job 3 (inventario) concluido`. Tudo em contêiner, sem o `.venv` do host |
| Volume sobrevive | Projeto `verificacao-009b` criado; `down` e `up -d` | Passou: os dois projetos de teste, os 46 repositórios e os 3 jobs continuam |
| `.env` fora da imagem | Job `imagem` do CI, com `.env` sentinela | Passou (1m15s, run 39518014255) |
| Mesmo lock e Python 3.13 | Job `imagem`: `uv sync --locked --no-dev --check` e `test_ambiente.py` na imagem | Passou |
| `.env.example` e README | `tests/test_entrega.py`; leitura do README | Passou |
| CI verde | `gh pr checks 22` | Passou: `testes` (41s) e `imagem` (1m15s) |

```text
514 passed, 1 deselected, 3 warnings in 16.61s
Contracts: 6 kept, 0 broken.
worker-1  | job 3 (inventario) concluido: ...
imagem  pass  1m15s
testes  pass  41s
```

## Revisão acadêmica

2026-10-20, primeira rodada no commit `9c90b9d` e segunda no `b6f48da`, depois das tarefas 8 e 9. A segunda rodada foi feita sem um novo `/verificar` completo, por decisão do humano. A verificação registrada abaixo é a do `64af8f5`; no `b6f48da`, rodaram a suíte (516 testes, 6 contratos), o CI (`testes` e `imagem` verdes), o health do app e o `docker inspect` sem chaves.

- **CBBs e objetivo:** CBB Suporte, com RNF07, RNF08 e RNF05. Avança o objetivo 3 na etapa de projeto da DSR e prepara a demonstração (etapa 4): o orientador e a banca sobem o artefato com um comando. Não toca o núcleo, o `responder`, a taxonomia nem a avaliação; os itens 2 a 5, 7 e 10 passaram sem ressalva. Fecha o Núcleo no prazo (2026-10-25).

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| 6a. Imagem base e `git` do apt sem versão fixa; o lock e o `uv` estão fixados | Ajustar nesta entrega: fixar a imagem base por digest | Tarefa 8 |
| 6b. As chaves aparecem no `docker inspect` do contêiner em execução, porque o `env_file` as transforma em variáveis | Ajustar nesta entrega: montar o `.env` só para leitura em vez do `env_file` | Tarefa 9 |
| 1/8. "Máquina sem Python" verificada em contêiner nesta máquina, não numa máquina limpa (por exemplo, Windows com Docker Desktop) | Aceito: a verificação em contêiner, sem o `.venv` do host, basta | Aceito; delimitação no texto |
| Segunda rodada: 6a e 6b | Resolvidos: `FROM` fixado por digest; o `docker inspect` não mostra chave. O `uv` vem pela tag `0.13.1`, que fixa a versão | Aceito |
| 11. A skill falava em vários volumes e em OIDC no `.env` | Manutenção da skill feita na revisão | `.claude/skills/tcc-rag-fabrica/references/arquitetura.md`, seção 9 |

### Para o texto

- **Cap. 4 (artefato):** a entrega por Docker Compose, com uma imagem para app e worker, construída com `uv sync --locked` sobre Python 3.13 (RNF07, RNF08), e o volume nomeado que guarda as três camadas de dados. O motivo do volume nomeado: o SQLite em WAL com dois processos precisa de lock compartilhado.
- **Cap. 4 (segredos, RNF05):** o `.env` fica fora da imagem, conferido no CI com um valor sentinela, e chega ao contêiner só em tempo de execução, como arquivo só de leitura, sem virar variável de ambiente; o `docker inspect` não mostra chave. A imagem base fica fixada por digest.
- **Delimitação:** a reprodução foi verificada em Linux com Docker 29; outros sistemas não foram testados.
- **Pergunta da banca que abre:** "o artefato roda fora da máquina do autor?". Resposta: `docker compose -f docker/compose.yaml up`, com a imagem de lock e base fixos.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- **2026-10-20, tarefa 1:** o teste do `.dockerignore` foi para o commit da tarefa 2, junto com o arquivo, para cada commit ficar verde.
- **2026-10-20, tarefa 3:** dois acréscimos ao plano. O `compose.yaml` tem `name: rag-fabrica`, para o volume não levar o nome da pasta do clone (`tcc_dados`). A porta do host aceita `RAG_PORTA` (padrão 8501), porque nesta máquina a 8501 estava ocupada pelo `streamlit run` do desenvolvimento. A `RAG_PORTA` é do Compose, não da composição, e por isso não entra em `CHAVES` nem no `.env.example`; o README a explica.
- **2026-10-20, tarefa 4:** o `test_ambiente.py` roda na imagem sem o caso `importlinter` (`--deselect`), porque o import-linter é dependência de desenvolvimento e a imagem é `--no-dev`. Os outros sete casos passam, e o job também roda `uv sync --locked --no-dev --check`, que falha se o ambiente da imagem divergir do lock. O sentinela vai num `.env` plantado pelo CI; localmente, para não tocar no `.env` real, foi plantado num `.env.ci-sentinela` (coberto por `.env.*`), com zero ocorrências no `docker export`, no `inspect` e no `history`.
- **2026-10-20, tarefa 6 (pedido do humano):** os arquivos do Docker foram para `docker/`. O contexto do build continua na raiz, porque a imagem precisa de `src/`, `pyproject.toml` e `uv.lock`. O `.dockerignore` virou `docker/Dockerfile.dockerignore`, que o BuildKit lê por estar ao lado do Dockerfile. Os comandos passam a usar `-f docker/compose.yaml`, ou `COMPOSE_FILE=docker/compose.yaml`. O `.env` continua na raiz, onde o desenvolvimento o lê, e o `compose.yaml` aponta para `../.env`.
- **2026-10-20, tarefa 7:** a verificação achou o `docker compose logs worker` vazio com o job concluído: o stdout do Python fica em buffer fora de um terminal. Com `PYTHONUNBUFFERED=1`, um segundo inventário apareceu no log (`job 2 (inventario) concluido`).
- **2026-10-20, tarefas 8 e 9 (revisão acadêmica):** a imagem base ficou fixada por digest, e o `env_file` foi trocado pelo `.env` montado só para leitura em `/app/.env`. O `docker inspect` dos dois contêineres passou a listar só `RAG_DIR_DADOS`, `PATH`, `PYTHONUNBUFFERED`, as variáveis do `uv` e as da imagem base (`GPG_KEY` é a chave pública de assinatura do Python). O `.env` precisa existir antes do `up`. Na sintaxe curta, o Docker criaria uma pasta `.env` no lugar do arquivo; com `create_host_path: false`, o `up` falha com `bind source path does not exist`, conferido com o `.env` fora do lugar.
- **2026-10-20, encerramento:** as tarefas 8 e 9 mudaram o `Dockerfile`, o `compose.yaml`, o teste e a documentação depois do commit verificado (`64af8f5`). O humano decidiu encerrar sem um novo `/verificar` completo. No `b6f48da` rodaram a suíte, o CI, o health do app e o `docker inspect`; não rodaram o job consumido pelo worker nem o `down`/`up` com os dados preservados.
- **Sugestão:** tratar o SIGTERM no worker com parada limpa entre jobs (hoje o `recuperar_interrompidos` cobre a parada no meio de um job).
