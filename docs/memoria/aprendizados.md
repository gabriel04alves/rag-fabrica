# Aprendizados

Fatos que custaram tempo para descobrir, ou que custariam se fossem esquecidos. Um por item, datado, com a fonte.

## Ambiente e dependências

- **2026-10-04:** o ChromaDB falha no import com Python 3.14 ([issue 5996](https://github.com/chroma-core/chroma/issues/5996)). Ficar no 3.13.
- **2026-10-04:** o Python 3.15 tem lançamento final remarcado para 2026-10-09 ([python.org](https://www.python.org/downloads/release/python-3150rc3/)).
- **2026-10-04:** o Streamlit 1.59 renderiza mermaid no `st.markdown` e tem `st.mermaid_chart` ([notas](https://github.com/streamlit/docs/pull/1498)).

- **2026-10-18:** no ChromaDB 1.5, a collection precisa de `embedding_function=None` ao criar e ao abrir. Sem isso, o Chroma usa a função padrão, que baixa um modelo ONNX. O espaço cosseno e os parâmetros HNSW vão em `configuration={"hnsw": {...}}`, não mais em `metadata`. Com `embedding_function=None`, ler `collection.configuration` emite um `DeprecationWarning` ("legacy embedding function config"), que é inofensivo.
- **2026-10-18:** o ChromaDB 1.5.9 aceita lista de strings como valor de metadado e filtra com `where={"campo": {"$contains": "valor"}}`, mas recusa lista vazia (`ValueError: Expected metadata list value ... to be non-empty`). Omita a chave quando a lista está vazia (SPEC-024).
- **2026-10-18:** o ChromaDB exige nome de collection com 3 a 512 caracteres de `[a-zA-Z0-9._-]`, começando e terminando em letra ou número.
- **2026-10-18:** o import-linter com `include_external_packages = true` também confere módulos da biblioteca padrão. Um contrato `forbidden` com `sqlite3` pega o import no núcleo.
- **2026-10-18:** o import-linter só confere módulos de pacotes com `__init__.py`. As páginas do `st.navigation` em `app/app_pages/` precisam dele, ou os imports delas escapam dos contratos.
- **2026-10-20:** o `AppTest` do Streamlit 1.59 não tem acessor para gráficos: `st.bar_chart` aparece como `UnknownElement` de tipo `vega_lite_chart`, não `arrow_vega_lite_chart`. Conte-os com `at.get("vega_lite_chart")` (SPEC-013).
- **2026-10-21:** o `AppTest` do Streamlit 1.66 não simula o `st.file_uploader` (aparece só por `at.get("file_uploader")`), e o `st.segmented_control` aparece como `at.get("button_group")`, com as opções em `.proto.options[i].content`. Para testar uma página que lê `st.query_params`, preencha `at.query_params[...]` antes do primeiro `run()`; o `switch_page` mantém os parâmetros (SPEC-016).
- **2026-10-18:** o `AppTest` do Streamlit não simula a seleção de linhas de `st.dataframe(on_select=...)`. Para uma ação que precisa de teste, use um widget de seleção (`st.multiselect`) ao lado da tabela.

- **2026-10-18:** a organização `fabricadesoftware-ifc` recusa fine-grained token com validade acima de 366 dias (403 `FORBIDDEN` na GraphQL), mesmo para dados públicos. No GitHub, mudar a validade é regenerar o token, o que invalida o valor anterior (401 até trocar no `.env`).
- **2026-10-20:** no WSL, com o projeto em `/mnt/c`, dois `uv` ao mesmo tempo (um `uv sync` e um `uv run` do app ou do worker) quebram o `.venv`: um apaga o que o outro instala. Ficou o `python_dateutil-*.dist-info` sem a pasta `dateutil/`, e o app falhou no import do `pandas`; depois, `failed to query metadata of file .venv/bin/rag-worker`. Pare os processos e rode um `uv sync` sozinho. A suíte também fica cerca de 10 vezes mais lenta em `/mnt/c`, o que pode estourar o tempo-limite do `AppTest` (verificação da SPEC-008).
- **2026-10-20:** no WSL, com o projeto em `/mnt/c`, o app demora e roda código antigo. Os imports de `streamlit`, `chromadb` e `google.genai` levam cerca de 15 s com o `.venv` em `/mnt/c` e cerca de 2 s com o venv no disco Linux (`UV_PROJECT_ENVIRONMENT=~/.venvs/rag-fabrica`). O watcher do Streamlit depende de inotify, que não dispara em `/mnt/c` quando o arquivo é editado pelo Windows. Sem esse aviso, o Streamlit não descarrega os módulos importados (`tabelas.py`, `servicos.py`), e eles continuam antigos mesmo depois de um rerun. Use `STREAMLIT_SERVER_FILE_WATCHER_TYPE=poll` só no WSL, ou ponha o clone em `~`. Ctrl+Z não encerra o app: o processo suspenso continua ocupando a porta 8501, o navegador fica esperando por ele, e um novo `streamlit run` sobe na 8502.
- **2026-10-20:** com o Dockerfile fora da raiz (`docker/Dockerfile`, contexto `..`), o BuildKit não lê um `.dockerignore` em `docker/`; lê o `Dockerfile.dockerignore` ao lado do Dockerfile, com os caminhos relativos ao contexto, ou o `.dockerignore` da raiz do contexto. Confira pelo "transferring context" do `docker build --progress=plain`. Como o Dockerfile só copia arquivos escolhidos, um `.env` plantado não aparece na imagem mesmo sem o ignore; o ignore é a segunda barreira e mantém o contexto pequeno (SPEC-009).
- **2026-10-20:** em contêiner, o stdout do Python não é terminal e fica em buffer: o `print` do worker só sai no `docker compose logs` com `PYTHONUNBUFFERED=1` na imagem (SPEC-009).
- **2026-10-20:** no Compose, o bind mount na sintaxe curta (`../.env:/app/.env:ro`) cria uma pasta no host quando o arquivo não existe. A sintaxe longa com `bind: create_host_path: false` faz o `up` falhar com `bind source path does not exist`. O `env_file` também expõe as chaves no `docker inspect` do contêiner; montar o arquivo evita isso (SPEC-009).
- **2026-10-20:** o `st.login` do Streamlit 1.66 precisa do extra `streamlit[auth]` (Authlib) e lê a seção `[auth]` de `st.secrets`. Para não gravar o segredo do OAuth num `secrets.toml`, um lançador `app = st.App("main.py", secrets={...})` entrega a seção em memória; `streamlit run <lançador>.py` detecta o `st.App` e respeita `--server.address`, `--server.port` e as demais opções. O cookie do login vale 30 dias, sem configuração; por isso o núcleo confere `usuarios` a cada rerun (SPEC-014).
- **2026-10-20:** com `st.App`, `"auth" in st.secrets` diz se o app subiu pelo lançador; rodando o `main.py` direto, a seção não existe e o `st.login` falha. O `st.App` fixa o script principal no processo todo: o teste do lançador roda num subprocesso para não afetar os `AppTest` (SPEC-014).
- **2026-10-20:** o `AppTest` não faz o fluxo OAuth. Ponha a leitura do `st.user` numa função de módulo (`sessao.identidade`) e troque-a com `monkeypatch` no teste; o `AppTest` roda o script no mesmo processo e enxerga a troca (SPEC-014).

## Modelos

- **2026-10-04:** o Gemini Embedding 2 só existe como preview na Gemini API ([modelo](https://ai.google.dev/gemini-api/docs/models/gemini-embedding-2-preview)). O `gemini-embedding-001` limita o chunk a 2.048 tokens.
- **2026-10-18:** abaixo das 3.072 dimensões, os vetores do `gemini-embedding-001` não vêm normalizados. Com `output_dimensionality=768`, é preciso renormalizar antes de gravar, ou a distância cosseno e o ranking mudam sem nenhum erro visível ([documentação](https://ai.google.dev/gemini-api/docs/embeddings)).

- **2026-10-18:** no `embed_content` do `gemini-embedding-2`, `contents=["a", "b", "c"]` devolve **um** vetor, porque o modelo é multimodal e junta a lista num conteúdo só; o `gemini-embedding-001` devolvia um por texto. Mande `[types.Content(parts=[types.Part(text=t)]) for t in textos]` e confira a contagem (verificação da SPEC-024).
- **2026-10-18:** o `gemini-embedding-2` ignora o `task_type` sem dar erro: documento e consulta saem com o mesmo vetor. A tarefa vai num prefixo do texto (`task: search result | query: ...` na consulta, `title: none | text: ...` no documento), conforme a [documentação](https://ai.google.dev/gemini-api/docs/embeddings). A 768 dimensões, ele já devolve vetor normalizado (ADR-0020).
- **2026-10-18:** a cota gratuita do `gemini-embedding-001` também tem teto diário: 1.000 textos por dia, por projeto e modelo (`EmbedContentRequestsPerDayPerUserPerProjectPerModel-FreeTier`). Acima dele, o 429 traz um `retryDelay` de horas, e esperar no worker não resolve (verificação da SPEC-024).
- **2026-10-18:** na cota gratuita do `gemini-embedding-001`, cada texto de um `embed_content` em lote conta como uma requisição: o limite é de 100 textos por minuto, não de 100 chamadas. Acima disso vem `429 RESOURCE_EXHAUSTED` com `RetryInfo.retryDelay` de quase um minuto, e uma repetição de poucos segundos não basta (verificação da SPEC-003).

- **2026-10-19:** a cota gratuita de geração do `gemini-3.8-flash` é de 20 chamadas por dia, por projeto e modelo (`GenerateRequestsPerDayPerProjectPerModel-FreeTier`). Acima dela, o 429 traz um `retryDelay` de horas. Com a reescrita, uma pergunta de acompanhamento gasta 2 chamadas: uma verificação com uns 10 passos manuais já esgota o dia (verificação da SPEC-008).

## Processo

- **2026-10-20:** `uv run pytest -q | tail -1 && git commit` faz o commit mesmo com teste falhando: o código de saída da linha é o do `tail`. Use `set -o pipefail` antes, ou rode o pytest sem pipe (SPEC-014, tarefa 2).

- **2026-10-18:** a spec tem `## Verificação` e, dentro do Plano, `### Verificação de cada critério`. Um script que procura `"## Verificação"` casa primeiro com o subtítulo e apaga o fim do Plano e as Tarefas, como aconteceu na SPEC-001 e na SPEC-002. Procure o título com a quebra de linha: `"\n## Verificação\n"`.
