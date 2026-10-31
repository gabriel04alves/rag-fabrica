# Artefato RAG — memória organizacional de repositórios

Artefato do TCC de Gabriel Alves: um assistente que responde perguntas sobre os projetos da organização a partir do código, da documentação, das issues e dos PRs do GitHub, citando as fontes e indicando quem trabalhou em cada parte.

> **Status:** em implementação. Veja [`docs/memoria/estado.md`](docs/memoria/estado.md).

## O que o sistema faz

- **Chat com escopo:** o usuário conversa dentro de um projeto e dos repositórios escolhidos, com histórico salvo.
- **Respostas com fonte:** toda resposta cita link permanente do GitHub, issue, PR ou documento; sem evidência, o sistema se abstém.
- **Autoria:** mostra quem trabalhou nos arquivos citados e responde "quem sabe sobre X".
- **Administração:** o admin cria projetos, associa repositórios, dispara sincronização e reindexação, envia documentos e ajusta o perfil do modelo.
- **Avaliação reproduzível:** uma CLI roda o golden com RAGAS sobre índice e perfil congelados (a CLI de avaliação vem na SPEC-010; ainda não existe).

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
    adapt --> groq[[Groq e Ollama<br/>API compatível com a OpenAI]]
    adapt --> github[[GitHub API + git]]
```

Só o worker escreve no índice; o app e a CLI só leem. Detalhes em [`docs/arquitetura/visao-geral.md`](docs/arquitetura/visao-geral.md).

## Fluxo de uma pergunta

Do que o usuário digita no chat até a resposta com fontes. Com `MODO_MULTIAGENTE=on`, o padrão, a resposta passa por um orquestrador, por especialistas por classe de ativo, por um compositor e por um verificador. Com `off`, uma busca e uma chamada respondem, como antes (o modo simples).

```mermaid
flowchart TB
    u["Usuário pergunta no chat"] --> p["Perguntar: confere dono da conversa e permissão do projeto (ADR-0016)"]
    p --> h{"Há histórico na conversa?"}
    h -- sim --> rw["Reescrita: pergunta autônoma para a busca (leve)"]
    h -- não --> o
    rw --> o["Orquestrador: plano em JSON com especialistas, subperguntas, mapa e histórico (leve)"]
    o -- "plano inválido" --> s["Modo simples: uma busca e uma chamada (modelo do perfil)"]
    o --> b["Núcleo busca por classe no ChromaDB, com o embedder local; mapa e linha do tempo quando o plano pede"]
    b -- "nada abaixo do limiar" --> ab["Compositor sem evidência: diz que não achou, ensina o geral com [geral] e sugere quem trabalhou perto"]
    b --> e["Especialistas em paralelo (médio): código A1, documentação A2/A4, porquê A3, autoria A5"]
    e --> c["Compositor (forte): resposta didática com [n] para a Fábrica e [geral] para o conhecimento do modelo"]
    c --> v["Verificador (médio): confere cada afirmação contra os trechos; pode pedir uma revalidação"]
    v --> f["Núcleo: renumera as citações contra o que foi recuperado, mascara segredos e monta as fontes"]
    s --> f
    ab --> r
    f --> r["Registro em consultas e consultas_etapas; resposta no chat com fontes clicáveis e o selo 'conhecimento geral'"]
```

1. **Entrada:** o caso de uso `Perguntar` confere que a conversa é do usuário e que o projeto está liberado para ele. O escopo é o da conversa: os repositórios escolhidos e os documentos do projeto. Os agentes nunca escolhem o repositório.
2. **Reescrita:** com histórico, uma chamada leve transforma a pergunta numa pergunta autônoma para a busca (RF06).
3. **Plano:** o orquestrador lê a pergunta como dado e devolve, em JSON, que especialistas acionar e a subpergunta de cada um. Se o plano vier inválido, a pergunta segue o modo simples.
4. **Busca:** o núcleo executa as ferramentas de leitura. É uma busca vetorial por classe, com o embedder local e k vagas por especialista. O mapa do repositório e a linha do tempo entram como contexto quando o plano pede. Sem trecho abaixo do limiar do perfil, a resposta é abstenção (RF14).
5. **Análise:** cada especialista lê só os trechos da sua classe e devolve a sua parte com citações. A falha de um especialista não derruba os outros.
6. **Composição:** o compositor junta as partes numa resposta didática. Cada afirmação diz de onde veio: `[n]` para o material da Fábrica e `[geral]` para o conhecimento do modelo (ADR-0026).
7. **Verificação:** o verificador confere a resposta contra os trechos citados. Uma vez por pergunta, ele pode pedir a um especialista uma busca dirigida para revalidar.
8. **Saída:** o núcleo renumera as citações contra o que os agentes recuperaram, o que impede fonte inventada (RF12). A autoria aparece pelo handle (RF13), e os segredos saem mascarados (RF18). A consulta é registrada com o modo, o plano, o veredito e uma linha por chamada ao LLM.

O teto é de 9 chamadas ao LLM por pergunta (ADR-0025). O fluxograma detalhado, com o modelo, a ferramenta e o módulo de cada etapa, está em [`docs/arquitetura/modelos.md`](docs/arquitetura/modelos.md). Cada pacote de `src/rag_fabrica/` tem um README curto, a partir de [`src/rag_fabrica/README.md`](src/rag_fabrica/README.md). No app, o admin acompanha cada passo ao vivo pelo "Modo desenvolvedor", em Configurações.

## Stack

| Camada | Escolha |
| --- | --- |
| Interface | Streamlit 1.59 ou superior, com `st.login` (Google) |
| Linguagem | Python 3.13, dependências fixadas com uv |
| Índice vetorial | ChromaDB local, uma collection por repositório |
| Dados operacionais | SQLite em modo WAL |
| Embeddings | EmbeddingGemma 2 local em CPU, 768 dimensões; Harrier-0.6b como alternativa (`RAG_EMBEDDER`, ADR-0023) |
| Geração | Gemini Flash, com Groq e Ollama pela API compatível com a OpenAI no modo multiagente; o modelo de cada papel fica no perfil (ADR-0025, ADR-0028) |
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
- **Servidor:** limites de CPU e memória, recursos mínimos, primeira ingestão, backup e o que fazer quando o worker morre estão em [`docs/processo/operacao-servidor.md`](docs/processo/operacao-servidor.md); a análise de capacidade, em [`docs/arquitetura/capacidade.md`](docs/arquitetura/capacidade.md). O RAG agêntico, papel por papel, está em [`docs/arquitetura/rag-agentico.md`](docs/arquitetura/rag-agentico.md).

O volume nomeado é de propósito: o SQLite em modo WAL precisa de lock compartilhado entre os dois contêineres, o que falha numa pasta do host em `/mnt/c` (WSL) ou com dono diferente.

## Como rodar para desenvolver

```sh
uv sync                                          # Python 3.13 e dependências do uv.lock
cp .env.example .env                             # GEMINI_API_KEY, GEMINI_MODELO_GERADOR, GITHUB_TOKEN, GITHUB_ORG, RAG_SAL_PSEUDONIMO e o login
uv run rag-worker executar                       # worker: consome a fila de jobs (inventário e ingestão) e dispara a sincronização agendada
uv run rag-worker ingerir <owner/repo> [--reprocessar] [--estimar]  # ingere um repositório direto, sem a fila; --estimar só conta o custo
uv run rag-worker reindexar                      # refaz da camada bruta todos os repositórios e documentos, depois de trocar o RAG_EMBEDDER
uv run streamlit run src/rag_fabrica/app/servidor.py  # chat e páginas de admin, pelo lançador do login
uv run pytest                                    # testes, sem rede
uv run pytest -m integracao                      # testes que chamam a Gemini API ou carregam os pesos dos embedders locais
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
