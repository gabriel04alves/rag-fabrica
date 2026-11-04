# ADR-0033: Implantar no Fabroku (Dokku), mantendo o Docker Compose na máquina local

- **Status:** Proposto
- **Data:** 2026-11-03
- **Requisitos:** RNF07, RNF10, RNF05
- **Origem:** pedido do humano, por orientação do orientador; roadmap de 2026-11-03 ([SPEC-054](../specs/finalizadas/054-implantacao-fabroku.md))

## Contexto

O ADR-0012 entrega o artefato por Docker Compose numa máquina da Fábrica e deixa em aberto o HTTPS no endereço público (RNF10). A Fábrica tem o Fabroku, um painel sobre o Dokku para deploy dos seus apps. O orientador recomendou publicar o artefato por ele.

O Fabroku cria o app, define as variáveis de ambiente, dá um domínio com Let's Encrypt e faz deploy por `dokku git:sync --build` do repositório e do ramo escolhidos, também a cada push. O `Procfile` declara os processos `web` e `worker`. O painel não monta volumes, não limita memória e só roda uma lista fixa de comandos no contêiner (`fabroku run`).

## Decisão

1. O endereço público do artefato é um app do Fabroku, construído da imagem de `docker/Dockerfile`, a mesma do Compose, com dois processos: `web` (Streamlit) e `worker` (`rag-worker executar`).
2. O app segue o ramo `main`, que só recebe releases.
3. Os dados ficam em dois diretórios persistentes do host, montados pelo admin do Fabroku em `/dados` e `/modelos` nos dois processos (`dokku storage:mount`). O caminho do Dockerfile e os ajustes do nginx (tamanho do upload, timeout) também ficam com o admin.
4. As chaves chegam como variáveis de ambiente do app, definidas no painel. O `settings.py` continua sendo o único leitor da configuração (RNF05), e o `.env` vale na máquina local.
5. O Docker Compose (ADR-0012) continua sendo o caminho local, e a rodada de avaliação (SPEC-010) roda nele.

## Alternativas consideradas

- **Só o Compose numa máquina da Fábrica, com um proxy HTTPS próprio:** exige uma máquina dedicada e a configuração do proxy e do certificado à mão, sem o deploy pelo push.
- **Buildpack Python no lugar do Dockerfile:** o Fabroku o detecta por padrão, mas perderia o PyTorch só para CPU fixado na imagem, o `git` e o digest da imagem base (RNF08).
- **Postgres do Fabroku no lugar do SQLite:** o Fabroku oferece o serviço, mas a troca está avaliada como trabalho futuro (roadmap de 2026-11-02), e o Chroma continuaria precisando de disco.

## Consequências

- O RNF10 passa a ser atendido pelo domínio do Fabroku, com HTTPS. O `redirect_uri` do login Google é `https://<domínio>/oauth2callback`.
- **Desvio do RNF05:** as chaves ficam também nas variáveis do app no Fabroku (no banco dele e na configuração do Dokku), não só no `.env`. O acesso ao painel passa a valer como acesso às chaves.
- Sem limite de memória, um pico do app (2,2 GB) ou do worker (2,9 GB) pode levar o OOM do kernel a derrubar outros apps do servidor ([`capacidade.md`](../arquitetura/capacidade.md), risco R1). A orientação do Fabroku é subir assim e observar.
- Sem os volumes montados, cada deploy apaga o índice, o catálogo e os pesos. O deploy de verdade depende do admin.
- Os comandos `rag-worker ingerir` e `reindexar` não rodam pelo `fabroku run`. A ingestão no servidor é pela interface, que enfileira em `jobs` (RF02).
- Durante o deploy, o Dokku sobe o contêiner novo antes de parar o antigo, e a RAM pode dobrar por alguns segundos.
