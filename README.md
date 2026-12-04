# Artefato RAG — memória organizacional de repositórios

Um assistente que responde perguntas sobre os projetos da organização a partir do código, da documentação, das issues e dos PRs do GitHub, citando as fontes e indicando quem trabalhou em cada parte.

## O que o sistema faz

- **Chat com escopo:** o usuário conversa dentro de um projeto e dos repositórios escolhidos, com histórico salvo.
- **Respostas com fonte:** toda resposta cita link permanente do GitHub, issue, PR ou documento; sem evidência, o sistema se abstém.
- **Autoria:** mostra quem trabalhou nos arquivos citados, pelo handle do GitHub, e responde "quem sabe sobre X".
- **Administração:** o admin cria projetos, associa repositórios, dispara sincronização e reindexação, envia documentos e ajusta o perfil do modelo.
- **Avaliação reproduzível:** um conjunto de perguntas de referência ([`docs/eval/golden.jsonl`](docs/eval/golden.jsonl)) mede a qualidade das respostas com o RAGAS, sobre índice e perfil congelados.

A lista completa de requisitos está em [`docs/requisitos/`](docs/requisitos/).

## Arquitetura

Um app Streamlit sobre um núcleo de portas e adaptadores, com um worker de ingestão e uma CLI de avaliação, sobre ChromaDB e SQLite locais.

```mermaid
flowchart LR
    app[App Streamlit] --> nucleo[Núcleo<br/>casos de uso e portas]
    worker[Worker de ingestão] --> nucleo
    cli[CLI de avaliação] --> nucleo
    nucleo --> adapt[Adaptadores]
    adapt --> chroma[(ChromaDB)]
    adapt --> sqlite[(SQLite WAL)]
    adapt --> disco[(Disco: camada bruta)]
    adapt --> gemini[[Gemini API]]
    adapt --> groq[[Groq e Ollama<br/>API compatível com a OpenAI]]
    adapt --> github[[GitHub API + git]]
```

Só o worker escreve no índice; o app e a CLI só leem. Detalhes em [`docs/arquitetura/visao-geral.md`](docs/arquitetura/visao-geral.md).

## Fluxo de uma pergunta

Do que o usuário digita no chat até a resposta com fontes. Com `MODO_MULTIAGENTE=on`, o padrão, a resposta passa por um orquestrador, por especialistas por classe de ativo, por um compositor e por um verificador. Com `off`, uma busca e uma chamada respondem (o modo simples).

```mermaid
flowchart TB
    u["Usuário pergunta no chat"] --> p["Perguntar: confere dono da conversa e permissão do projeto"]
    p --> h{"Há histórico na conversa?"}
    h -- sim --> rw["Reescrita: pergunta autônoma para a busca (leve)"]
    h -- não --> o
    rw --> o["Orquestrador: plano em JSON com especialistas, subperguntas, mapa e histórico (leve)"]
    o -- "plano inválido" --> s["Modo simples: uma busca e uma chamada (modelo do perfil)"]
    o --> b["Núcleo busca por classe no ChromaDB, com o embedder local; mapa e linha do tempo quando o plano pede"]
    b -- "nada abaixo do limiar" --> ab["Compositor sem evidência: diz que não achou, ensina o geral com [geral] e sugere quem trabalhou perto"]
    b --> e["Especialistas em paralelo (médio): Código, Documentação e Processo, Decisão, Autoria"]
    e --> c["Compositor (forte): resposta didática com [n] para o material da organização e [geral] para o conhecimento do modelo"]
    c --> v["Verificador (médio): confere cada afirmação contra os trechos; pode pedir uma revalidação"]
    v --> f["Núcleo: renumera as citações contra o que foi recuperado, mascara segredos e monta as fontes"]
    s --> f
    ab --> r
    f --> r["Registro em consultas e consultas_etapas; resposta no chat com fontes clicáveis e o selo 'conhecimento geral'"]
```

1. **Entrada:** o caso de uso `Perguntar` confere que a conversa é do usuário e que o projeto está liberado para ele. O escopo é o da conversa: os repositórios escolhidos e os documentos do projeto. Os agentes nunca escolhem o repositório.
2. **Reescrita:** com histórico, uma chamada leve transforma a pergunta numa pergunta autônoma para a busca.
3. **Plano:** o orquestrador lê a pergunta como dado e devolve, em JSON, que especialistas acionar e a subpergunta de cada um. Se o plano vier inválido, a pergunta segue o modo simples.
4. **Busca:** o núcleo executa as ferramentas de leitura. É uma busca vetorial por classe, com o embedder local e k vagas por especialista. O mapa do repositório e a linha do tempo entram como contexto quando o plano pede. Sem trecho abaixo do limiar do perfil, a resposta é abstenção.
5. **Análise:** cada especialista lê só os trechos da sua classe e devolve a sua parte com citações. A falha de um especialista não derruba os outros.
6. **Composição:** o compositor junta as partes numa resposta didática. Cada afirmação diz de onde veio: `[n]` para o material da organização e `[geral]` para o conhecimento do modelo.
7. **Verificação:** o verificador confere a resposta contra os trechos citados. Uma vez por pergunta, ele pode pedir a um especialista uma busca dirigida para revalidar.
8. **Saída:** o núcleo renumera as citações contra o que os agentes recuperaram, o que impede fonte inventada. A autoria aparece pelo handle do GitHub, e os segredos saem mascarados. A consulta é registrada com o modo, o plano, o veredito e uma linha por chamada ao LLM.

O teto é de 9 chamadas ao LLM por pergunta. O fluxograma detalhado, com o modelo, a ferramenta e o módulo de cada etapa, está em [`docs/arquitetura/modelos.md`](docs/arquitetura/modelos.md). Cada pacote de `src/rag_fabrica/` tem um README curto, a partir de [`src/rag_fabrica/README.md`](src/rag_fabrica/README.md). No app, o admin acompanha cada passo da resposta ao vivo pelo modo desenvolvedor.

## Stack

| Camada | Escolha |
| --- | --- |
| Interface | Streamlit 1.59 ou superior, com `st.login` (Google) |
| Linguagem | Python 3.13, dependências fixadas com uv |
| Índice vetorial | ChromaDB local, uma collection por repositório |
| Dados operacionais | SQLite em modo WAL |
| Embeddings | EmbeddingGemma 2 local em CPU, 768 dimensões; Harrier-0.6b como alternativa (`RAG_EMBEDDER`) |
| Geração | Gemini Flash, com Groq e Ollama pela API compatível com a OpenAI no modo multiagente; o modelo de cada papel fica no perfil |
| Avaliação | RAGAS, versão fixada |
| Arquitetura | Portas e adaptadores, fronteiras checadas pelo import-linter |
| Entrega | Docker Compose |

O motivo de cada escolha está nas [decisões de arquitetura](docs/adr/README.md).

## Como testar localmente

O caminho mais curto é o Docker Compose, que não pede Python na máquina. Para desenvolver, use o uv (seção [Como rodar para desenvolver](#como-rodar-para-desenvolver)). Nos dois casos, a configuração é a mesma: um arquivo `.env` na raiz do repositório.

### 1. Pré-requisitos

| Item | Para quê |
| --- | --- |
| Docker com o plugin Compose | Subir o app e o worker em contêineres |
| Git | Clonar este repositório; o worker também clona os repositórios ingeridos |
| Python 3.13 e [uv](https://docs.astral.sh/uv/) | Só para rodar fora do Docker. Não use o Python 3.14: o ChromaDB não importa |
| Uns 5 GB livres em disco | Imagem, pesos do modelo de embedding (cerca de 1 GB, baixados do Hugging Face na primeira execução) e índice |
| Conta Google | Chave da Gemini API e, se quiser login com Google, um projeto no Google Cloud |
| Conta no GitHub com acesso à organização | Token de leitura para o inventário e a ingestão |

### 2. Obter as credenciais

**Chave da Gemini API** (obrigatória). No [Google AI Studio](https://aistudio.google.com/apikey), crie uma chave em *Get API key › Create API key*. Ela vai em `GEMINI_API_KEY`. O nível gratuito basta para testar, com limite de requisições por minuto.

**Token do GitHub** (obrigatório para ingerir). O sistema só lê; dê ao token o mínimo de permissão.

1. Em *GitHub › Settings › Developer settings › Personal access tokens › Fine-grained tokens*, clique em *Generate new token*.
2. Em *Resource owner*, escolha a organização (ela pode exigir aprovação de um admin); em *Repository access*, *All repositories* ou só os que serão ingeridos.
3. Em *Repository permissions*, dê **Read-only** a *Contents*, *Issues*, *Pull requests* e *Metadata*. Nenhuma permissão de escrita.
4. Copie o token para `GITHUB_TOKEN` e o nome da organização (como aparece na URL do GitHub) para `GITHUB_ORG`.

Um token clássico também funciona, com o escopo `repo` para repositórios privados ou sem escopo para os públicos, mas dá mais acesso que o necessário.

**Chave da Groq** (opcional). Só é preciso se algum `RAG_MODELO_*` usar `groq:`. Crie em [console.groq.com](https://console.groq.com/keys) e ponha em `GROQ_API_KEY`. Atenção: o provedor recebe trechos do código dos repositórios do escopo.

### 3. Escolher o login

| `RAG_LOGIN` | Quando usar | O que pede |
| --- | --- | --- |
| `local` | Testar na própria máquina, sem configurar o Google | Nada além do `.env` mínimo. Todo acesso entra como o admin local, e o app avisa na tela |
| `google` (padrão) | Testar o login real, os papéis de admin e usuário e o termo de consentimento | Um cliente OAuth no Google Cloud (abaixo) |

#### Cliente OAuth no Google Cloud

Só para `RAG_LOGIN=google`.

1. No [Google Cloud Console](https://console.cloud.google.com/), crie um projeto ou escolha um existente.
2. Configure a tela de consentimento em *APIs e serviços › Tela de consentimento OAuth* (no console novo, *Google Auth Platform*):
   - tipo de usuário **Externo**;
   - nome do app e e-mail de suporte;
   - escopos `openid`, `email` e `profile`, que não exigem verificação do Google;
   - enquanto o app estiver em modo de teste, só os **usuários de teste** cadastrados ali conseguem entrar. Acrescente o seu e-mail e o de quem for testar.
3. Em *Credenciais › Criar credenciais › ID do cliente OAuth* (ou *Google Auth Platform › Clientes*), escolha **Aplicativo da Web** e, em *URIs de redirecionamento autorizados*, acrescente:
   - `http://localhost:8501/oauth2callback`, para o teste local;
   - `https://<endereço público>/oauth2callback`, se o app for publicado. O Google só aceita `http` em `localhost`.
4. Copie o *ID do cliente* para `GOOGLE_CLIENT_ID` e a *Chave secreta do cliente* para `GOOGLE_CLIENT_SECRET`.
5. Gere o segredo do cookie de sessão e ponha em `RAG_COOKIE_SECRET`:

   ```sh
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

6. Em `RAG_URL_PUBLICA`, ponha o endereço do app sem a barra final (`http://localhost:8501`). Ele precisa bater com o redirect autorizado no passo 3, inclusive a porta.
7. Em `RAG_ADMINS`, ponha o seu e-mail Google. A cada subida, os e-mails dali entram como admins; os demais usuários são liberados pelo admin no app, em *Usuários*.

O segredo do cliente fica só no `.env`: o app o entrega ao Streamlit em memória, sem `secrets.toml`.

### 4. Preencher o `.env`

```sh
cp .env.example .env
```

O [`.env.example`](.env.example) comenta cada variável. As que importam para o teste:

| Variável | Obrigatória | Valor |
| --- | --- | --- |
| `GEMINI_API_KEY` | Sim | A chave do AI Studio |
| `GEMINI_MODELO_GERADOR` | Sim, para o app | O modelo Gemini que responde, por exemplo `gemini-3.6-flash`. Só vale na primeira subida; depois, o modelo é trocado no app, em *Modelos* |
| `RAG_SAL_PSEUDONIMO` | Sim, para o app | Um valor aleatório longo, gerado como o `RAG_COOKIE_SECRET`. Não troque depois: ele forma o id pseudônimo do usuário no log de consultas |
| `GITHUB_TOKEN` | Para ingerir | O token somente leitura |
| `GITHUB_ORG` | Para o inventário | O nome da organização no GitHub |
| `RAG_LOGIN` | Não | `local` ou `google` (padrão) |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `RAG_COOKIE_SECRET`, `RAG_URL_PUBLICA`, `RAG_ADMINS` | Com `RAG_LOGIN=google` | Os valores do passo 3 |
| `MODO_MULTIAGENTE` | Não | `on` (padrão) ou `off` |
| `RAG_MODELO_LEVE`, `RAG_MODELO_MEDIO`, `RAG_MODELO_FORTE` | Não | Modelo de cada nível do modo multiagente, como `provedor:modelo`. Vazios, todos usam o `GEMINI_MODELO_GERADOR` |
| `GROQ_API_KEY` | Se algum modelo usar `groq:` | A chave da Groq |
| `OLLAMA_URL` | Se algum modelo usar `ollama:` | Padrão `http://localhost:11434/v1`; no Docker, `http://host.docker.internal:11434/v1` |
| `RAG_EMBEDDER` | Não | `embeddinggemma` (padrão) ou `harrier`. Trocar exige `rag-worker reindexar` |
| `RAG_DIR_DADOS` | Não | Padrão `dados`. Ignorado no Docker, que usa o volume |

Um `.env` mínimo para testar sem o Google, só com a Gemini:

```sh
GEMINI_API_KEY=<sua chave>
GEMINI_MODELO_GERADOR=gemini-3.6-flash
RAG_SAL_PSEUDONIMO=<valor aleatório longo>
GITHUB_TOKEN=<token somente leitura>
GITHUB_ORG=<organização>
RAG_LOGIN=local
```

Com o login Google, troque a última linha por:

```sh
RAG_LOGIN=google
GOOGLE_CLIENT_ID=<id do cliente>
GOOGLE_CLIENT_SECRET=<chave secreta do cliente>
RAG_COOKIE_SECRET=<valor aleatório longo>
RAG_URL_PUBLICA=http://localhost:8501
RAG_ADMINS=<seu e-mail Google>
```

Se faltar uma variável obrigatória ou um valor for inválido, o app mostra "Configuração incompleta" com o nome da variável, nunca o valor.

### 5. Subir com Docker Compose

```sh
docker compose -f docker/compose.yaml up --build -d   # constrói a imagem e sobe o app e o worker
```

A primeira construção demora alguns minutos. Para não repetir o `-f`, rode `export COMPOSE_FILE=docker/compose.yaml` uma vez no terminal; os exemplos abaixo supõem isso.

O app fica em <http://localhost:8501>, só na própria máquina. Se a porta estiver ocupada, use outra: `RAG_PORTA=8502 docker compose up -d`. Com o login Google, ajuste também o `RAG_URL_PUBLICA` e o redirect autorizado no Google Cloud para a nova porta.

- **Dados:** a camada bruta, o Chroma e o `catalogo.db` ficam no volume `rag-fabrica_dados`, em `/dados` nos contêineres, e sobrevivem a `docker compose down`. `docker compose down -v` apaga o volume, junto com os pesos baixados.
- **Segredos:** o `.env` não entra na imagem; o Compose o monta só para leitura em `/app/.env`, em tempo de execução, e as chaves não viram variáveis do contêiner nem aparecem no `docker inspect`. Por isso, o `.env` precisa existir antes do `up`.
- **Worker:** `docker compose logs -f worker` acompanha a fila. A CLI do worker roda no contêiner: `docker compose run --rm worker rag-worker ingerir <owner/repo> [--reprocessar] [--estimar]`.
- **Dados que já existem em `dados/`:** com a pilha parada, copie-os para o volume com `docker compose run --rm -v "$PWD/dados:/origem:ro" worker cp -a /origem/. /dados/`.
- **Atualizar:** depois de um `git pull`, `docker compose up --build -d` reconstrói a imagem com o `uv.lock` novo.
- **Parar:** `docker compose down`.

O volume nomeado é de propósito: o SQLite em modo WAL precisa de lock compartilhado entre os dois contêineres, o que falha numa pasta do host em `/mnt/c` (WSL) ou com dono diferente.

Limites de CPU e memória, recursos mínimos, backup e o que fazer quando o worker morre estão em [`docs/processo/operacao-servidor.md`](docs/processo/operacao-servidor.md); a análise de capacidade, em [`docs/arquitetura/capacidade.md`](docs/arquitetura/capacidade.md). O RAG agêntico, papel por papel, está em [`docs/arquitetura/rag-agentico.md`](docs/arquitetura/rag-agentico.md).

### 6. Primeiro uso

1. Abra <http://localhost:8501>. Com `RAG_LOGIN=google`, entre com o e-mail de `RAG_ADMINS` e aceite o termo de consentimento.
2. Em *Repositórios*, clique em "Atualizar inventário". Com o worker rodando, a tabela com os repositórios da organização aparece em seguida.
3. Escolha os repositórios e peça a ingestão. O painel no topo da página mostra a fila e o progresso. A primeira ingestão baixa os pesos do embedder e pode levar alguns minutos por repositório.
4. Em *Projetos*, crie um projeto e associe a ele os repositórios ingeridos.
5. No *Chat*, escolha o projeto e pergunte, por exemplo, "Como a autenticação foi implementada?" ou "Quem trabalhou no módulo de pagamentos?".
6. Opcional: em *Usuários*, libere outras contas Google como usuário ou admin. Cada uma precisa estar também entre os usuários de teste do Google Cloud.

Para ingerir sem passar pela interface: `docker compose run --rm worker rag-worker ingerir <owner/repo>`. Use `--estimar` antes para ver o tamanho e o custo.

### Problemas comuns

| Sintoma | Causa provável |
| --- | --- |
| "Configuração incompleta" na tela | Variável obrigatória vazia ou valor inválido no `.env`; a mensagem diz qual |
| `redirect_uri_mismatch` no Google | `RAG_URL_PUBLICA` diferente do redirect autorizado (porta, `http` ou barra final) |
| "Acesso bloqueado" ou "app não verificado" no Google | O e-mail não está entre os usuários de teste da tela de consentimento |
| "Sem acesso" depois do login | A conta não foi liberada em *Usuários* e não está em `RAG_ADMINS` |
| O inventário não aparece | O worker não está rodando, ou `GITHUB_ORG` está vazio |
| A ingestão falha com erro do GitHub | Token sem acesso à organização (falta aprovação) ou sem leitura de *Contents*, *Issues* ou *Pull requests* |
| Erro 429 na resposta | Limite da Gemini API no nível gratuito; espere um minuto ou configure outro provedor nos `RAG_MODELO_*` |

## Implantação no Fabroku (opcional)

**Para rodar localmente, nada desta seção é necessário:** o Docker Compose ou o uv bastam.

O endereço público do app fica no Fabroku, o painel de deploy da Fábrica de Software, que roda sobre o [Dokku](https://dokku.com/). Para isso, o repositório traz um [`Procfile`](Procfile) na raiz, que declara os dois processos:

| Processo | Comando | Papel |
| --- | --- | --- |
| `web` | `streamlit run src/rag_fabrica/app/servidor.py` na porta `$PORT` | O app, com as mesmas opções do serviço `app` do Compose. A porta é a que o Dokku define, e o nginx dele fica na frente com HTTPS |
| `worker` | `rag-worker executar` | O worker, que consome a fila de jobs e dispara a sincronização agendada |

A imagem é a mesma do Compose ([`docker/Dockerfile`](docker/Dockerfile)): o Dokku só lê do `Procfile` quais processos subir. Um teste impede que o `Procfile` e o `compose.yaml` divirjam, então o que roda no servidor é o mesmo que roda na máquina local.

O que muda em relação ao Compose:

- **Segredos:** as variáveis vão no painel do app, não num `.env`. O app lê do ambiente as mesmas chaves do `.env`.
- **Login:** `RAG_LOGIN=google` e `RAG_URL_PUBLICA=https://<domínio>`, com o redirect `https://<domínio>/oauth2callback` autorizado no cliente OAuth. Sem `https`, o app recusa a configuração.
- **Dados e pesos:** pastas do servidor montadas em `/dados` e `/modelos`; sem elas, cada deploy apaga o índice.
- **Worker:** o Dokku sobe só o `web` por padrão; o `worker` precisa ser escalado para 1.
- **Deploy:** segue a `main`, com `fabroku deploy --skip-verify`.

**Reuso:** o `Procfile` é o formato padrão das plataformas no estilo Heroku. O mesmo arquivo serve para implantar em outro Dokku ou no Heroku, desde que a plataforma construa a imagem pelo `docker/Dockerfile`, monte armazenamento persistente para `/dados` e suba um processo `worker` além do `web`.

Os comandos do servidor, as variáveis do painel e os riscos de memória estão na seção "Fabroku" de [`docs/processo/operacao-servidor.md`](docs/processo/operacao-servidor.md).

## Como rodar para desenvolver

Com o `.env` preenchido como acima:

```sh
uv sync                                          # Python 3.13 e dependências do uv.lock
uv run rag-worker executar                       # worker: consome a fila de jobs (inventário e ingestão) e dispara a sincronização agendada
uv run streamlit run src/rag_fabrica/app/servidor.py  # chat e páginas de admin, pelo lançador do login (em outro terminal)
```

O worker e o app são processos separados; deixe os dois rodando. Outros comandos:

```sh
uv run rag-worker ingerir <owner/repo> [--reprocessar] [--estimar]  # ingere um repositório direto, sem a fila; --estimar só conta o custo
uv run rag-worker reindexar                      # refaz da camada bruta todos os repositórios e documentos, depois de trocar o RAG_EMBEDDER
uv run pytest                                    # testes, sem rede
uv run pytest -m integracao                      # testes que chamam a Gemini API ou carregam os pesos dos embedders locais
uv run lint-imports                              # fronteiras da arquitetura
```

Os dados locais (clones, Chroma e `catalogo.db`) ficam em `dados/`, fora do Git.

## Estrutura do repositório

```text
.
├── README.md            # este arquivo
├── .python-version      # 3.13
├── pyproject.toml       # dependências e contratos do import-linter
├── uv.lock
├── Procfile             # processos web e worker para o deploy no Fabroku (Dokku); não é usado localmente
├── docker/              # Dockerfile, .dockerignore e compose.yaml: imagem única, serviços app e worker e o volume dados
├── .env.example         # variáveis, sem valores
├── src/rag_fabrica/     # código: domínio, portas, aplicação, adaptadores, composição, app e cli
├── tests/               # testes, com fakes das portas em tests/fakes.py
├── scripts/             # utilitários de medição
├── .github/             # template de PR e CI
└── docs/
    ├── README.md        # mapa da documentação
    ├── arquitetura/     # visão atual: contêineres, módulos, fluxo, regras
    ├── requisitos/      # requisitos funcionais e não funcionais
    ├── adr/             # decisões de arquitetura numeradas
    ├── specs/           # especificação de cada entrega, com critério de aceite
    ├── eval/            # conjunto de perguntas de referência para a avaliação
    ├── processo/        # fluxo de Git e operação do servidor
    └── memoria/         # glossário e notas do projeto
```

## Desenvolvimento

Cada entrega parte de uma especificação em [`docs/specs/`](docs/specs/), com critério de aceite, e as decisões de arquitetura ficam registradas em [`docs/adr/`](docs/adr/README.md). O Git segue um GitFlow simplificado: as branches de trabalho saem da `dev` e voltam por PR, e a `dev` vai para a `main` numa release com tag ([`docs/processo/gitflow.md`](docs/processo/gitflow.md)).
