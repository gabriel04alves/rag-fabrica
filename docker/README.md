# docker/

Imagem e Compose do app e do worker. Este arquivo é só o mapa da pasta. A operação completa (backup, restauração, travas, primeira ingestão) está em [`operacao-servidor.md`](../docs/processo/operacao-servidor.md), e os números de capacidade em [`capacidade.md`](../docs/arquitetura/capacidade.md).

## Arquivos

| Arquivo | O que é |
| --- | --- |
| `Dockerfile` | Imagem única do app e do worker: Python 3.13 fixado por digest, `git`, `uv` e as dependências do `uv.lock`, sem as de desenvolvimento. Roda como o usuário `rag`. |
| `Dockerfile.dockerignore` | O que fica fora do contexto de build. |
| `compose.yaml` | Serviços `app` e `worker`, volumes `dados` e `modelos` e os limites de CPU e memória. |

O contexto de build é a raiz do repositório; os caminhos do `compose.yaml` são relativos a esta pasta.

## Serviços

Os dois usam a mesma imagem, os mesmos volumes e `restart: unless-stopped`.

| Serviço | Roda | Porta | Volumes |
| --- | --- | --- | --- |
| `app` | `streamlit run src/rag_fabrica/app/servidor.py`, com healthcheck em `/_stcore/health` | `127.0.0.1:${RAG_PORTA:-8501}` → 8501, só na máquina local | `dados:/dados`, `modelos:/modelos`, `../.env` em `/app/.env` só leitura |
| `worker` | `rag-worker executar` | nenhuma | os mesmos do `app` |

- `dados`: camada bruta, Chroma e `catalogo.db`.
- `modelos`: pesos do Hugging Face (`HF_HOME`), divididos entre os dois serviços.
- O `.env` não entra na imagem e precisa existir antes do `up` (RNF05). O Compose só cita nomes de variáveis; as chaves ficam no `.env`.

## Variáveis de limite

Vêm do shell que roda o `docker compose`, não do `.env`. Os padrões são provisórios, para uma máquina de 8 GB.

| Variável | Padrão | Efeito |
| --- | --- | --- |
| `RAG_APP_CPUS` | `2` | `cpus` do app e `RAG_EMBEDDER_THREADS` dele |
| `RAG_APP_MEMORIA` | `2500m` | `mem_limit` e `memswap_limit` do app |
| `RAG_WORKER_CPUS` | `4` | `cpus` do worker e `RAG_EMBEDDER_THREADS` dele |
| `RAG_WORKER_MEMORIA` | `3500m` | `mem_limit` e `memswap_limit` do worker |
| `RAG_WORKER_MEMORIA_MAX_MB` | `3000` | Teto suave do worker, abaixo do `mem_limit`; suba junto com `RAG_WORKER_MEMORIA` |
| `RAG_PORTA` | `8501` | Porta do app no host |

O Compose também fixa `RAG_DIR_DADOS=/dados` e `HF_HOME=/modelos`, e roda os logs com rotação (`10m`, 3 arquivos).

## Comandos

Da raiz do repositório:

```sh
docker compose -f docker/compose.yaml up --build -d  # app (localhost:8501) e worker em contêiner, com o volume dados
docker compose -f docker/compose.yaml run --rm worker rag-worker ingerir <owner/repo>  # CLI do worker no contêiner
docker compose -f docker/compose.yaml logs -f worker  # acompanha o worker
docker compose -f docker/compose.yaml down       # para; os dados ficam no volume (down -v apaga)
```

Atenção: `down -v` apaga os volumes `dados` e `modelos`, isto é, o índice, o catálogo e os pesos baixados.

## Onde ler mais

- [`../docs/processo/operacao-servidor.md`](../docs/processo/operacao-servidor.md): configuração, primeira ingestão, travas, monitoramento, backup e restauração.
- [`../docs/arquitetura/capacidade.md`](../docs/arquitetura/capacidade.md): de onde vêm os limites e como ajustá-los.
