# Capacidade, armazenamento e requisitos de infraestrutura

**Status:** análise exploratória (SPEC-049, `/implementar` de 2026-10-31). Os números vêm do código, dos dados que já estão em `dados/` e das medidas anteriores em [`aprendizados.md`](../memoria/aprendizados.md). Nenhuma ingestão nem teste de carga rodou para este documento. As medidas da tarefa 7 da SPEC-049 confirmam ou corrigem o que está marcado como **estimativa**.

Máquina de referência: notebook do humano, 8 núcleos e 7,5 GB de RAM (Fedora 42).

## Resumo

| Recurso | É gargalo? | Por quê |
| --- | --- | --- |
| RAM | **Sim** | O app e o worker carregam o embedder cada um, com cerca de 2,1 GB por processo (EmbeddingGemma 2). A máquina já caiu na SPEC-032. |
| CPU | Na ingestão | O embedding em CPU leva de 1,2 a 1,8 textos por segundo em 8 núcleos. Na resposta, quem domina o tempo é o LLM remoto, não a CPU. |
| Disco | Não | A imagem e os pesos ocupam cerca de 5,5 GB, e os dados ficam abaixo de 1 GB para os 46 repositórios. |
| Fila | Não, com os limites atuais | Um job por vez, teto de 60 ativos e reserva atômica no SQLite (tarefas 16 a 19). |
| Cota das APIs de LLM | Para usuários simultâneos | São até 9 chamadas por pergunta, e um dos modelos tem cerca de 20 chamadas por dia ([`analise-modelos.md`](analise-modelos.md)). |

## Como os dados ficam guardados

| Camada | Onde (Compose) | O que guarda | Tamanho hoje | Cresce com |
| --- | --- | --- | --- | --- |
| Bruta (ADR-0009) | volume `dados`, `/dados/bruto/<owner>/<repo>` | Clone completo (ADR-0011) e JSON de issues, PRs e identidades | 369 MB nos 46 clones: 174 MB de `.git` e cerca de 200 MB de cópia de trabalho que nada lê | O histórico do repositório. Os binários commitados também entram. |
| Índice | volume `dados`, `/dados/chroma` | Uma collection por repositório e configuração (ADR-0003): vetores, HNSW, texto do chunk e metadados | 27 MB para 1.761 chunks em 5 collections | Os chunks. São cerca de **15 KB por chunk** em disco, somando vetor, texto, metadados e o índice de texto do `chroma.sqlite3`. |
| Catálogo | volume `dados`, `/dados/catalogo.db` (SQLite WAL) | Repositórios, ramos, inventário, `jobs`, `consultas`, conversas, perfis e usuários | 552 KB | As consultas e os jobs. O `resultado` de cada job guarda o mapa de ramos. |
| Pesos | volume `modelos` (`HF_HOME`) | Pesos do Hugging Face, com a revisão fixada | 1,5 GB (EmbeddingGemma 2) | O número de embedders usados. O Harrier soma cerca de 1,2 GB (**estimativa**). |
| Imagem | camada do Docker | Python 3.13, PyTorch para CPU, ChromaDB e Streamlit | 3,96 GB, 765 MB deles do `torch` | As dependências. |

**É preciso clonar todos os repositórios?** Só os que entram no índice. O inventário (SPEC-002) também clona, porque conta as pontas dos ramos. O clone precisa do histórico completo, porque a autoria e os commits leem o `git log` (ADR-0011). Ele **não** precisa da cópia de trabalho: o coletor lê as árvores dos ramos sem checkout. Isso é a tarefa 1, que poupa cerca de 54% da camada bruta. Apagar o clone depois da ingestão ou cloná-lo parcial muda os ADR-0009 e 0011 e fica fora desta spec. Com a camada bruta abaixo de 400 MB, não há motivo de disco para isso.

## Como a memória do worker se forma

O consumo de cada etapa, lido de `aplicacao/ingerir.py` e `adaptadores/git.py`:

| Etapa (progresso) | O que fica na RAM | Escala com |
| --- | --- | --- |
| Discussões | JSON de issues e PRs | O número de discussões (pequeno) |
| Ramos | Saída inteira do `git cat-file --batch` com **todos** os blobs distintos de todas as pontas de ramo, mais uma cópia de cada blob no dicionário e o texto decodificado de cada um que for UTF-8 | A soma do tamanho dos blobs, binários incluídos. O filtro de 200 KB só age depois. |
| Histórico | `git log` de todos os ramos e um `rev-list` por ramo | Os commits vezes os ramos |
| Ativos | Ativos e chunks de todo o repositório | Os textos selecionados |
| Embedding | O modelo (cerca de 2,1 GB em fp32), carregado no primeiro lote e mantido até o processo terminar. Os vetores ficam como lista Python. | Os textos. Cada vetor de 768 floats em lista Python ocupa cerca de 25 KB (**estimativa**: 768 × 32 bytes). |
| Índice | Chunks e vetores convertidos pelo Chroma em lotes | Os chunks |

Medido nos clones, só o que o `_blobs` carrega hoje (blobs distintos das pontas de todos os ramos):

| Repositório | Ramos | Blobs | Total lido | Acima de 200 KB | O que são os grandes |
| --- | --- | --- | --- | --- | --- |
| `fabricaWeather` | 2 | 12 | 178,4 MB | 3 blobs, 178,4 MB | `dataset/ALL.txt`, `dataset/ALL.csv` e `app/ALL.csv`, com 60 MB cada, **em texto ASCII** |
| `fabricaHistologia_backend` | 14 | 297 | 27,0 MB | 7 blobs, 25,6 MB | JPEG de material didático |
| `fabricaPainel_frontEnd` | 69 | 924 | 18,5 MB | 19 blobs, 13,8 MB | (não conferido) |
| `FabricaPortal` | 23 | 370 | 16,4 MB | 20 blobs, 13,5 MB | (não conferido) |
| `fabricaHistologia_frontend` | 78 | 1.029 | 12,1 MB | 20 blobs, 9,1 MB | (não conferido) |
| `fabricaNUPE_backEnd` | 4 | 565 | 11,7 MB | 13 blobs, 7,8 MB | (não conferido) |

Leitura: nos repositórios típicos, os blobs somam menos de 30 MB e pesam pouco perto dos 2,1 GB do modelo. O caso grave é o `fabricaWeather`. Como os três arquivos são texto, passam no `decode` e viram `str`. O pico transitório na etapa Ramos fica entre **0,5 e 0,7 GB** (**estimativa**: saída do subprocesso, cópias no dicionário e texto decodificado). Cerca de 180 MB continuam presos na `Captura` durante o embedding. O `TAMANHO_MAXIMO` só os descarta na seleção, e a regex de segredos não chega a rodar sobre eles. A tarefa 2 (teto na leitura) corta esse pico. É barata e protege contra o próximo repositório com um dataset commitado.

Pico esperado do worker, por **estimativa**: cerca de 2,1 GB num repositório típico com o EmbeddingGemma 2, e de 2,6 a 2,8 GB no `fabricaWeather` sem a tarefa 2. Com o Harrier, some de 0,8 a 0,9 GB.

## Estimativa nos 46 repositórios (tarefa 6)

Medida em 2026-10-31, no commit `aa07dcb`, no notebook de referência (8 núcleos, 7,5 GB de RAM, com outros contêineres no ar). Para cada pasta de `dados/bruto/fabricadesoftware-ifc/`, `uv run rag-worker ingerir fabricadesoftware-ifc/<repo> --estimar`, que conta chunks e textos sem embedding e sem gravar no índice, mas atualiza a camada bruta (fetch e JSON de issues e PRs, pela rede). Junto, o `du -sk` do `.git` e da pasta inteira. Os 46 levaram 293 s no total, cerca de 6 s cada. Os dados completos estão em [`capacidade-estimativa-46.csv`](capacidade-estimativa-46.csv).

| Grandeza | Valor |
| --- | --- |
| Repositórios que estimaram | 43 de 46; 3 falharam com "repositório vazio, sem commits" (`fabricaEgressos_backend`, `fabricaEgressos_frontend`, `fabricaPCLudico`) |
| Textos a embeddar, com o limite de ramos (ADR-0027) | 22.256 |
| Textos a embeddar, sem o limite | 27.201 |
| Poupado pelo limite de ramos | 4.945 textos (18,2%) |
| Caracteres a embeddar | 23,7 milhões, em média 1.065 por texto |
| Textos por repositório | mediana 356, máximo 1.612 |
| Disco da camada bruta (clones) | 369 MB antes da estimativa; 171 MB de `.git` |

Validação: o `--estimar` deu 1.365 textos para o `fabricaPainel_frontEnd`, o mesmo número da ingestão real do job 13.

Maiores repositórios:

| Repositório | Ramos | Textos (com limite) | Textos (sem limite) | `.git` (MB) | Pasta (MB) |
| --- | --- | --- | --- | --- | --- |
| `fabriCatraca_backEnd` | 4 | 1.612 | 1.612 | 2 | 5 |
| `fabricaPatologia` | 1 | 1.585 | 1.585 | 4 | 12 |
| `fabricaPainel_frontEnd` | 75 | 1.365 | 2.792 | 12 | 17 |
| `fabricaNUPE_backEnd` | 4 | 1.330 | 1.330 | 45 | 56 |
| `Fabroku_BackEnd` | 4 | 1.207 | 1.207 | 2 | 4 |
| `fabriCatraca_frontEnd` | 8 | 1.191 | 1.233 | 1 | 3 |
| `fabricaHistologia_frontend` | 78 | 1.066 | 2.514 | 5 | 9 |
| `fabricaHackathon_frontEnd` | 7 | 1.005 | 1.005 | 2 | 2 |

Os maiores em disco são outros: `fabricaWeather` (140 MB, 56 textos), `fabricaHistologia_backend` (59 MB) e `fabricaNUPE_backEnd` (57 MB, dos quais 46 MB de `.git`).

**Escolha dos grandes para a tarefa 7**, além do `fabricaPainel_frontEnd` (já medido à mão):

- `fabricaWeather`: tem os três arquivos de 60 MB em texto (`ALL.csv` e `ALL.txt`) que o coletor carregava inteiros na RAM; serve para o antes e depois do teto de blob (tarefa 2). Poucos textos (56), então a ingestão é rápida.
- `fabriCatraca_backEnd`: o maior em textos (1.612), o pior caso de tempo e de RAM de embedding entre os 46, com 4 ramos e só 5 MB em disco, o que isola o custo do embedder do custo dos blobs.

**Medida do teto de blob (tarefa 2), 2026-10-31.** O pico de RAM de `rag-worker ingerir <repo> --estimar --reprocessar` (monta a `Captura` da camada bruta, sem carregar o embedder), com `/usr/bin/time -v`, no commit `0d9db63` (antes do teto) e no `bd2e358` (depois), com o mesmo clone e as mesmas contagens:

| Repositório | Pico antes | Pico depois | Contagens (blobs, chunks, textos) |
| --- | --- | --- | --- |
| `fabricaWeather` (três arquivos de 60 MB em texto) | 563 MB | 137 MB (−76%) | 8, 56, 56 nos dois |
| `fabriCatraca_backEnd` (controle, sem blob grande) | 153 MB | 152 MB | 462, 1.684, 1.612 nos dois |

Esta é a economia do preparo, sem o modelo. Na ingestão completa ela encolhe para 147 MB, porque o modelo domina o pico (veja a seção das medidas da tarefa 7); a economia grande que sobra é a do disco. O mesmo comando, `rag-worker ingerir ... --estimar --reprocessar` com o código antigo, foi rodado por `PYTHONPATH` apontando para uma worktree do commit anterior. Sobre o disco do `fabricaWeather`: a pasta tem 140 MB e o `.git` 18 MB, então cerca de 122 MB são a cópia de trabalho que o `--no-checkout` (tarefa 1) deixa de criar.

**Projeção do tempo da ingestão inicial** (**estimativa**): 22.256 textos a 1,2 a 1,8 por segundo, em 8 núcleos, dariam de 3 h 26 min a 5 h 9 min. A vazão medida na tarefa 7 com 4 threads, no padrão do Compose, é de 1,0 texto por segundo, o que dá cerca de **6 h 13 min** para os 43 repositórios com conteúdo, sem contar a espera dos limites da API do GitHub. O Chroma chega a cerca de 0,55 GB (23,6 KB por chunk).

## Medidas da ingestão e da resposta (tarefa 7)

Medidas em 2026-10-31, no notebook de referência (8 núcleos, 7,5 GB de RAM; o Airflow e o Postgres foram parados para liberar a RAM), no Compose, num projeto isolado (`-p rag-med`, volumes novos, pesos copiados do volume `modelos`) para não escrever no índice real. Limites do worker: 4 CPUs, 3.000 MiB de memória e de swap, `RAG_EMBEDDER_THREADS=4`. Cada ingestão é `rag-worker ingerir fabricadesoftware-ifc/<repo>` dentro do contêiner, com a hora em cada linha de progresso e o pico de RSS lido de `resource.getrusage(RUSAGE_SELF).ru_maxrss` ao final. O `memory.peak` do cgroup não serve: ele soma o cache de página (clone e pesos) e bateu no limite de 3.000 MiB sem que o processo usasse tudo isso.

### Tempo por etapa e pico de RAM

| Etapa | `fabricaWeather` antes | `fabricaWeather` depois | `fabriCatraca_backEnd` depois |
| --- | --- | --- | --- |
| Partida do contêiner e imports | 2,3 s | 2,3 s | 2,9 s |
| Issues e PRs | 1,0 s | 1,1 s | 1,5 s |
| Ramos (clone ou fetch e árvores) | 14,4 s | 15,2 s | 2,6 s |
| Commits e autores | 0,5 s | 0,6 s | 0,5 s |
| Ativos e chunks | 0,2 s | 0,02 s | 1,1 s |
| Embedding (inclui a carga do modelo) | 53,0 s | 49,5 s | 1.620 s (27 min) |
| Gravação no índice | 0,2 s | 0,15 s | 1,6 s |
| **Total** | **73,2 s** | **70,6 s** | **1.632 s (27 min 12 s)** |
| Textos embeddados | 56 | 56 | 1.612 (1.684 chunks) |
| Vazão do embedding | n/a (carga do modelo domina) | n/a | **1,0 texto por segundo** (4 threads) |
| **Pico de RSS do worker** | **2.522 MB** | **2.375 MB** | **2.857 MB (2.790 MiB)** |
| Camada bruta no volume | 139,8 MB | 17,9 MB | 19,8 MB |
| Chroma no volume | 1,5 MB | 1,5 MB | 39,8 MB (23,6 KB por chunk) |

"Antes" é o commit `0d9db63` (sem o teto de blob nem o `--no-checkout`), construído como imagem à parte com os mesmos limites; "depois" é o `bd2e358`. Leitura:

- O teto de blob e o `--no-checkout` mexem pouco no tempo (−2,6 s) e pouco no pico de RAM da ingestão completa (−147 MB, −6%): o modelo, com cerca de 2 GB, domina o pico, e os blobs grandes já foram descartados antes do embedding. A economia grande está no preparo (563 para 137 MB, medida acima) e no disco: a camada bruta do `fabricaWeather` caiu de 139,8 MB para 17,9 MB (−87%).
- O pico do `fabriCatraca_backEnd`, o repositório com mais textos entre os 46, foi de 2.790 MiB: fica 710 MiB (20%) abaixo do `mem_limit` de 3.500 MiB e 210 MiB abaixo do teto suave de 3.000 MB. Os padrões do Compose (worker 3.500 MiB, app 2.500 MiB) se confirmam; o teto suave tem pouca folga sobre o maior pico medido, o que é o risco R4.
- A vazão com 4 threads é de 1,0 texto por segundo, abaixo dos 1,2 a 1,8 medidos com 8 núcleos.

### Sincronização sem mudanças (custo diário, RF03)

`rag-worker ingerir` de novo sobre um repositório já indexado, sem commit novo: não carrega o modelo, não embedda nada e só relê a collection.

| Repositório | Tempo | Pico de RSS | Textos embeddados |
| --- | --- | --- | --- |
| `fabricaWeather` | 4,8 s | 147 MB | 0 |
| `fabriCatraca_backEnd` | 6,9 s | 215 MB | 0 |

Para os 43 repositórios com conteúdo, cerca de 6 s cada dão perto de 4 a 5 minutos por rodada diária. A medida com commit novo não foi feita: o token é somente leitura, e não havia como criar um commit para a medida.

### Latência e RAM do app

Cinco perguntas sobre o `fabriCatraca_backEnd`, no modo agêntico, feitas pelo mesmo `Perguntar` do chat (um script em Python dentro do contêiner `app`, com 2 CPUs e limite de 2.500 MiB), sobre o índice acima. Latências lidas de `consultas` e `consultas_etapas`:

| Pergunta | Latência | Fontes | Veredito |
| --- | --- | --- | --- |
| Para que serve o projeto e quais tecnologias usa? | 57,8 s | 6 | aprovada |
| Como instalo e rodo localmente? | 98,2 s | 1 | corrigida |
| Como é feita a integração com a catraca e onde está no código? | 86,3 s | 13 | aprovada |
| Por que a integração foi feita desse jeito? | 35,1 s | 15 | não verificada |
| Quem trabalhou mais neste repositório? | 11,4 s | 1 | aprovada |

Mediana de 57,8 s, máximo de 98,2 s. Média por papel, em todas as chamadas: compositor 48,9 s (5 chamadas, `gemini-3.6-flash`), verificador 3,4 s, código e documentação 2,0 s, orquestrador 0,7 s, reescrita 0,6 s. O tempo é do compositor, o LLM remoto de resposta final, e não do servidor. Na pergunta 4 o verificador devolveu um JSON com escape inválido (`Invalid \uXXXX escape`), a etapa ficou `invalida` e a resposta saiu como não verificada. Pico de RSS do app (embedder da pergunta, índice e o script): **2.170 MB**, com 2.500 MiB de limite. O primeiro pedido paga a carga do modelo no processo.

## Comportamento em diferentes infraestruturas

O app carrega o embedder para a consulta, e o worker carrega o seu para a ingestão. Os dois juntos são o piso de RAM (pendência "RAM do embedder local"; a SPEC-035 resolveria com um processo só).

| Perfil | Cabe? | Como o sistema se comporta |
| --- | --- | --- |
| 2 vCPU, 4 GB (VPS pequena) | **Não**, com embedder local | O app (2,1 GB) e o worker (2,1 GB) já passam de 4 GB. Só funciona com `RAG_EMBEDDER=gemini`, que troca de modelo e invalida a comparação da avaliação (exige reindexar). Não é recomendado. |
| 8 núcleos, 7,5 GB (notebook de referência) | No limite | Funciona com o EmbeddingGemma 2 e uma ingestão por vez, desde que o navegador e outros programas fiquem leves. Com o Harrier, ou com uma reindexação junto do app, a máquina já caiu (SPEC-032). Sem limite no Compose, o OOM do kernel pode escolher qualquer processo do host. |
| 4 vCPU, 8 GB (**mínimo** para o servidor) | Sim, com as travas | Os limites sugeridos são 2,5 GB para o app e 3,5 GB para o worker, com 1 ingestão simultânea e `RAG_EMBEDDER_THREADS=4`. A ingestão fica cerca de 2 vezes mais lenta que no notebook (**estimativa**: embedding limitado pela CPU). O Harrier não cabe com folga. |
| 8 vCPU, 16 GB (**recomendado**) | Sim, com folga | Cabem o Harrier, uma reindexação com o app no ar e o sistema operacional. A ingestão inicial dos 46 cabe numa noite (ver projeção). |
| GPU | Fora do escopo | O PyTorch vem do índice CPU (ADR-0023). Usar GPU exige outra imagem e outro ADR. |

**Disco mínimo:** 15 GB (imagem de 4 GB, pesos de 1,5 a 3 GB, dados abaixo de 2 GB, cache de build e logs). O recomendado é 30 GB.

**Rede:** só saída: GitHub (clone e GraphQL), Hugging Face (pesos, uma vez por volume) e as APIs de LLM. A entrada é a porta do app atrás de um proxy com HTTPS (pendência "HTTPS no endereço público").

### Projeção de tempo

Vazão medida em 8 núcleos e fp32: 348 textos em 3 min 12 s no `fabricaTransparencia` (1,8 por segundo, só a reindexação) e 1.365 textos em 18 min 40 s no `fabricaPainel_frontEnd` (1,2 por segundo, com todas as etapas e 75 ramos).

- Ingestão inicial: o tempo é o total de textos dividido por 1,2 a 1,8 por segundo, multiplicado por 8 / `RAG_EMBEDDER_THREADS` (**estimativa**). O total de textos dos 46 é 22.256 (seção acima).
- Sincronização sem mudanças: não carrega o modelo (lista vazia não chama o embedding), mas refaz a preparação inteira de cada repositório (fetch, `ls-tree` e `cat-file` de todos os ramos, `git log`, ativos, chunks e leitura de toda a collection) e chama o GitHub. O custo é de CPU leve e rede, por repositório; a medida dele é a tarefa 7.
- Resposta: mediana de 9,2 s, p90 de 95 s e máximo de 209 s nas 55 consultas do catálogo local (modos misturados, banco anterior à SPEC-039). O tempo é do LLM remoto e das filas dele, não do servidor.

## Riscos

Severidade: **A** pode derrubar a máquina ou corromper dados; **M** degrada ou engana a operação; **B** é incômodo ou futuro.

| # | Risco | Sev. | Evidência | Precisa cuidar? | Caminho |
| --- | --- | --- | --- | --- | --- |
| R1 | Sem `mem_limit` no Compose, o OOM do kernel escolhe a vítima no host inteiro, que pode ser o app, o banco ou outro serviço da Fábrica | A | `compose.yaml` sem limites; queda na SPEC-032 | **Sim** | Tarefa 4 |
| R2 | Sem limite de threads, o PyTorch abre uma thread por núcleo do host mesmo com `cpus` limitado, e o contêiner perde tempo em throttling | M | `local.py` não chama `set_num_threads`; o limite de CPU do contêiner não muda o número de núcleos que o processo enxerga | **Sim**, junto com R1 | Tarefa 3 |
| R3 | Os blobs grandes entram inteiros na RAM antes do filtro de 200 KB | M | `fabricaWeather`: 178 MB de texto, pico de 0,5 a 0,7 GB (**estimativa**) | Sim (barato) | Tarefa 2 |
| R4 | O teto suave (`RAG_WORKER_MEMORIA_MAX_MB`) mede a RSS, que no Python quase não cai depois de um pico, e o modelo fica carregado entre jobs. Depois de um job grande, os jobs seguintes podem parar por memória sem precisar dela (falso positivo). | M | `memoria.py` lê `VmRSS`; `executar` é um laço longo | **Sim**: escolher o padrão com folga e declarar | Sugestão: o worker sai depois de um job que passou de X (o `restart` do Compose o traz limpo), ou a conferência compara o crescimento durante o job. Hoje basta documentar: o teto suave fica acima de modelo mais pico, e o duro é o `mem_limit`. |
| R5 | O teto suave só é conferido nos avisos de progresso. Os picos acontecem dentro das etapas (`cat-file`, carga do modelo, gravação no Chroma), então ele detecta depois, se o processo sobreviver. | B | `execucao.py` (`gravar`) | Não; é o desenho | Declarar no guia: a trava dura é o `mem_limit` |
| R6 | Depois de um OOM, o job vira "interrompido: o worker parou durante a execução", sem dizer que foi memória | M | `interromper_executando` | Sim, para a visibilidade | Sugestão: no reinício, ler o `memory.events` do cgroup (`oom_kill`) e pôr o motivo no erro. Sem isso, o guia ensina a ler `docker compose ps` e `docker inspect` (`OOMKilled`). |
| R7 | Chroma `PersistentClient` aberto por dois processos (o app lê e o worker escreve). A documentação do Chroma recomenda um processo por diretório persistente. O app guarda o cliente em `cache_resource` e pode ver collections velhas depois de uma ingestão ou ler durante uma escrita. | M (**a confirmar**) | `IndiceChroma` em `montar_app` e em `montar_worker` sobre o mesmo `/dados/chroma`; nenhum ADR trata disso | **A confirmar** com um passo barato: ingerir um documento pequeno com o app aberto e perguntar sobre ele sem reiniciar o app | Se confirmar: ADR Proposto (Chroma em modo servidor no Compose, ou o app reabrir o cliente quando o job termina) |
| R8 | Os logs do Docker (driver `json-file`) crescem sem rotação. O worker imprime o resultado inteiro de cada job. | B | `compose.yaml` sem `logging` | Sim (uma linha) | `logging: {options: {max-size: 10m, max-file: "3"}}` no `x-rag`; entra no guia |
| R9 | Copiar o volume `dados` com tudo no ar pode pegar o SQLite em WAL e o Chroma no meio de uma escrita | M | SQLite WAL; Chroma com `chroma.sqlite3` e arquivos HNSW | Sim, no guia | Backup com o worker parado (`docker compose stop worker`), ou `sqlite3 .backup` para o catálogo e cópia do Chroma com o worker parado |
| R10 | O aviso "sem sinal" sai depois de 5 min sem progresso. O progresso sai a cada 100 textos. Em CPU fraca, 100 chunks longos, um clone grande ou a gravação no Chroma podem passar disso e acender um alarme falso. | B | `Job.sem_sinal`; `LOTE_PROGRESSO = 100` | Declarar | No guia: "sem sinal" é suspeita, não falha. Se repetir, reduzir o lote do progresso. |
| R11 | A agenda enfileira todos os indexados na mesma ordem. Com mais indexados que `RAG_FILA_MAXIMA`, os últimos da lista ficam sempre de fora. | B | `_enfileirar_todos`; 46 repositórios e teto de 60 hoje | Não agora | Regra no guia: `RAG_FILA_MAXIMA` maior ou igual aos indexados mais 10 |
| R12 | `rag-worker ingerir` pela CLI não passa pela fila: não conta no limite de simultâneas nem tem o teto suave | B | Já em "Desvios e notas" da SPEC-049 | Declarar | Guia: no servidor, ingerir pela interface |
| R13 | Mais de um worker com `recuperar_interrompidos` mata o job do outro | B | Já em "Desvios e notas" | Não, com 1 worker | Guia: um worker só |
| R14 | Os vetores ficam como lista Python (cerca de 25 KB por texto) até a gravação. Um repositório com 10 mil textos somaria cerca de 250 MB. | B | `ingerir.py`, `vetores.tolist()` em `local.py` | Não agora | Medir na tarefa 7. Se pesar, gravar por lote: muda o `Ingerir` e fica para depois da avaliação. |
| R15 | Usuários simultâneos esgotam a cota diária dos modelos antes de qualquer recurso do servidor | M | Até 9 chamadas por pergunta; cerca de 20 por dia num dos modelos | Fora desta spec | Cadeia com fallback (ADR-0028); declarar no guia |

## O que precisa ser cuidado, em ordem

1. **R1 e R2** (tarefas 4 e 3): são a única proteção contra derrubar o servidor. Não dependem de medida; os padrões podem ser provisórios.
2. **R4, R8 e R9**: decisões de configuração e de guia. O teto suave fica com folga, os logs ganham rotação e o backup é feito com o worker parado.
3. **R3** (tarefa 2): barata e com efeito medido num repositório real.
4. **R7**: confirmar com um passo leve antes de decidir. É o único risco que pode pedir ADR.
5. **Tarefa 1** (`--no-checkout`): poupa cerca de 200 MB de disco e não afeta a RAM. Fica por último.

R5, R10 a R14 e R15 só entram no guia de operação.
