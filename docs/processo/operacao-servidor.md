# Operação no servidor

Guia para subir, vigiar e manter o RAG da Fábrica no Docker (SPEC-049, RNF07). A análise de capacidade e os números estão em [`capacidade.md`](../arquitetura/capacidade.md). Aqui ficam os comandos e as decisões de operação.

Os comandos supõem `export COMPOSE_FILE=docker/compose.yaml`, rodado na raiz do repositório.

**Status:** conferido contra as medidas da SPEC-049 (2026-10-31, [`capacidade.md`](../arquitetura/capacidade.md)): os padrões dos limites do Compose se confirmaram. O que ainda vem de estimativa está marcado.

## O que roda

| Peça | O que é | Observação |
| --- | --- | --- |
| `app` | Streamlit, na porta 8501 (só em `127.0.0.1`) | Lê o índice e enfileira o trabalho longo. Tem healthcheck. |
| `worker` | `rag-worker executar` | O único que escreve no Chroma. Consome a fila `jobs` e enfileira a sincronização quando a agenda vence. Não tem healthcheck: o sinal de vida é o painel de ingestão e o `logs -f worker`. |
| Imagem `rag-fabrica` | Python 3.13, PyTorch para CPU, uma só para os dois serviços | 3,96 GB. Fixada por digest no `Dockerfile`. |
| Volume `dados` | `/dados`: camada bruta, Chroma e `catalogo.db` | O que não se perde. |
| Volume `modelos` | `/modelos`: pesos do Hugging Face | Baixam uma vez (cerca de 1,5 GB). Podem ser baixados de novo. |

## Recursos do servidor

| | Mínimo | Recomendado |
| --- | --- | --- |
| CPU | 4 vCPU | 8 vCPU |
| RAM | 8 GB | 16 GB |
| Disco livre | 15 GB | 30 GB |
| Rede | Saída para GitHub, Hugging Face e as APIs de LLM | Idem, mais um proxy com HTTPS na frente do app |

O piso de RAM vem de o app e o worker carregarem o embedder cada um, com cerca de 2,1 GB (EmbeddingGemma 2). Picos medidos: 2,86 GB no worker (o repositório com mais textos, 1.612) e 2,17 GB no app depois de 5 perguntas, 5,1 GB juntos. Com o Harrier, some de 0,8 a 0,9 GB por processo (**estimativa**). Com 4 GB não cabe. Veja os perfis em [`capacidade.md`](../arquitetura/capacidade.md).

## Variáveis

As chaves ficam no `.env` da raiz, que o Compose monta só para leitura em `/app/.env` (RNF05). Os limites do Compose se mudam por variável do **shell** que roda o `docker compose`, não pelo `.env`, porque o Compose interpola o arquivo da pasta `docker/`.

| Variável | Onde | Padrão | Para quê |
| --- | --- | --- | --- |
| `RAG_APP_CPUS`, `RAG_APP_MEMORIA` | shell do Compose | 2 e 2500m | CPU e memória do `app`. `RAG_EMBEDDER_THREADS` do app acompanha as CPUs. |
| `RAG_WORKER_CPUS`, `RAG_WORKER_MEMORIA` | shell do Compose | 4 e 3500m | CPU e memória do `worker`. `RAG_EMBEDDER_THREADS` do worker acompanha as CPUs. |
| `RAG_WORKER_MEMORIA_MAX_MB` | shell do Compose | 3000 | Teto suave: o job para com erro legível. Deixe uns 15% abaixo da memória do worker. |
| `RAG_INGESTOES_SIMULTANEAS` | `.env` | 1 | Jobs executando ao mesmo tempo. Com 1, uma ingestão por vez. |
| `RAG_FILA_MAXIMA` | `.env` | 60 | Jobs pendentes ou em execução; acima disso o pedido é recusado e pulado. |
| `RAG_EMBEDDER` | `.env` | `embeddinggemma` | Trocar exige `rag-worker reindexar`. |
| `RAG_PORTA` | shell do Compose | 8501 | Porta do app no host. |

Exemplo, para um servidor de 16 GB, com o worker em 6 GB:

```sh
RAG_WORKER_CPUS=6 RAG_WORKER_MEMORIA=6g RAG_WORKER_MEMORIA_MAX_MB=5100 docker compose up -d
```

Os três valores sobem juntos: o limite do contêiner (`MEMORIA`), o teto suave (`MEMORIA_MAX_MB`) e as threads (`CPUS`). Depois de subir, `docker compose config` mostra o que valeu.

### As travas, em camadas

1. **Teto suave** (`RAG_WORKER_MEMORIA_MAX_MB`): o worker confere a própria memória a cada etapa e a cada lote embeddado. Acima do teto, o job termina em erro, com a variável, o valor e a etapa, e o worker segue vivo.
2. **Trava dura** (`mem_limit` do contêiner): se o processo passa dela de uma vez, o kernel mata só aquele contêiner. O app e o host seguem de pé. O `restart: unless-stopped` traz o worker de volta, e o job que estava rodando vira erro "interrompido".
3. **Threads e CPUs**: o PyTorch usa as threads de `RAG_EMBEDDER_THREADS`, e o Docker limita o tempo de CPU em `cpus`. Os dois valores iguais evitam threads brigando por menos CPU.

Limites que a trava não cobre (declarados na spec):

- O teto suave mede a memória residente do processo, que no Python quase não cai depois de um pico, e o modelo continua carregado entre jobs. Depois de um job grande, o seguinte pode parar por "memória" sem precisar dela. Se acontecer, `docker compose restart worker` devolve a memória.
- `rag-worker ingerir`, pela CLI, não passa pela fila. Não conta no limite de simultâneas nem tem o teto suave. No servidor, ingira pela página.
- Use **um** worker. O início do worker marca como erro todo job em execução, o que mataria o job de um segundo worker.

## Subir, atualizar e parar

```sh
docker compose up --build -d          # primeira vez e depois de um git pull
docker compose ps                     # estado e saúde
docker compose logs -f worker         # a fila, em tempo real
docker compose logs --tail 200 app
docker compose restart worker         # libera a memória que o Python não devolve
docker compose down                   # para; os volumes ficam
docker compose down -v                # APAGA os volumes: dados e pesos
```

Os logs giram sozinhos: 10 MB por arquivo e 3 arquivos por serviço.

O `.env` precisa existir antes do `up`. O primeiro `up` com o EmbeddingGemma baixa cerca de 1,5 GB de pesos para o volume `modelos`; a primeira pergunta ou ingestão paga a carga do modelo.

## Primeira ingestão

1. Suba a pilha e entre como admin em Admin › Repositórios.
2. Clique em "Atualizar inventário". Ele clona os 46 repositórios e conta os ramos.
3. Ingira **um repositório pequeno** primeiro e confira o painel de ingestão: etapa, textos, RAM contra o teto e tempo.
4. Ingira os demais pelo cartão, um por vez, começando pelos que o projeto usa. Com `RAG_INGESTOES_SIMULTANEAS=1`, os pedidos esperam na fila e o painel mostra quantos restam.
5. Os repositórios de datasets e binários (o `fabricaWeather` tem três CSV de 60 MB) não pesam mais: o coletor não lê os blobs acima de 200 KB e o clone vem sem cópia de trabalho. O `fabricaWeather` levou 71 s e ocupou 17,9 MB na camada bruta, com pico de 2,4 GB de RAM; o clone ainda baixa o histórico.
6. Só depois ligue a sincronização agendada.

O tempo da ingestão depende da CPU. Medido com 4 threads, no padrão do Compose: 1,0 texto por segundo, ou 27 min para os 1.612 textos do `fabriCatraca_backEnd`. Em 8 núcleos, 348 textos levaram 3 min 12 s e 1.365 textos levaram 18 min 40 s (SPEC-032 e job 13). Os 43 repositórios com conteúdo somam 22.256 textos: cerca de 6 h 13 min com 4 threads. Programe a ingestão inicial para uma noite ou um fim de semana; a projeção está em [`capacidade.md`](../arquitetura/capacidade.md).

## Sincronização agendada

Admin › Sincronização liga a agenda e escolhe o intervalo: 1, 6, 12, 24 ou 168 horas. O intervalo conta da última execução, e a agenda é uma só para todos os repositórios indexados e não pausados.

- A agenda enfileira um job por repositório. Cada um embedda só o que mudou. Sem mudanças, o job não carrega o modelo, mas refaz a leitura do clone e chama o GitHub: medido, 4,8 a 6,9 s e 147 a 215 MB por repositório, cerca de 4 a 5 minutos para os 43.
- Escolha uma janela em que ninguém faz perguntas, para a ingestão não disputar a CPU com o chat. O intervalo de 24 horas, disparado à noite, é o ponto de partida.
- Mantenha `RAG_FILA_MAXIMA` maior ou igual ao número de indexados mais 10. Sem isso, os últimos da lista ficam sempre de fora da agenda (pedido recusado e pulado).
- **Não ligue a agenda durante uma rodada de avaliação:** a sincronização muda o índice congelado (SPEC-010).

## Vigiar

A página Admin › Repositórios atualiza a cada 5 s e mostra:

| O que | Como ler |
| --- | --- |
| Fila | Pendentes e em execução contra o limite. Perto do limite, o pedido seguinte é pulado. |
| RAM do worker contra o teto | Perto do teto, o job vai parar. Suba o teto e a memória juntos, ou ingira o repositório sozinho. |
| Job em execução | Etapa, textos embeddados, tempo e RAM. |
| "Sem sinal" | Mais de 5 min sem progresso. É suspeita, não falha: um clone grande, um lote de textos longos ou a gravação no Chroma podem passar disso. Confira `docker compose logs worker` e `docker stats`. |
| Falhas recentes | A mensagem inteira, inclusive memória e "interrompido". |

No host, `docker stats` mostra CPU e memória de cada contêiner contra o limite.

## Quando o worker morre

Um job que termina em "interrompido: o worker parou durante a execução" foi morto de fora. A causa mais comum é a memória:

```sh
docker inspect -f '{{.State.OOMKilled}} {{.RestartCount}}' rag-fabrica-worker-1
docker compose logs --tail 100 worker
```

- `OOMKilled` verdadeiro: o `mem_limit` matou o contêiner. Suba `RAG_WORKER_MEMORIA` (e o teto suave junto), baixe `RAG_EMBEDDER_THREADS`, ou ingira esse repositório sozinho.
- Reinícios em laço: o job que mata o worker não volta sozinho, porque o início do worker o marca como erro. Se o mesmo repositório voltar pela agenda e matar de novo, pause-o em Admin › Repositórios até ajustar os limites.
- O app continua respondendo em qualquer desses casos: ele é outro contêiner, com limite próprio.

## Backup e restauração

O volume `dados` é o que importa: o `catalogo.db` (usuários, consultas, perfis, conversas) não se refaz de lugar nenhum. O Chroma e a camada bruta se refazem com horas de ingestão, exceto o original dos documentos enviados, que só existe em `bruto/documentos/`. Os pesos do volume `modelos` baixam de novo. O que cada arquivo do volume guarda e se pode ser refeito está em [`dados.md`](../arquitetura/dados.md).

Copie com o **worker parado**, porque o SQLite está em WAL e o Chroma pode estar no meio de uma escrita:

```sh
docker compose stop worker
docker run --rm -v rag-fabrica_dados:/dados:ro -v "$PWD":/backup alpine \
  tar czf /backup/dados-$(date +%F).tar.gz -C /dados .
docker compose start worker
```

Para restaurar, com a pilha parada e o volume vazio (ou apagado com `down -v`):

```sh
docker compose down
docker run --rm -v rag-fabrica_dados:/dados -v "$PWD":/backup alpine \
  tar xzf /backup/dados-AAAA-MM-DD.tar.gz -C /dados
docker compose up -d
```

Confira o dono dos arquivos depois de restaurar: o app e o worker rodam como o usuário `rag` (uid 1000). Se o volume ficou com outro dono, `docker run --rm -v rag-fabrica_dados:/dados alpine chown -R 1000:1000 /dados`.

## Liberar disco

Os clones criados antes da SPEC-049 têm a cópia de trabalho, que nada lê (cerca de 54% da camada bruta nos 46 clones). Os clones novos já nascem sem ela. Para apagar a dos antigos, mantendo o `.git` e os JSON que ficam ao lado de cada clone:

```sh
docker compose stop worker
docker compose run --rm worker sh -c \
  'for d in /dados/bruto/*/*/; do find "$d" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +; done'
docker compose start worker
```

O barra final em `*/*/` casa só as pastas (os clones) e deixa de fora os arquivos `<repo>.discussoes.json` e `<repo>.autores.json`. Nada na ingestão nem no inventário lê a cópia de trabalho, e o resultado é o mesmo (teste do coletor com repositório git de verdade).

Outras fontes de disco:

- `docker image prune` apaga as imagens antigas depois de um `up --build`.
- `docker builder prune` apaga o cache de build.
- As collections de um embedder que você não usa mais ficam no Chroma. `rag-worker reindexar` não as apaga.

## HTTPS e endereço público

O app só escuta em `127.0.0.1`. Para o endereço público, ponha na frente o proxy com HTTPS que a Fábrica já tiver. O login com Google exige HTTPS (RNF10). A escolha do proxy é uma pendência aberta ("HTTPS no endereço público"), e o passo manual está em [`014-acesso-bolsistas.md`](../testes-manuais/014-acesso-bolsistas.md).

## Cota das APIs de LLM

A resposta faz de 1 a 9 chamadas ao LLM, e a ingestão local não usa nenhuma. A cota diária dos provedores limita quantos usuários o sistema atende, antes de qualquer recurso do servidor. Um dos modelos tem cerca de 20 chamadas por dia ([`analise-modelos.md`](../arquitetura/analise-modelos.md)). A cadeia de modelos com fallback (ADR-0018 e ADR-0028) mitiga, e a chave da Groq vai no `.env`.
