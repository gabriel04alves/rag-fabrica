# `composicao`

A raiz de composição (R2): lê o `.env` e liga cada adaptador à sua porta. Só `settings.py` lê configuração e ambiente (RNF05); os segredos saem daqui só para dentro dos adaptadores. A API raiz reexporta a configuração, o login, os serviços e as duas montagens (`montar_app` e `montar_worker`), e as fábricas pelo módulo `factories`.

| Módulo | Responsabilidade |
| --- | --- |
| `settings.py` | `Configuracao`, `carregar_configuracao`, as chaves do `.env`, os tipos de embedder, provedor e login, e `ConfiguracaoInvalida`; o único que lê `.env` e ambiente. |
| `login.py` | O admin local do modo sem login, a conferência das credenciais e a seção `[auth]` do `st.login` (SPEC-014). |
| `factories.py` | As fábricas dos adaptadores: catálogo, fila, documentos, armazém, embedder, gerador e provedores (ADR-0021, ADR-0023). |
| `servicos_worker.py` | `ServicosWorker` e `montar_worker`: ingestão, reindexação, agenda e laço da fila (RF02). |
| `servicos_avaliacao.py` | As montagens da avaliação (`montar_validacao` e, adiante, a rodada, o julgamento e os relatórios); só lê o índice (RF19, SPEC-057). |
| `servicos_app.py` | `ServicosApp` e `montar_app`, em montagens por área (projetos, ingestão, perfil, chat, contas e documentos); define o fuso do painel. |

O app e o worker chamam as fábricas pelo módulo (`factories.embedder(config)`), não por um nome importado, para que o `monkeypatch` dos testes alcance a chamada.
