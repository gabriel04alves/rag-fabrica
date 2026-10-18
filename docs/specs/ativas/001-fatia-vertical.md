# SPEC-001: Fatia vertical: scaffold, um repositório e uma pergunta com citação

- **Status:** Em andamento
- **Tipo:** feat
- **Requisitos:** RF06 (parcial), RF12, RF16 (parcial), RNF01, RNF05, RNF08
- **CBBs:** B2, Suporte
- **ADRs relacionados:** ADR-0001, ADR-0003, ADR-0005, ADR-0007, ADR-0008, ADR-0010, ADR-0011, ADR-0015
- **Depende de:** —
- **Marco:** Fatia vertical (2026-10-18)
- **Branch:** `feat/001-fatia-vertical`
- **PR:** [#3](https://github.com/gabriel04alves/rag-fabrica/pull/3)

## Objetivo

O projeto ganha estrutura de pacotes, lock, fronteiras checadas e CI. Uma pergunta feita no app sobre um repositório ingerido pelo worker volta com resposta que cita ao menos uma fonte clicável e gera uma linha em `consultas`: núcleo, adaptadores e entradas ligados de ponta a ponta.

## Fora do escopo

- Issues, PRs, mensagens de commit e filtro de segredos (SPEC-003).
- Inventário, projetos e fila de `jobs` disparada pela interface (SPEC-002); aqui a ingestão roda por um comando do worker.
- Histórico de conversa, reescrita da pergunta e abstenção (SPEC-007).
- Perfil versionado e campos completos de `consultas` (SPEC-006).
- Autoria (SPEC-008), Docker Compose (SPEC-009) e login (SPEC-014).
- Permissão por projeto (ADR-0016), que depende do login.
- Escolha final do modelo gerador (`pendência: Gerador`): aqui ele vem do `.env`, marcado `PENDENTE:`.

## Pronto quando

- [ ] `uv sync` instala o ambiente em Python 3.13, e Streamlit 1.59 ou superior, ChromaDB, o SDK do Gemini e o import-linter importam num teste (RNF08).
- [ ] `uv run lint-imports` passa, com contratos que proíbem o núcleo de importar Streamlit, Chroma e o SDK do Gemini e a interface de importar adaptadores (RNF01).
- [ ] O CI do GitHub Actions roda `uv run pytest` e `uv run lint-imports` em todo PR para `dev` e `main` e está verde neste PR.
- [ ] Só o módulo de composição lê o `.env`, garantido por teste ou contrato do import-linter (RNF05).
- [ ] Um comando do worker ingere o código e a documentação de um repositório, clonado com git, numa collection própria do Chroma (espaço cosseno), com chunks de até 2.048 tokens (teto conservador em caracteres, conferido em teste) e a classe vinda do `Enum` da taxonomia no domínio (ADR-0015).
- [ ] No app, uma pergunta sobre o repositório ingerido volta com resposta em português e ao menos uma fonte com link permanente do GitHub no SHA ingerido, com intervalo de linhas (RF12; passo manual descrito na Verificação).
- [ ] A pergunta gera uma linha em `consultas`, no SQLite em modo WAL, com a pergunta, os ativos recuperados e a latência (RF16, parcial).
- [ ] O `responder` é testado com portas falsas, sem rede.
- [ ] Testes passam.

## Plano

### Pacotes

Layout `src/rag_fabrica/`, com as dependências apontando para dentro (ADR-0005):

| Pacote | Conteúdo | Serve |
| --- | --- | --- |
| `dominio/` | `ClasseAtivo` (`Enum` do ADR-0015), `Ativo`, `Chunk`, `Trecho` (chunk recuperado com distância), `Fonte` (com `permalink()`), `Resposta`, `Consulta` | RF12, RF15 |
| `portas/` | `Protocol`: `Coletor` (clona e devolve SHA e arquivos), `Embedder`, `IndiceVetorial`, `Gerador`, `Catalogo` (repositórios e consultas), `Relogio` | RNF01 |
| `aplicacao/` | `chunking.py` (janela deslizante por linhas), `selecao.py` (classe e filtro de ruído), `ingerir.py`, `responder.py`, `prompt.py` | RF06, RF12, RF16 |
| `adaptadores/` | `git.py` (clone em disco), `chroma.py`, `gemini.py`, `sqlite/` (conexão WAL, migrações em SQL) | ADR-0003, 0008 a 0011 |
| `composicao.py` | Lê o `.env` com `dotenv_values` (sem tocar em `os.environ`) e monta os casos de uso | RNF05 |
| `app/` | `main.py`: página de chat mínima | RF06 (parcial), RF12 |
| `cli/` | `worker.py`: comando `rag-worker ingerir <owner/repo>` | RF02 (parcial) |

### Ingestão (worker)

1. O `Coletor` clona ou atualiza `owner/repo` em `dados/bruto/<owner>/<repo>` (ADR-0009). Se houver token, ele entra pelo cabeçalho de autenticação do git, nunca na URL gravada.
2. `selecao.py` escolhe os arquivos e dá a classe:
   - `DOCUMENTACAO`: Markdown, rst, txt, README e `docs/`;
   - `CODIGO`: extensões de código numa lista fechada;
   - descarta `node_modules`, ambientes virtuais, `build` e `dist`, lockfiles, minificados, binários, arquivos acima de 200 KB e `.env*`.
   O filtro de segredos por padrão fica na SPEC-003; o descarte de `.env*` é só higiene.
3. O chunking usa janela deslizante de 60 linhas, com 15 de sobreposição e teto de 4.000 caracteres. A janela deslizante está na fronteira de Pareto do estudo citado pela skill. Com cerca de 2 caracteres por token no pior caso, 4.000 caracteres ficam abaixo de 2.048 tokens. Cada chunk guarda as linhas inicial e final para o permalink.
4. O embedding usa `gemini-embedding-001` a 768 dimensões, tipo de tarefa `RETRIEVAL_DOCUMENT`, em lotes, com vetores renormalizados.
5. A collection se chama `repo-<owner>-<repo>__gemini-embedding-001-768__janela-60-15`, em espaço cosseno, com os parâmetros HNSW fixados e registrados no adaptador.
   - Reingerir recria a collection.
   - Metadados: repositório, classe, tipo de fonte, caminho, linhas, SHA e hash do ativo.
6. O `Catalogo` grava ou atualiza o repositório em `repositorios` (nome, URL, SHA, collection, data). O worker imprime as contagens por classe. O registro em `jobs` fica com a SPEC-002 e a SPEC-005.

### Resposta (app)

`responder(pergunta, repositorios)` faz uma só chamada ao LLM: sem histórico ainda, a reescrita não se aplica (regra 1 da skill).

1. Embedding da pergunta com `RETRIEVAL_QUERY`, top-k por collection do escopo (k = 8, constante até o perfil da SPEC-006) e junção por distância.
2. O prompt traz instruções fixas no código: responder em português, usar só o contexto, citar com `[n]` e tratar o contexto como dado. Os trechos vão numerados, entre delimitadores.
3. As fontes da resposta são as `[n]` citadas. Se o modelo não citar nenhuma, a resposta mostra os trechos recuperados como "fontes consultadas", para manter o RF12. Se nada for recuperado, devolve uma resposta fixa, sem chamar o LLM. A abstenção por limiar é da SPEC-007.
4. O núcleo registra em `consultas` a pergunta, o escopo, os ativos recuperados (id, caminho, linhas, classe, distância), o modelo e a latência em ms. Os tokens e a versão do perfil ficam com a SPEC-006.

O permalink é `https://github.com/<owner>/<repo>/blob/<sha>/<caminho>#L<a>-L<b>`.

### SQLite

- Arquivo em `dados/catalogo.db`, com `journal_mode=WAL` e `foreign_keys=ON`.
- As migrações são arquivos `NNN_*.sql` aplicados por `PRAGMA user_version`.
- A migração 001 cria `repositorios` e `consultas`, com o mínimo desta fatia. As SPEC-002 e SPEC-006 estendem as duas.

### Fronteiras (import-linter, em `pyproject.toml`)

1. Camadas: `app | cli` → `composicao` → `adaptadores` → `aplicacao` → `portas` → `dominio`.
2. `dominio`, `portas` e `aplicacao` não importam `streamlit`, `chromadb`, `google.genai`, `sqlite3` nem `dotenv`.
3. `app` e `cli` não importam `adaptadores`.
4. Só `composicao` importa `dotenv`. Um teste confirma que nenhum outro módulo de `src/` usa `os.environ` ou `getenv` (RNF05).
5. `streamlit` só aparece em `app`.

### Dependências

| Pacote | Por quê |
| --- | --- |
| `streamlit>=1.59` | Interface (ADR-0001) |
| `chromadb` | Índice (ADR-0003) |
| `google-genai` | SDK do Gemini, para embeddings e geração (ADR-0010) |
| `python-dotenv` | Lê o `.env` só na composição, sem mexer no ambiente do processo. É pequena e não muda a arquitetura |
| `pytest`, `import-linter` (dev) | Testes e fronteiras (RNF01) |

O RAGAS fica para a SPEC-011. As versões ficam fixadas no `uv.lock`.

### Configuração (`.env.example` versionado, sem valores)

- `GEMINI_API_KEY`.
- `GEMINI_MODELO_GERADOR`, com `PENDENTE:` (`pendência: Gerador`).
- `GITHUB_TOKEN`, somente leitura e opcional para repositório público.
- `RAG_DIR_DADOS`.

### Verificação de cada critério

| Critério | Como |
| --- | --- |
| Ambiente e imports | `uv sync` e `tests/test_ambiente.py` (versão 3.13, imports, `streamlit>=1.59`) |
| Fronteiras | `uv run lint-imports` e um teste que importa um adaptador a partir do domínio e falha |
| CI | `.github/workflows/ci.yml` (setup-uv, `uv sync --locked`, pytest, lint-imports) verde no PR |
| `.env` só na composição | Contrato do `dotenv` e `tests/test_segredos.py` |
| Ingestão | Testes do `ingerir` com portas falsas, adaptadores git e Chroma testados num repositório local em `tmp_path` e um passo manual com um repositório real |
| Pergunta no app | Passo manual: `rag-worker ingerir <repo>`, depois `streamlit run`, pergunta e conferência do link e das linhas |
| `consultas` | Teste do adaptador SQLite (WAL ligado, linha gravada) e o passo manual com `sqlite3` |
| `responder` sem rede | `tests/aplicacao/test_responder.py` com `Embedder`, `IndiceVetorial`, `Gerador` e `Catalogo` falsos |

Os testes que usam a rede (Gemini) levam a marca `integracao` e ficam fora do `pytest` padrão e do CI.

### Rastreio

| Parte | RF ou RNF | CBB | Métrica que alimenta |
| --- | --- | --- | --- |
| Ingestão com classe e collection por repositório | RF15 (classe), RF06 (parcial) | C2, B3 | Base para recall@k e para a ablação sem A3 (o `Enum` já filtra) |
| `responder` com citação | RF12 | B2 | Fidelidade e precisão de contexto (RAGAS), taxa de respostas com fonte |
| `consultas` | RF16 (parcial), RNF09 | C4 | Latência por consulta e uso |
| Fronteiras e CI | RNF01, RNF05, RNF08 | Suporte | Reprodutibilidade (Cap. 4) |

### Riscos

- **Prazo:** o marco é hoje (2026-10-18). Se apertar, a página do Streamlit fica mínima, sem estilo, e o passo manual pode usar um repositório pequeno.
- **Segredos sem filtro:** até a SPEC-003, um repositório com credencial no código as manda para o Gemini e para o índice. Para mitigar, a fatia ingere um repositório escolhido por você, sabidamente limpo.
- **Teto de tokens estimado:** a estimativa por caracteres pode errar em arquivo muito denso. O teto de 4.000 caracteres dá folga de cerca de 2x, e o `gemini-embedding-001` trunca em vez de falhar.
- **API do Chroma:** a configuração de HNSW e de espaço mudou entre versões. Isso fica isolado no adaptador, e a armadilha vai para `aprendizados.md`.
- **Modelo gerador:** vem do `.env` até a pendência fechar. As consultas registram o modelo, então a troca fica rastreável.

## Tarefas

Cada tarefa é um commit, com testes quando é código.

- [x] 1. Scaffold: `pyproject.toml` com uv, Python 3.13, pacotes vazios em `src/rag_fabrica/`, `uv.lock`, `.env.example`, `dados/` no `.gitignore` e `tests/test_ambiente.py`
- [x] 2. Fronteiras e CI: contratos do import-linter, `tests/test_segredos.py` e `.github/workflows/ci.yml`
- [x] 3. Domínio: `ClasseAtivo`, entidades e `Fonte.permalink()`, com testes
- [x] 4. Portas (`Protocol`) e fakes em memória em `tests/fakes.py`
- [x] 5. Seleção de arquivos (classe e ruído) e chunking por janela deslizante, com testes de limites e de linhas
- [x] 6. Caso de uso `ingerir`, testado com fakes
- [x] 7. Adaptadores git e Chroma, com testes locais (repositório git e Chroma em `tmp_path`, sem rede)
- [x] 8. Adaptador Gemini (embeddings normalizados a 768 e geração), com teste marcado `integracao`
- [x] 9. Adaptador SQLite: WAL, migrações, `repositorios` e `consultas`, com testes
- [x] 10. Caso de uso `responder`: prompt, citação `[n]`, fontes e registro em `consultas`, testado com fakes
- [x] 11. Composição e comando `rag-worker ingerir`
- [ ] 12. Página de chat no Streamlit, com teste de fumaça via `AppTest` e composição falsa
- [ ] 13. Documentação: comandos no `AGENTS.md` e no `README.md`, nomes reais dos pacotes em `visao-geral.md` e armadilhas em `aprendizados.md`

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- **Tarefa 7, coletor git:** o clone é completo, e não raso, porque a SPEC-008 lê o `git log`. A lista de arquivos vem de `git ls-files`, então o que está no `.gitignore` nunca entra. O token vai num cabeçalho HTTP por variáveis `GIT_CONFIG_*` do subprocesso, e não na URL. Por isso o adaptador repassa o ambiente do processo ao git com `dict(os.environ)`. Para isso, o `tests/test_segredos.py` passou a proibir a *leitura* de variáveis (`getenv`, `os.environ[...]`, `os.environ.get`) fora da composição, e não qualquer menção a `os.environ`.
- **Tarefa 10, `responder`:**
  - As citações `[n]` do modelo são renumeradas na ordem das fontes citadas, para que o número no texto bata com a lista exibida.
  - Citações fora do intervalo ficam como estão.
  - Entrou o caso de uso `ListarRepositorios` (`aplicacao/catalogo.py`), para o app montar o escopo sem tocar no catálogo (RNF01).
- **Tarefa 11, composição:**
  - Variáveis do processo têm precedência sobre o `.env`, para que o Docker Compose (SPEC-009) possa passá-las. A leitura continua só na composição.
  - O relógio real ficou em `adaptadores/relogio.py`.
