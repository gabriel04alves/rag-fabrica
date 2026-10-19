# Artefato RAG — memória organizacional de repositórios

Artefato do TCC de Gabriel Alves: um assistente que responde perguntas sobre os projetos da organização a partir do código, da documentação, das issues e dos PRs do GitHub, citando as fontes e indicando quem trabalhou em cada parte.

> **Status:** especificação concluída, código ainda não iniciado. Veja [`docs/memoria/estado.md`](docs/memoria/estado.md).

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

## Como rodar

Até a SPEC-002. O Docker Compose chega com a SPEC-009.

```sh
uv sync                                          # Python 3.13 e dependências do uv.lock
cp .env.example .env                             # GEMINI_API_KEY, GEMINI_MODELO_GERADOR, GITHUB_TOKEN, GITHUB_ORG, RAG_SAL_PSEUDONIMO
uv run rag-worker executar                       # worker: consome a fila de jobs (inventário e ingestão)
uv run rag-worker ingerir <owner/repo> [--reprocessar] [--estimar]  # ingere um repositório direto, sem a fila; --estimar só conta o custo
uv run streamlit run src/rag_fabrica/app/main.py # chat e páginas de admin
uv run pytest                                    # testes, sem rede
uv run pytest -m integracao                      # testes que chamam a Gemini API
uv run lint-imports                              # fronteiras da arquitetura
```

Os dados locais (clones, Chroma e `catalogo.db`) ficam em `dados/`, fora do Git.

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
