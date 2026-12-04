# Visão geral da arquitetura

O artefato é um app Streamlit sobre um núcleo de portas e adaptadores, com um worker de ingestão e uma CLI de avaliação, sobre ChromaDB e SQLite locais.

Fonte: [especificação de 2026-10-04](../contexto/2026-10-04-especificacao-artefato-rag.md). Os diagramas abaixo foram reconstruídos a partir do texto, porque os originais se perderam na cópia.

## Contêineres

Três processos usam o núcleo como biblioteca. Só o worker escreve no índice; o app e a CLI só leem.

```mermaid
flowchart LR
    user([Usuário / Admin])
    subgraph compose["Docker Compose (local) ou Fabroku (endereço público), mesma imagem"]
        app[App Streamlit]
        worker[Worker de ingestão]
        cli[CLI de avaliação]
        chroma[(ChromaDB<br/>uma collection por repositório<br/>e uma de documentos)]
        sqlite[(SQLite WAL<br/>catálogo, conversas, jobs, consultas)]
        raw[(Disco<br/>clones, JSON de issues e PRs<br/>e documentos enviados)]
        pesos[(Pesos do embedder local<br/>EmbeddingGemma 2 ou Harrier)]
    end
    hf[[Hugging Face<br/>download dos pesos, uma vez]]
    github[[API do GitHub + git]]
    gemini[[Gemini API<br/>geração]]
    google[[Google OAuth]]

    user --> app
    app -- login --> google
    app -- lê --> chroma
    app -- lê e escreve --> sqlite
    app -- enfileira em jobs --> sqlite
    app -- grava o original enviado --> raw
    worker -- consome jobs --> sqlite
    worker -- escreve --> chroma
    worker -- escreve --> raw
    worker -- coleta --> github
    worker -- embeddings em CPU --> pesos
    app -- embedding da pergunta em CPU --> pesos
    pesos -. primeira carga .-> hf
    app -- geração --> gemini
    cli -- lê --> chroma
    cli -- lê e escreve --> sqlite
    cli -- geração e juiz --> gemini
```

No `docker/compose.yaml` (SPEC-009), o app e o worker são serviços da mesma imagem, construída com `uv sync --locked --no-dev` sobre Python 3.13 e com o binário `git` para o coletor. O Chroma (`chroma/`), o SQLite (`catalogo.db`) e a camada bruta (`bruto/`) ficam no volume nomeado `dados`, montado em `/dados` nos dois serviços; o SQLite em WAL funciona entre os dois contêineres porque o volume está no mesmo host. O `.env` não entra na imagem: o Compose o monta só para leitura em `/app/.env`, onde a composição o lê, e as chaves não viram variáveis do contêiner. Só o `RAG_DIR_DADOS=/dados` e o `HF_HOME=/modelos` vão como variáveis; o primeiro tem precedência sobre o `.env`. Os pesos do embedder local (ADR-0023) ficam no volume `modelos`, em `/modelos`: baixam do Hugging Face na primeira carga, na revisão fixada na composição, e o app e o worker os dividem. O PyTorch da imagem é só para CPU. O app sobe pelo lançador `app/servidor.py` (SPEC-014) e, no Compose, só escuta em `127.0.0.1`. A CLI de avaliação (`rag-avaliacao`, SPEC-057) fica fora da imagem: roda na máquina local, com o grupo de dependências `avaliacao` (o RAGAS e o que ele traz), que o `Dockerfile` deixa de fora com `--no-group avaliacao`.

O endereço público é um app do Fabroku, o painel de deploy da Fábrica sobre o Dokku ([ADR-0033](../adr/0033-implantacao-no-fabroku.md), Proposto; SPEC-054). Ele constrói a mesma imagem de `docker/Dockerfile` a partir da `main` e sobe os dois processos do `Procfile` da raiz, `web` (o Streamlit na porta `$PORT`, com as opções do serviço `app`) e `worker`, que um teste mantém iguais aos do Compose. O domínio do Fabroku dá o HTTPS (RNF10). As chaves chegam como variáveis do app, que o `settings.py` lê do ambiente sem o `.env`; o admin monta as pastas do host em `/dados` e `/modelos` e aponta o Dockerfile. Lá não há limite de CPU nem de memória; sobra o teto suave do worker. O Compose segue como o caminho local e o da avaliação.

O Compose também põe as travas da SPEC-049: `cpus`, `mem_limit` e rotação de logs por serviço (`RAG_APP_CPUS`, `RAG_APP_MEMORIA`, `RAG_WORKER_CPUS`, `RAG_WORKER_MEMORIA`), `RAG_EMBEDDER_THREADS` igual às CPUs, e, na fila, `RAG_INGESTOES_SIMULTANEAS`, `RAG_FILA_MAXIMA` e `RAG_WORKER_MEMORIA_MAX_MB` (o painel de ingestão de Admin › Repositórios mostra tudo ao vivo, pelo `PainelDaIngestao`). O clone é feito sem cópia de trabalho (`--no-checkout`) e o coletor não lê blob acima do teto de tamanho da seleção. Valores, recursos mínimos do servidor, backup e atualização estão em [`operacao-servidor.md`](../processo/operacao-servidor.md); as medidas e a projeção para os 46 repositórios, em [`capacidade.md`](capacidade.md).

## Módulos

O núcleo não importa Streamlit, Chroma nem o SDK do Gemini; trocar qualquer um deles é trocar um adaptador.

```mermaid
flowchart TB
    subgraph entradas[Entradas]
        ui[app Streamlit]
        wk[worker]
        ev[CLI de avaliação]
    end
    comp[composição<br/>lê o .env e liga adaptadores às portas]
    subgraph nucleo[Núcleo]
        uc[casos de uso<br/>responder, ingerir, avaliar, administrar]
        dom[domínio]
        portas[portas]
    end
    subgraph adaptadores[Adaptadores]
        a_chroma[índice vetorial: Chroma]
        a_llm[LLM: Gemini]
        a_emb[embeddings: EmbeddingGemma 2 ou Harrier em CPU, ou Gemini]
        a_gh[coleta: GitHub e git]
        a_sql[repositórios: SQLite]
        a_disk[camada bruta: disco]
    end

    ui --> uc
    wk --> uc
    ev --> uc
    comp --> adaptadores
    comp --> entradas
    uc --> dom
    uc --> portas
    adaptadores -. implementam .-> portas
```

No código, tudo fica em `src/rag_fabrica/`:

| Pacote | Papel |
| --- | --- |
| `dominio/` | Entidades nos contextos `ingestao/`, `resposta/`, `chat/`, `gestao/`, `contas/` e `perfil/`, com a taxonomia na raiz. `dominio/__init__.py` preserva a API pública. |
| `portas/` | `Protocol`s por área: `coleta.py`, `indice.py`, `geracao.py`, `catalogo.py`, `perfis.py`, `agenda.py`, `fila.py`, `conversas.py`, `usuarios.py`, `documentos.py` e `relogio.py`. `catalogo.py` separa `CatalogoRepositorios`, `CatalogoInventario`, `CatalogoProjetos` e `RegistroConsultas`; `Catalogo` soma as quatro. Casos de uso anotam a porta do agregado que utilizam: `Responder` e painel usam consultas; ingestão e gestão dos repositórios usam repositórios; inventário usa inventário; gestão e acesso a projetos usam projetos. `EscopoDoProjeto` só lê repositórios; `Perguntar` recebe a soma de projetos e repositórios (`CatalogoDaConversa`, em `aplicacao/chat/conversas.py`). A API de `rag_fabrica.portas` permanece reexportada. Só o worker chama `Fila.registrar_progresso` e as operações de escrita do `IndiceVetorial` (RF02). |
| `aplicacao/` | Casos de uso nos mesmos sete contextos do domínio, `ingestao/` (só o worker), `resposta/`, `chat/`, `gestao/`, `contas/`, `perfil/` e `avaliacao/` (SPEC-057: golden, validação, rodada, estimativa, julgamento e relatórios), com `acesso.py` e `segredos.py`, transversais, na raiz; a ordem entre eles é conferida pelo import-linter (R16: `chat` e `avaliacao` acima, os demais independentes entre si), e a interface e as CLIs não importam `ingestao` nem `resposta` (R4). Por módulo: `ingerir`, `responder` (lê o perfil ativo, ou a versão fixada, uma vez por pergunta e monta dela as cadeias de modelos de cada papel, SPEC-026, reescreve a pergunta de acompanhamento com o histórico, se abstém sem evidência e registra toda consulta, inclusive a que falha), `conversas` (iniciar, listar, abrir e perguntar, com escopo fixo, dono conferido e a permissão do projeto conferida a cada chamada, SPEC-022), `feedback` (`AvaliarResposta` e `FeedbackDaConversa`: o voto e o comentário da resposta, com o dono da consulta conferido e o comentário mascarado, SPEC-018), `perfil` (semente, versão nova e, na SPEC-017, `ConfiguracaoResposta` e `DefinirConfiguracao`: temperatura, top-k, limiar e política numa versão nova que mantém o modelo e o mapa, só admin, com a política sem segredo), `modelos` (`MapaDeModelos` e `DefinirModelos`, só admin, que recusa o provedor desconhecido ou sem chave, e `SemearModelos`, que leva o mapa do `.env` ao perfil uma vez, SPEC-026), `catalogo`, `levantamento` (inventário), `inventario`, `projetos` (`ListarProjetos` devolve só os permitidos ao usuário, e `DefinirAcessoProjeto`, só admin, torna o projeto aberto ou restrito e escolhe os membros, SPEC-022), `jobs`, `repositorios` (estado, sincronizar, reindexar, pausar e remover), `sincronizacao` (ver e configurar a agenda, sincronizar todos agora e, pelo worker, enfileirar quando a agenda vence, SPEC-015), `painel` (painel de uso: agrega as consultas no fuso de Araquari e o feedback delas; não lê o texto da pergunta nem o do comentário), `execucao` (só o worker; liga o progresso da ingestão a `jobs`), `remocao` (só o worker), `documentos` (enviar, vincular e desvincular vários, listar, reenfileirar, editar a descrição, enviar versão nova, pedir a remoção, abrir, só com projeto permitido, e baixar o original, SPEC-016), `indexacao_documentos` (só o worker: indexar e remover) e `usuarios` (`Entrar`, `RegistrarConsentimento`, `ListarUsuarios`, `SalvarUsuario`, que nunca deixa o sistema sem admin ativo, e `SemearAdmins`), com `acesso.exigir_admin` e `acesso.exigir_permissao` (ADR-0016); mais a seleção e a classificação (`selecao`), o filtro de segredos (`segredos`, que também mascara pergunta, resposta e erro do chat antes de gravar), a camada prata (`ativos`), o chunking e o prompt (a regra do diagrama fica nas `INSTRUCOES`, e o modelo decide quando desenhar, SPEC-038). O `responder` junta ao contexto o mapa de cada repositório do escopo (`IndiceVetorial.mapa`, leitura por metadado, sem vetor), depois dos trechos recuperados e só quando há evidência |
| `adaptadores/` | `documentos/` (`extrator.py` com o `ExtratorDocumentos`, com `pypdf` para o PDF e a biblioteca padrão para DOCX e Markdown, e `armazem.py` com o `ArmazemEmDisco`), `git.py` (clone, árvore de cada ramo com `ls-tree` e `cat-file --batch`, sem checkout, e `git log`), `github/` (cliente GraphQL em `client.py`, textos em `queries.py`, conversões em `mappers.py` e adaptadores em `organizacao.py`, `rastreador.py` e `identidades.py`; a coleta grava issues, PRs e autores na camada bruta), `chroma.py`, `gemini.py` (geração e o embedder Gemini), `embedder_local.py` (os embedders locais, `EmbedderEmbeddingGemma` e `EmbedderHarrier`, com o `sentence-transformers` em CPU e fp32; o PyTorch só é importado na primeira chamada, ADR-0023), `sqlite/` (`database.py` para conexão, WAL e migrações, `mappers.py` para conversões, `catalogo/` com repositórios, inventário, projetos e consultas, somados em `completo.CatalogoSqlite`; perfis, agenda, usuários, fila, conversas, feedback e documentos em módulos próprios; o registro da consulta insere consulta e etapas em passos, na mesma transação), `sistema/` (`pseudonimo.py` com HMAC-SHA256 e o sal do `.env`, `relogio.py` e `memoria.py`) |
| `composicao/` | `settings.py` lê o `.env` e o ambiente (o único módulo que o faz) e valida cada valor. `login.py` traz o modo (`google` ou `local`), a conferência das credenciais e a seção `[auth]` do Streamlit (`segredos_do_login`, SPEC-014). `factories.py` cria os adaptadores (catálogo, fila, documentos, armazém, embedder, gerador e provedores de geração com as chaves). `servicos_worker.py` monta o worker. `servicos_app.py` semeia a versão 1 do perfil com o modelo do `.env` se ainda não há perfil e, se o perfil ativo não tem mapa de modelos, uma versão com o mapa dos `RAG_MODELO_*` (SPEC-026), libera os admins do `RAG_ADMINS` a cada subida, monta os casos de uso por área (projetos, ingestão, perfil, chat, contas e documentos) e define o fuso do painel (`America/Sao_Paulo`). `composicao/__init__.py` preserva a API pública |
| `app/` | Streamlit: `servidor.py`, o lançador `st.App` que entrega a seção `[auth]` em memória; `sessao.py`, que a cada execução lê o `st.user`, chama `Entrar` e mostra as telas de entrada, sem acesso e consentimento; `main.py` com `st.navigation` por papel, escondida, e a navegação na barra lateral (`components.configuracoes`, no topo, com as páginas de admin à vista; fora do chat, "Voltar ao chat" acima delas; `components.menu_da_conta`, no fim, com Perfil e Sair; SPEC-030), e as páginas em `app_pages/` (Perfil, com o termo; Admin › Usuários; Admin › Modelos, com os provedores, se cada chave existe, e a cadeia de cada papel, que salva como versão nova do perfil, SPEC-026; Admin › Resposta, com a temperatura, o top-k, o limiar e a política de resposta, que salva como versão nova, SPEC-017; chat, com as conversas do usuário na barra lateral, os três pontos ao lado de cada uma, que abrem o diálogo "Opções da conversa" (`app/menu_conversa.py`) para compartilhar o link (`app/compartilhar.py`) e exportar em `.json` (`app/exportar.py`) e a página fora do menu `compartilhada.py`, que abre o link só para leitura e continua numa conversa própria (SPEC-056), o escopo escolhido ao abrir a conversa e o `st.feedback` com o comentário opcional em cada resposta; Admin › Projetos, onde o admin cria, renomeia, edita os repositórios, define o acesso (aberto ou restrito, com os membros e o aviso do repositório que também está num projeto aberto) e remove projetos; remover só desfaz as associações, e o índice fica; Admin › Repositórios, com o inventário da organização e a situação no índice numa tabela só (SPEC-030); Admin › Painel, com as consultas por dia, projeto e classe recuperada, as respostas avaliadas, a taxa de votos positivos e quantas têm comentário, e as consultas sem resposta, sem o texto da pergunta nem o do comentário) |
| `cli/` | `worker.py` (`rag-worker executar` consome `jobs`; `rag-worker ingerir` roda direto e imprime o progresso no stderr, e `--estimar` só conta o custo; `rag-worker reindexar` refaz da camada bruta todos os repositórios, menos os pausados, e todos os documentos, pelo `ReindexarTudo`, depois de trocar o embedder); `avaliacao.py` (`rag-avaliacao validar`, `rodar [--estimar]`, `julgar [--estimar]`, `relatorio` e `uso`, SPEC-057), que só lê o índice |

As convenções da interface (tipos de tela, disposição, onde cada funcionalidade fica, vocabulário, ícones, estados vazios, mensagens e confirmação) estão em [`interface.md`](interface.md), e as peças que se repetem, em `app/components/` (SPEC-030); as linhas e os rótulos de tabela ficam em `app/formatters/`, sem Streamlit, junto das funções de texto que só eles usam, como a duração e a faixa de data (SPEC-034).

Os contratos do import-linter ficam em `pyproject.toml`, e o CI os confere em todo PR. Na Fase 1 da SPEC-034, entram a ordem dos contextos do domínio e a ausência de ciclos entre módulos irmãos; na Fase 4, a ordem dos contextos da aplicação (`chat` acima, os demais independentes) e o veto ao modo simples dentro do multiagente, salvo no `fluxo`, que cai nele. Desde a Fase 0, também conferem a independência entre adaptadores, os imports de adaptadores concretos apenas pela composição e a ausência de imports diretos de portas na interface e nas CLIs. As guardas estáticas e as exceções temporárias ficam em `tests/arquitetura/`; o retrato e as regras estão em [`revisao-2026.md`](revisao-2026.md). Um deles impede o app e as CLIs de importar `aplicacao.ingestao`: o trabalho longo e a escrita no índice só rodam no worker. Outro impede o app e as CLIs de importar `aplicacao.resposta`: a interface pergunta por `Perguntar`, que confere a permissão do projeto antes dele, e o campo `responder` dos serviços fica para a CLI de avaliação (ADR-0016, SPEC-022). O `pypdf` só aparece no adaptador de documentos, e o `torch`, o `transformers` e o `sentence_transformers` só no adaptador `embedder_local.py` (ADR-0023). Outro contrato impede o núcleo, a interface e as CLIs de importar frameworks de agentes e SDKs de LLM (`langgraph`, `langchain`, `llama_index`, `haystack`, `crewai`, `semantic_router`, `openai`, `groq`; ADR-0025). Na SPEC-057, entram dois: a avaliação (`aplicacao.avaliacao` e `composicao.servicos_avaliacao`) não importa a ingestão nem a montagem do worker, nem indiretamente (RF19); e o `ragas`, o `instructor` e o `langchain` só aparecem no adaptador do juiz (`adaptadores/ragas.py`; ADR-0004, ADR-0035).

## Contextos

O domínio e a aplicação têm os mesmos seis contextos como pastas (R16). O contexto diz que capacidade do sistema o módulo atende; a camada diz o papel dele na arquitetura.

| Contexto | Responsabilidade | No domínio | Na aplicação |
| --- | --- | --- | --- |
| `ingestao/` | Do repositório e do documento ao índice: captura, ativos, chunks, inventário, autoria e documentos. Só o worker executa (RF02). | Entidades | `Ingerir`, camada prata (`ativos/`), chunking, seleção, execução, remoção, reindexação |
| `resposta/` | Da pergunta à resposta registrada: trechos, resposta, consulta, agentes, ramos e diagramas. | Entidades | `Responder`, modo simples, multiagente (`multiagente/`, com `prompts/`), prompt, chamadas |
| `chat/` | A conversa do usuário: conversas, mensagens, feedback e a conversa compartilhada por link (RF20, ADR-0034). | Entidades | `Perguntar`, o feedback e o compartilhamento |
| `gestao/` | O que o admin opera: projetos, jobs, progresso, situação, estado, sincronização e painel. | Entidades | Repositórios, projetos, inventário, jobs, sincronização, documentos (`documentos/`) e painel |
| `contas/` | Usuários, papéis, entrada e consentimento. | Entidades | `Entrar`, usuários |
| `perfil/` | Parâmetros e mapa de modelos da configuração versionada. | Entidades | Perfil versionado e mapa de modelos |

A ordem entre eles é conferida por contrato do import-linter (R16). Cada contexto pode importar o que está abaixo dele:

```mermaid
flowchart LR
    subgraph dom[dominio/]
        direction TB
        d_g[gestao] --> d_m[chat · perfil · contas]
        d_m --> d_r[resposta]
        d_r --> d_i[ingestao]
        d_i --> d_t[taxonomia.py]
    end
    subgraph apl[aplicacao/]
        direction TB
        a_c[chat] --> a_m[resposta · ingestao · gestao · contas · perfil]
        a_t[acesso.py · segredos.py<br/>transversais]
    end
    apl --> dom
```

No domínio, `chat`, `perfil` e `contas` são independentes entre si; na aplicação, só o `chat` importa dos demais, que são independentes entre si. Uma importação que contrarie a figura quebra o `lint-imports`. A figura completa de pacotes, com as camadas, é esta:

```mermaid
flowchart TB
    subgraph entradas[Entradas]
        app["app/<br/>app_pages · components · formatters · utils · login"]
        cli["cli/<br/>worker"]
    end
    comp["composicao/<br/>settings · login · factories · servicos_app · servicos_worker"]
    adp["adaptadores/<br/>sqlite · github · documentos · sistema · chroma · gemini · openai_compativel · embedder_local · provedores · git"]
    apl["aplicacao/<br/>ingestao · resposta · chat · gestao · contas · perfil"]
    por["portas/<br/>coleta · indice · geracao · catalogo · perfis · agenda · fila · conversas · usuarios · documentos · relogio"]
    dom["dominio/<br/>ingestao · resposta · chat · gestao · contas · perfil · taxonomia"]

    app --> comp
    cli --> comp
    app --> apl
    comp --> adp
    comp --> apl
    adp --> por
    apl --> por
    por --> dom
    apl --> dom
    adp --> dom
```

As setas são importações permitidas (R1). Os nomes seguem o vocabulário de padrões de projeto: `dominio` (domain), `portas` (ports), `aplicacao` (application), `adaptadores` (adapters, a infraestrutura), `composicao` (composition root) e `app` (a view, com `components/` e `formatters/`).

Na gestão, `progresso.py` contém `EtapaIngestao` e `ProgressoIngestao`;
`jobs.py` contém o `Job` que guarda esse progresso; `situacao.py` contém
`JobEmExecucao` e `SituacaoDaIngestao`, que leem os jobs para o painel.
A direção é `situacao` → `jobs` → `progresso`, sem retorno. O módulo
`situacao.py` foi aprovado pelo humano na tarefa 3 para evitar o ciclo que
surgiria se os dois tipos do painel ficassem junto do progresso.
`estado.py` lê o último job do repositório. Projetos ficam em `projetos.py`.
No perfil, `parametros.py` depende do mapa de cadeias em `modelos.py`.

## Documentos enviados

O admin envia documentos em Admin › Projetos (RF04, SPEC-016).

Os casos de uso do app ficam em `aplicacao/gestao/documentos/` (`formato`, `regras`, `envio`, `edicao` e `leitura`); a indexação e a remoção, do worker, em `aplicacao/ingestao/indexacao_documentos.py`.

| Passo | Quem | O quê |
| --- | --- | --- |
| Envio | App (`EnviarDocumento`) | Vários arquivos por envio, com uma descrição opcional (até 500 caracteres, mascarada). Confere o papel, a classe (A2 ou A4, ADR-0022), o formato pela extensão e pela assinatura e o limite de 20 MB. Pelo hash do conteúdo, o mesmo arquivo só ganha um vínculo novo. Um arquivo novo vai para `bruto/documentos/<hash>.<ext>`, entra em `documentos` e gera um job `documento` |
| Indexação | Worker (`IndexarDocumento`) | Extrai as partes (`ExtratorDocumentos`: página do PDF com o `pypdf`, seção do DOCX e do Markdown), recusa o documento sem texto, mascara os segredos, grava as partes mascaradas em `<hash>.partes.json`, faz os chunks com o nome, a parte e a descrição no início e a versão no metadado, embedda e troca só os chunks do documento na collection `documentos__<embedder>__<chunking>` |
| Busca | `Perguntar` e `responder` | Os documentos indexados do projeto da conversa entram no escopo; a busca na collection de documentos filtra pelo `documento_id`, e os documentos contam como uma origem a mais no limite por origem |
| Citação | Página `documento` (oculta) | O link `documento?id=N&parte=P` mostra o texto mascarado da parte; só o admin baixa o original, que não passa pelo filtro |

| Gestão | App (Admin › Documentos) | Edita a descrição (reindexa), envia versão nova (`EnviarVersao`: id, nome, classe e vínculos ficam; a versão sobe, e o original anterior fica no disco, em `documentos_versoes`), troca os projetos e pede a remoção |
| Remoção | Worker (`RemoverDocumento`, job `remocao_documento`) | Tira os chunks da collection, apaga do disco o original de todas as versões e as partes e remove o documento, as versões e os vínculos do catálogo |

Desvincular um documento de todos os projetos o tira da busca; o índice e o original ficam. Remover o tira de tudo: diferente do repositório, a camada bruta do documento também sai.

## Gestão dos repositórios

A página Admin › Repositórios mostra o estado de cada repositório e enfileira as ações (RF02, SPEC-005).

Os casos de uso ficam em `aplicacao/gestao/repositorios.py` e `jobs.py`; quem executa a ação é o worker (`aplicacao/ingestao/`).

| Ação | Como roda |
| --- | --- |
| Sincronizar | Job `ingestao` com `reprocessar` falso: busca o remoto e compara os chunks montados com os da collection (`Chunk.id` e texto); só o texto novo ou mudado vai ao embedding, o metadado mudado é regravado com o vetor que já existia, e o id que sumiu (arquivo removido ou renomeado, ramo que saiu do conjunto) é apagado. Sem mudança, o índice nem é tocado. O resultado do job traz o SHA anterior e as contagens (SPEC-015) |
| Reindexar | Job `ingestao` com `reprocessar` verdadeiro: refaz o índice só a partir da camada bruta |
| Sincronizar todos | Admin › Sincronização: "Sincronizar agora" grava um job por repositório indexado, e a agenda (desligada, a cada 1, 6 ou 12 horas, diária ou semanal, contada da última execução) o faz com `solicitado_por` igual a `agenda`; o `rag-worker executar` confere a agenda a cada volta. Pausado ou com job ativo fica de fora |
| Pausar e retomar | Só a marca `pausado` no SQLite. O pedido de sincronizar ou reindexar é recusado, e o worker falha o job que já estava na fila |
| Remover | Job `remocao`: o worker tira o repositório do catálogo e dos projetos e apaga a collection; a camada bruta fica |

Cada repositório tem no máximo um job pendente ou em execução, para que remover não corra com uma ingestão.

### Progresso da ingestão

O `Ingerir` avisa o progresso por um callback, sem conhecer a fila (SPEC-029). O worker grava o aviso em `jobs.progresso`, e o `rag-worker ingerir` o imprime no stderr.

| Etapa | Contadores |
| --- | --- |
| Issues e PRs, ramos | — |
| Commits e autores, ativos e chunks | ramos lidos |
| Embedding | ramos e textos embeddados sobre o total, a cada lote de 100 |
| Gravando no índice | todos os textos embeddados |

O progresso leva só etapa, contagens e hora, nunca texto (RF18). A fila só o grava enquanto o job está em execução, e o erro não o apaga: o admin vê até onde o job foi e por que parou (RNF02). A página mostra a coluna "Progresso" e, para o job em execução, uma barra com a hora da última atualização, no fragment que se atualiza a cada 5 s. Um teste confere que só a execução do worker chama `registrar_progresso`.

## Fluxo de uma pergunta

O núcleo do artefato é o RAG agêntico (`MODO_MULTIAGENTE=on`, o padrão), descrito na seção seguinte. O modo simples é a queda dele: responde quando o plano do orquestrador é inválido ou todos os especialistas falham, e quando a flag está desligada. Não entra em nenhuma configuração da avaliação (roadmap de 2026-10-30, segundo). Os passos abaixo descrevem o modo simples, que o agêntico reaproveita (escopo, reescrita, busca e regras fixas): cada pergunta passa por no máximo duas chamadas ao LLM e uma busca no escopo da conversa, e termina registrada no log.

1. O app recebe a pergunta, e o caso de uso `Perguntar` confere que o projeto da conversa segue permitido ao usuário (ADR-0016) e monta o escopo da conversa: os repositórios fixados nela que seguem no projeto e no índice (B3). O `responder` recebe o escopo resolvido e não confere a permissão, para a avaliação seguir o mesmo caminho (RF19).
2. Com histórico, a primeira chamada ao LLM reescreve a pergunta como autônoma, com temperatura 0. Sem histórico, como na avaliação, não há reescrita.
3. O núcleo gera o embedding da pergunta e busca o top-k em cada collection do escopo. Se a pergunta, ou a reescrita, nomeia um ramo do catálogo do escopo (`dominio/resposta/ramos.py`: o nome sem caixa, com ou sem `origin/`, e, para nome simples como `dev`, com uma pista antes, como "na dev" ou "ramo dev"), a busca de código, documentação, commits e PRs fica nos chunks que trazem esse ramo em `ramos` (`IndiceVetorial.buscar(..., ramo=)`); issue, autoria, linha do tempo, mapa e documento passam, e o PR de bruto antigo, sem ramo, sai (SPEC-043). Com o filtro, o nome do ramo sai do texto que vai ao embedding, para não puxar arquivos de nome parecido, como `.devcontainer`. O arquivo achado cita o ramo pedido, na ponta dele, e o mapa, que é do ramo padrão, sai quando o ramo pedido não é o padrão (SPEC-044). Sem ramo nomeado, a busca roda primeiro sem os arquivos que só estão em ramos em andamento (`em_andamento=False`); eles entram numa segunda busca, com o mesmo vetor, só quando a primeira não traz nenhum arquivo abaixo do limiar (`recuperacao.buscar_nos_repositorios`, nos dois modos, ADR-0027, SPEC-043).
4. Os resultados abaixo do limiar são juntados: um por caminho e intervalo de linhas (a versão mais próxima entre os ramos) e, com mais de uma origem, no máximo metade do k, arredondada para cima, por origem. A origem é o repositório; os documentos do projeto, buscados na collection de documentos com o filtro, contam como uma origem só (SPEC-016). Sem nenhum resultado, o sistema se abstém sem chamar a resposta (RF14, origem `limiar`). A sugestão de quem trabalhou na área chega com a SPEC-008.
5. Segunda chamada ao LLM: gera a resposta a partir do contexto, citando as fontes (RF12). No contexto, as posições ocupadas pelos trechos A3 recebem esses trechos em ordem de data, e uma regra fixa das `INSTRUCOES` pede resumo cronológico nas perguntas de histórico; o registro da consulta fica na ordem da busca (SPEC-025). Se a pergunta de busca é de estrutura ou fluxo, o conteúdo leva uma nota que pede um diagrama mermaid; as instruções não mudam (RF07, SPEC-019). As citações só são lidas fora dos blocos mermaid. Se os trechos não respondem, o modelo abre com o marcador `SEM_EVIDENCIA`, e o núcleo troca a resposta pela abstenção, sem fontes (RF14, origem `modelo`).
6. Com um ramo nomeado, o núcleo monta um aviso, sem chamar o LLM (`aplicacao/resposta/ramos.py`, SPEC-044): na abstenção, uma busca sem o filtro diz em que ramos o conteúdo aparece, ou que o ramo existe e não o tem; o ramo que nenhum repositório do escopo tem abre a resposta com os ramos de cada um, e a busca segue sem filtro; o ramo que existe e ficou fora do índice abre a resposta com esse aviso (`fora_do_indice`, SPEC-043). A resposta que cita arquivo de ramo em andamento termina com uma nota fixa que nomeia esses ramos, e o rótulo da fonte diz "(ramo X, em andamento)" (RF12, SPEC-043). A abstenção continua no registro. Cada fonte leva os autores do chunk, pelo handle do GitHub. Na abstenção, a resposta acrescenta "Quem trabalhou na área", com até 3 handles dos trechos mais próximos, sem chamar o LLM (RF13, RF14). A consulta fica registrada com ativos, autores, classes, versão do perfil, latência e tokens (RF16).
7. O app renderiza o markdown. O diagrama mermaid que passa na conferência do domínio (`dominio/resposta/diagramas.py`) aparece com `st.mermaid_chart`; o que não passa aparece como código, com uma legenda (RF07).
8. A resposta traz o id da linha de `consultas`, que também fica na mensagem. O usuário vota com o polegar e, depois do voto, pode comentar; o voto fica ligado àquela consulta (RF17).

## Modo multiagente

Com `MODO_MULTIAGENTE=on` (o padrão na branch do spin-off, SPEC-039, ADR-0025 e ADR-0026, Propostos), o `responder` delega a resposta à `EstrategiaMultiagente` (`aplicacao/resposta/multiagente/`); com `off`, à `EstrategiaSimples` (`aplicacao/resposta/simples.py`), o fluxo acima. Escopo, perfil, reescrita, sugestão de autores e registro ficam no `Responder` nos dois modos. A CLI de avaliação monta o `Responder` sempre no modo multiagente, sem fallback, e pede por `rastrear` a variante da configuração (a completa; a Base, sem índice e com o primário do compositor; ou a sem raciocínio, sem o especialista do porquê, a classe A3 e a linha do tempo) e a origem `avaliacao`, que tira a consulta do painel (RF19, SPEC-057).

```mermaid
flowchart TB
    p["Pergunta (dado)"] --> o["Orquestrador (leve, JSON)"]
    o -- "sem plano" --> s["Modo simples"]
    o --> f["Ferramentas no núcleo: busca por classe, mapa, linha do tempo"]
    f -- "sem evidência" --> g["Compositor sem evidência: não achou, ensina com [geral]"]
    f --> e["Especialistas em paralelo (médio): código, documentação, porquê, autoria"]
    e --> c["Compositor (forte): [n] e [geral], estilo didático"]
    c --> v["Verificador (médio, JSON)"]
    v -- "dúvida, uma vez" --> r["Especialista revalida com busca dirigida"]
    v --> fim["Fontes renumeradas contra o que os agentes leram (RF12)"]
    r --> fim
```

| Peça | Módulo | O que faz |
| --- | --- | --- |
| Domínio | `dominio/resposta/agentes/` | Papéis, especialidades (papel → tipos de fonte), esforço por papel, `Plano` e `Veredito` com leitura tolerante do JSON, `Etapa`, `ModoResposta`, `Estilo` e a contagem das marcas `[geral]` |
| Chamadas | `aplicacao/resposta/chamadas.py` | Cada chamada ao LLM vira uma etapa (papel, esforço, modelo, situação, tokens, latência); com teto, a vaga é reservada sob trava, também entre threads. Com uma cadeia, `ProvedorIndisponivel` passa ao próximo modelo, e a tentativa que caiu fica como etapa `sobrecarga`, com vaga no teto; sem fallback (modo avaliação), só o primeiro responde e a sobrecarga propaga (SPEC-042, ADR-0028) |
| Ferramentas | `multiagente/ferramentas.py` | Busca por classe com `IndiceVetorial.buscar(..., tipos=...)`, k vagas por especialista; mapa e linha do tempo inteiros por `por_tipo`, como contexto, fora da evidência; numeração global sem repetir chunk (`Fontes`) |
| Papéis | `orquestrador.py`, `especialistas.py`, `compositor.py`, `verificador.py`, `prompts/` (um módulo por papel) | O plano escolhe agentes, subperguntas, `mapa`, `historico` e `risco`, sem repositório; especialistas em paralelo com `concurrent.futures`; compositor com as partes prontas como saída quando o teto acaba; verificador com uma revalidação |
| Modelos | `dominio.MapaModelos`, `portas.ProvedoresGeracao`, `portas.CadeiaModelos`, `aplicacao/perfil/modelos.py`, `adaptadores/provedores.py`, `adaptadores/openai_compativel.py` | O mapa papel → cadeia `provedor:modelo` (`gemini:`, `groq:` ou `ollama:`, na ordem de tentativa) fica na versão do perfil (migração 021) e é editado em Admin › Modelos; o `responder` lê a versão uma vez por pergunta e monta a `CadeiaModelos` de cada papel pelos `ProvedoresConfigurados`; o papel sem cadeia usa o modelo do perfil, na Gemini. Os `RAG_MODELO_*` do `.env` só semeiam a primeira versão com mapa (SPEC-026). Os dois adaptadores de geração levantam `ProvedorIndisponivel` no 429, no 5xx depois das repetições e na cota diária. O `GeradorOpenAICompativel` usa só `urllib`, com modo JSON (SPEC-042, ADR-0028) |

A política de resposta (SPEC-017, RF10) é um texto do perfil versionado, anexado depois das regras fixas só nas instruções de quem escreve a resposta final: a `EstrategiaSimples` e, no multiagente, o compositor e o compositor sem evidência; o orquestrador, os especialistas, o verificador e a reescrita não a recebem, e o teto de 9 chamadas não muda. Uma moldura fixa (`MOLDURA_POLITICA`) diz que a política vem do admin, que as regras fixas prevalecem e que a pergunta sobre algo proibido recebe só a linha `FORA_DA_POLITICA` e uma frase. O núcleo troca essa saída pela abstenção com origem `politica`, sem fontes e sem a sugestão de autores, e no multiagente dispensa o verificador. Sem política, as instruções e os hashes do registro são os de antes; com ela, o hash inclui a moldura, e o texto é identificado pela versão do perfil, que a consulta já grava.

Os modelos de cada etapa, com a configuração em uso, estão em [`modelos.md`](modelos.md). O papel de cada agente, a divisão por classe, o motivo das escolhas finas e o caminho de uma pergunta estão em [`rag-agentico.md`](rag-agentico.md).

Teto de 9 chamadas: reescrita, orquestrador, quatro especialistas, compositor, verificador e uma revalidação. Típico sem histórico: 5. Sem evidência: 2 (orquestrador e compositor). O plano inválido e a falha de todos os especialistas levam ao modo simples (`simples-por-falha`); a falha de um especialista tira só a parte dele; a falha do verificador entrega a resposta como `nao-verificada`. No chat, `[geral]` aparece como o selo "conhecimento geral", e as citações `[n]` seguem como links.

### Modo desenvolvedor

O admin acompanha cada passo de uma pergunta, nos dois modos. A porta `Observador` (`portas`) recebe um `EventoDepuracao` (`dominio/resposta/depuracao.py`) por passo: cada chamada ao LLM, avisada por `Chamadas` com as instruções, a entrada, a saída e a `Etapa`; cada busca, com os trechos (busca por classe, mapa, linha do tempo e revalidação); as decisões do fluxo (plano, modo simples por falha, sem evidência e veredito); e o fim, com o modo, as chamadas, o veredito, a latência e o desfecho. Entrada, saída, detalhe e erro saem com os segredos mascarados (RF18). O `Perguntar` só aceita o observador de admin (`exigir_admin`, RF11). A falha do observador é engolida, e a resposta e o registro são os mesmos com e sem ele. O rastro não vai para o banco: a interface o guarda na sessão (`app/depurador.py`). A pergunta roda numa thread e o observador da interface só enfileira, porque os especialistas o chamam de threads sem o contexto do Streamlit; o script desenha cada evento conforme sai da fila.

## Camadas de dados

O registro completo de cada armazenamento (onde fica, formato, quem escreve e lê, para quê, se pode ser refeito, dados sensíveis, o chunk com cada metadado e o ciclo de vida) está em [`dados.md`](dados.md). Aqui fica o resumo e o detalhe dos ativos da camada prata.

| Camada | Onde | Conteúdo |
| --- | --- | --- |
| Bruta | Disco (`dados/bruto/<owner>/` e `dados/bruto/documentos/`) | Clones sem cópia de trabalho, `<nome>.discussoes.json` (issues e PRs como vieram do GitHub), `<nome>.autores.json` (login por SHA, sem e-mail) e os documentos enviados pelo hash, com as partes mascaradas. Reprocessar lê só daqui ([`dados.md`](dados.md#camada-bruta)) |
| Prata | Memória do worker | `Ativo`s: versões de arquivo dos ramos do índice (uma por par caminho e blob; ADR-0027: o principal, `main` e `master`, a integração, `dev`, `develop` e `development`, e os 5 ramos em andamento de commit mais recente, escolhidos no núcleo por `classificar_ramos` e `ingerir.selecionar_ramos`), issues, PRs e commits, cada um com classe (RF15), texto com segredos mascarados (RF18) e os autores pelo handle; mais os ativos A5 de autoria, um do repositório e um por diretório de até 2 níveis (RF13), e o mapa do repositório (A1, SPEC-038): a árvore do ramo padrão (`Captura.arvore`, binários incluídos) até 3 níveis, com no máximo 35 pastas, 12 arquivos-chave e 8 extensões, sem data no texto e com link para a árvore no SHA; e a linha do tempo (A3, SPEC-025): por mês com atividade, a contagem de commits de todos os ramos, os PRs integrados e as issues abertas e fechadas, com os títulos mascarados, cortados em 80 caracteres e no máximo 5 por mês e categoria, montada só por regras, em ativos por período consecutivo que cabem num chunk (até 55 linhas e 3.500 caracteres), com o caminho `linha-do-tempo/<início>/<fim>` e link para a página de commits do período no SHA do ramo padrão. Issue, PR, commit e linha do tempo levam a `data` (`AAAA-MM-DD`), que vai ao metadado do Chroma e à fonte guardada em `mensagens` |
| Índice | ChromaDB | Chunks com o embedding do modelo configurado, uma collection por repositório e uma de documentos, com a revisão dos pesos no nome; o ramo é metadado e a collection perde o que só estava em ramos que saíram (expurgo, ADR-0027). Metadados e regra de nome em [`dados.md`](dados.md#índice-chromadb) |
| Operacional | SQLite | Projetos, repositórios e ramos, inventário, usuários, perfis versionados, `jobs`, agenda, documentos e versões, conversas e mensagens, `compartilhamentos` (links de conversa, só com o hash do token), `consultas` e `consultas_etapas`, `feedback`. Uma linha por tabela, com quem escreve e o dado sensível, em [`dados.md`](dados.md#banco-operacional-sqlite) |

## Regras de arquitetura

Estas regras valem para todo código novo. Quebrar uma delas exige um ADR.

- A interface e as CLIs só chamam casos de uso; SDK externo só aparece nos adaptadores (RNF01).
- Nenhum modelo nem provedor de embedding ou de geração fica acoplado à aplicação: o núcleo só usa as portas `Embedder` e `Gerador`, um provedor novo é um adaptador, e o modelo vem da configuração. O embedder vem de `RAG_EMBEDDER` (`embeddinggemma`, o padrão, `harrier` ou `gemini`), com o id e a revisão dos pesos só na composição (SPEC-032). A geração tem Gemini, Groq e Ollama, e o admin troca o modelo de cada papel numa versão nova do perfil (SPEC-026); falta a troca do embedder pelo admin, na SPEC-027 (ADR-0021, aceito).
- Só o worker escreve no Chroma; o app e a CLI de avaliação só leem. No modo multiagente, as ferramentas dos agentes também só leem, e nenhum agente escolhe o repositório (ADR-0025).
- A interface enfileira pedidos na tabela `jobs`, e o worker executa (RF02).
- A CLI de avaliação chama o mesmo `responder`, com histórico vazio e índice congelado (RF19).
- A composição (`composicao/`) liga cada adaptador à sua porta, e só o `composicao/settings.py` lê o `.env`; os segredos não saem dali (RNF05).
- O papel do usuário é conferido no núcleo, em cada caso de uso de admin, e não só na navegação (RF11).
- A permissão do projeto é conferida no núcleo, antes do `responder`, em cada caso de uso que abre um projeto ao usuário: conversas, conversa compartilhada e documentos (ADR-0016). Só o dono gera e revoga o link de uma conversa; quem o abre passa pela permissão do projeto a cada abertura, e nada liga quem recebe a quem compartilhou (ADR-0034, Proposto).
- A entrada é conferida no núcleo a cada execução do app, não guardada na sessão: desativar uma conta vale na próxima interação (SPEC-014).

### Regras de projeto (SPEC-034)

Valem para todo código novo e são conferidas por contratos do import-linter e por `tests/arquitetura/` ([ADR-0032](../adr/0032-contextos-e-regras-de-projeto.md), Proposto). A medida, as exceções e a decisão de cada ponto estão em [`revisao-2026.md`](revisao-2026.md).

| # | Regra | Conferida por |
| --- | --- | --- |
| R1 | Dependências apontam para o núcleo: `app` e `cli` → `composicao` → `adaptadores` → `aplicacao` → `portas` → `dominio` (ADR-0005) | Contrato de camadas |
| R2 | A composição é o único ponto que conhece adaptador concreto, e só `composicao/settings.py` lê `.env` | Contrato `protected`; `test_segredos.py` |
| R3 | Adaptadores não se importam entre si | Contrato `independence` |
| R4 | Interface e CLIs importam só a aplicação (menos `ingestao` e `resposta`), o domínio e a composição | Contratos `forbidden` |
| R5 | Sem ciclo entre módulos irmãos, nem disfarçado por `TYPE_CHECKING` no núcleo | Contrato `acyclic_siblings`; `tests/arquitetura/` |
| R6 | Um módulo, uma responsabilidade, que cabe numa frase do README da pasta | R12; revisão |
| R7 | Módulo com alvo de 300 linhas e teto de 400; classe com teto de 200; função ou método com alvo de 40 e teto de 60 | `tests/arquitetura/`, com catraca |
| R8 | Símbolo com `_` não sai do módulo; o compartilhado é público | `tests/arquitetura/` |
| R9 | `__init__.py` só tem docstring, imports e `__all__`, e o `__all__` lista o que reexporta | `tests/arquitetura/` |
| R10 | Todo pacote tem `__init__.py` | `tests/arquitetura/` |
| R11 | Portas são `Protocol`s estreitos, por papel; quem usa várias recebe a soma; entidades são `dataclass`; o caso de uso recebe as dependências pelo construtor | Revisão; tipo anotado |
| R12 | Todo pacote tem um `README.md` com uma linha por módulo e subpacote | `tests/arquitetura/` |
| R13 | Mover não muda texto: prompt, `INSTRUCOES`, SQL, GraphQL e mensagens ao usuário mudam de arquivo sem mudar de conteúdo | Testes de hash |
| R14 | Todo módulo começa com uma docstring de uma ou duas frases | `tests/arquitetura/` |
| R15 | Pasta com até cerca de 12 módulos; acima disso, um subcontexto | `tests/arquitetura/` |
| R16 | Contextos com os mesmos nomes no domínio e na aplicação, na ordem da figura acima | Contratos `layers` com `containers`; `tests/arquitetura/` |
| R17 | `utils.py` e `helpers.py` só dentro de um pacote; só com funções genéricas; e só com o que 2 ou mais módulos do pacote usam | `tests/arquitetura/`, com catraca |

Os testes de domínio e de aplicação espelham as pastas dos contextos (`tests/dominio/<contexto>/`, `tests/aplicacao/<contexto>/`), e a pasta `tests/arquitetura/` guarda as guardas e a catraca.
