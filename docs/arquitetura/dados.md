# Armazenamento de dados

**Status:** conferido contra o código em 2026-11-02 (SPEC-053), até a migração 023.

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

A CLI de avaliação (SPEC-010) usará o mesmo `responder`, só lendo o índice, que fica congelado durante a rodada (RF19).
