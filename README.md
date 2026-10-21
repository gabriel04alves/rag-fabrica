# Artefato RAG — memória organizacional de repositórios

Artefato do TCC de Gabriel Alves: um assistente que responde perguntas sobre os projetos da organização a partir do código, da documentação, das issues e dos PRs do GitHub, citando as fontes e indicando quem trabalhou em cada parte.

> **Status:** em implementação. Veja [`docs/memoria/estado.md`](docs/memoria/estado.md).

## O que o sistema faz

- **Chat com escopo:** o usuário conversa dentro de um projeto e dos repositórios escolhidos, com histórico salvo.
- **Respostas com fonte:** toda resposta cita link permanente do GitHub, issue, PR ou documento; sem evidência, o sistema se abstém.
- **Autoria:** mostra quem trabalhou nos arquivos citados e responde "quem sabe sobre X".
- **Administração:** o admin cria projetos, associa repositórios, dispara sincronização e reindexação, envia documentos e ajusta o perfil do modelo.
- **Avaliação reproduzível:** uma CLI roda o golden com RAGAS sobre índice e perfil congelados.

A lista completa está em [`docs/requisitos/`](docs/requisitos/).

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
    adapt --> github[[GitHub API + git]]
```

Só o worker escreve no índice; o app e a CLI só leem. Detalhes em [`docs/arquitetura/visao-geral.md`](docs/arquitetura/visao-geral.md).

## Stack

| Camada | Escolha |
| --- | --- |
| Interface | Streamlit 1.59 ou superior, com `st.login` (Google) |
| Linguagem | Python 3.13, dependências fixadas com uv |
| Índice vetorial | ChromaDB local, uma collection por repositório |
| Dados operacionais | SQLite em modo WAL |
| Embeddings | `gemini-embedding-2`, 768 dimensões (ADR-0020) |
| Geração | Gemini Flash (versão a definir) |
| Avaliação | RAGAS, versão fixada |
| Arquitetura | Portas e adaptadores, fronteiras checadas pelo import-linter |
| Entrega | Docker Compose |

O motivo de cada escolha está nos [ADRs](docs/adr/README.md).

## Como subir com Docker Compose

É a forma de entrega (RNF07): basta o Docker com o Compose, sem Python na máquina.

```sh
cp .env.example .env              # preencha GEMINI_API_KEY, GEMINI_MODELO_GERADOR, GITHUB_TOKEN, GITHUB_ORG e RAG_SAL_PSEUDONIMO
docker compose -f docker/compose.yaml up --build -d   # constrói a imagem e sobe o app e o worker
```

Os arquivos do Docker ficam em [`docker/`](docker/). Para não repetir o `-f`, rode `export COMPOSE_FILE=docker/compose.yaml` uma vez no terminal; os exemplos abaixo supõem isso.

O app fica em <http://localhost:8501>, só na própria máquina. Se a porta estiver ocupada, use outra: `RAG_PORTA=8502 docker compose up -d`.

- **Dados:** a camada bruta, o Chroma e o `catalogo.db` ficam no volume `rag-fabrica_dados`, em `/dados` nos contêineres, e sobrevivem a `docker compose down`. `docker compose down -v` apaga o volume.
- **Segredos:** o `.env` não entra na imagem; o Compose o monta só para leitura em `/app/.env`, em tempo de execução, e as chaves não viram variáveis do contêiner nem aparecem no `docker inspect` (RNF05). Por isso, o `.env` precisa existir antes do `up`. O `RAG_DIR_DADOS` do `.env` é ignorado no contêiner.
- **Worker:** `docker compose logs -f worker` acompanha a fila. A CLI do worker roda no contêiner: `docker compose run --rm worker rag-worker ingerir <owner/repo> [--reprocessar] [--estimar]`.
- **Dados que já existem em `dados/`:** com a pilha parada, copie-os para o volume com `docker compose run --rm -v "$PWD/dados:/origem:ro" worker cp -a /origem/. /dados/`.
- **Atualizar:** depois de um `git pull`, `docker compose up --build -d` reconstrói a imagem com o `uv.lock` novo.

O volume nomeado é de propósito: o SQLite em modo WAL precisa de lock compartilhado entre os dois contêineres, o que falha numa pasta do host em `/mnt/c` (WSL) ou com dono diferente.

## Como rodar para desenvolver

```sh
uv sync                                          # Python 3.13 e dependências do uv.lock
cp .env.example .env                             # GEMINI_API_KEY, GEMINI_MODELO_GERADOR, GITHUB_TOKEN, GITHUB_ORG, RAG_SAL_PSEUDONIMO e o login
uv run rag-worker executar                       # worker: consome a fila de jobs (inventário e ingestão)
uv run rag-worker ingerir <owner/repo> [--reprocessar] [--estimar]  # ingere um repositório direto, sem a fila; --estimar só conta o custo
uv run streamlit run src/rag_fabrica/app/servidor.py  # chat e páginas de admin, pelo lançador do login
uv run pytest                                    # testes, sem rede
uv run pytest -m integracao                      # testes que chamam a Gemini API
uv run lint-imports                              # fronteiras da arquitetura
```

Os dados locais (clones, Chroma e `catalogo.db`) ficam em `dados/`, fora do Git.

Login (SPEC-014): por padrão, cada pessoa entra com a conta Google, e só entra quem o admin liberou em Admin › Usuários; os e-mails de `RAG_ADMINS` entram como admins. O cliente OAuth e o HTTPS do endereço público estão em [`docs/testes-manuais/014-acesso-bolsistas.md`](docs/testes-manuais/014-acesso-bolsistas.md). Para usar sem login, só na própria máquina, ponha `RAG_LOGIN=local` no `.env`: todo acesso entra como o admin local, e o app avisa na tela.

Fluxo do admin: em Admin › Inventário, "Atualizar inventário" pede o levantamento da organização; com o worker rodando, a tabela aparece e pode ser baixada em CSV. Dali se pede a ingestão dos repositórios escolhidos, e em Admin › Projetos eles são agrupados em projetos, que aparecem no seletor do chat.

## Estrutura do repositório

```text
.
├── AGENTS.md            # instruções para o agente de código (Claude Code)
├── README.md            # este arquivo
├── .python-version      # 3.13
├── .claude/
│   ├── commands/        # fluxo de entrega: /roadmap, /plano, /implementar, /verificar, /revisar, /pr, /merge, /release, /hotfix
│   └── skills/          # skills do agente, incluindo tcc-rag-fabrica (contexto acadêmico)
├── pyproject.toml       # dependências e contratos do import-linter
├── uv.lock
├── docker/              # Dockerfile, .dockerignore e compose.yaml: imagem única, serviços app e worker e o volume dados
├── .env.example         # variáveis, sem valores
├── src/rag_fabrica/     # código: domínio, portas, aplicação, adaptadores, composição, app e cli
├── tests/               # testes, com fakes das portas em tests/fakes.py
├── .github/             # template de PR e CI
└── docs/
    ├── README.md        # mapa da documentação e hierarquia de verdade
    ├── contexto/        # documentos de origem, imutáveis
    ├── arquitetura/     # visão atual: contêineres, módulos, fluxo, regras
    ├── requisitos/      # RFs e RNFs vigentes
    ├── adr/             # decisões de arquitetura numeradas
    ├── specs/           # specs do SDD em backlog/, ativas/ e finalizadas/, mais o roadmap
    ├── processo/        # GitFlow e fluxo de entrega
    └── memoria/         # estado, pendências, aprendizados e glossário
```

## Desenvolvimento

O projeto é desenvolvido com Claude Code, guiado por specs (SDD). Cada entrega tem uma spec em [`docs/specs/`](docs/specs/) com critério de aceite; decisões de arquitetura viram ADR; o estado entre sessões fica em [`docs/memoria/`](docs/memoria/). As regras para os agentes estão no [`AGENTS.md`](AGENTS.md).

Cada entrega percorre os mesmos commands do Claude Code, do plano ao merge:

```text
/roadmap → /plano → /implementar → /verificar → /revisar → /pr → /merge  (→ /release)
```

O `/revisar` confere a entrega contra a tese, com a skill `tcc-rag-fabrica`. O Git segue um GitFlow simplificado: branches de trabalho saem da `dev` e voltam por PR, e a `dev` vai para a `main` numa release com tag. Os guias estão em [`docs/processo/fluxo-de-entrega.md`](docs/processo/fluxo-de-entrega.md) e [`docs/processo/gitflow.md`](docs/processo/gitflow.md).
