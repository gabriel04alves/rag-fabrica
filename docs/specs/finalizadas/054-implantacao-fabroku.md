# SPEC-054: Implantação no Fabroku: Procfile, variáveis e operação

- **Status:** Concluída (2026-11-04)
- **Tipo:** chore
- **Requisitos:** RNF07, RNF10, RNF05; toca RF02, RF11
- **CBBs (KM):** A4
- **ADRs relacionados:** ADR-0033 (Proposto), ADR-0012, ADR-0009
- **Depende de:** SPEC-014, SPEC-049, `pendência: Configuração do Fabroku pelo admin` (só o passo manual do deploy)
- **Marco:** Complementos, antecipada pelo humano (roadmap de 2026-11-03)
- **Branch:** `chore/054-implantacao-fabroku`
- **PR:** #58

## Objetivo

O app e o worker sobem no Fabroku, a plataforma de deploy da Fábrica (Dokku), a partir da `main`, com a mesma imagem do Compose, os dados em volumes persistentes e o login Google no domínio com HTTPS. O Compose continua sendo o caminho na máquina local.

## Fora do escopo

- Limite de memória (`resource:limit`): a orientação do Fabroku é subir sem e observar. Se o servidor apertar, vira pedido ao admin, não código.
- `Dockerfile` na raiz do repositório: decidido no `/plano` (2026-11-03) esperar o admin apontar `docker/Dockerfile`. Uma cópia na raiz duplicaria o digest, o `.dockerignore` e a fonte da imagem, e o passo manual já depende do admin pelos volumes.
- `app.json` com checagem de saúde do Dokku no deploy: sugestão, abaixo.
- Postgres, Redis ou armazenamento de objetos (trabalhos futuros do roadmap de 2026-11-02).
- A rodada de avaliação no servidor: a SPEC-010 roda na máquina local, com o índice conferido.
- A ingestão dos 46 repositórios no servidor.
- A entrada de bolsistas: o termo validado pelo orientador e os provedores para projeto restrito seguem nas pendências.
- Mudança de código da aplicação: o `settings.py` já lê as variáveis do ambiente.

## Pronto quando

- [x] O `Procfile` na raiz declara `web` (Streamlit na porta `$PORT`, com as mesmas opções do Compose) e `worker` (`rag-worker executar`), e um teste em `tests/test_entrega.py` confere que as opções do `web` e o comando do `worker` são os do `compose.yaml`.
- [x] Na imagem local, sem o `.env` montado e com as chaves só como variáveis do contêiner (como no Fabroku), `docker run` com `PORT` definida e o comando `web` do `Procfile` responde em `/_stcore/health`, e o comando `worker` com `--uma-vez` termina sem erro (passo manual descrito na spec).
- [x] `docs/processo/operacao-servidor.md` tem a seção "Fabroku": variáveis do painel, comandos pedidos ao admin (storage com o dono uid 1000, caminho do Dockerfile, nginx), deploy pela `main` com `fabroku deploy --skip-verify`, o que não roda pelo `fabroku run` e os riscos de RAM.
- [x] O ADR-0033 está no índice dos ADRs, e o `AGENTS.md` (Stack e Comandos) e o `visao-geral.md` citam a implantação no Fabroku.
- [x] Passo manual no Fabroku (depende da pendência "Configuração do Fabroku pelo admin"): deploy concluído, login Google no domínio com HTTPS, uma pergunta com fonte clicável e os dados preservados depois de um redeploy.
- [x] `uv run lint-imports` passa (RNF01).
- [x] Testes passam.

## Plano

Aprovado pelo humano em 2026-11-03, com a configuração do app no Fabroku feita pelo agente.

### Decisões do `/plano`

- **Dockerfile:** fica em `docker/Dockerfile`, e o admin o aponta com `dokku builder-dockerfile:set <app> dockerfile-path docker/Dockerfile`. Sem `Dockerfile` na raiz (Fora do escopo).
- **Sem mudança na imagem nem no código:** o `settings.py` já aceita a falta do `.env` (`dotenv_values` de arquivo ausente devolve vazio) e lê as `CHAVES` do ambiente, inclusive as do login Google (`GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `RAG_COOKIE_SECRET`, `RAG_URL_PUBLICA`). O `HF_HOME=/modelos` e as travas da SPEC-049, que o Compose põe no `environment`, viram variáveis do painel.
- **Configuração pelo agente (pedido do humano no `/plano`):** o agente cria o app e define as variáveis pela CLI `fabroku` e pela API REST do Fabroku (`POST /api/apps/apps/`, `PATCH /api/apps/apps/<id>/env_vars/`, `fabroku deploy`, `/api/logs/app-runtime/`), com o token que o `fabroku login` do humano grava em `~/.fabroku/config.json`. O token nunca é exibido nem gravado no repositório. O MCP do Fabroku (`fabroku mcp`) não entra: só lista, consulta status e logs e faz redeploy, o que a CLI já cobre. A API não monta volumes, não aponta o Dockerfile, não ajusta o nginx e só deixa admin ou membro `is_fabric` escalar processos; o Dokku sobe só o `web` por padrão, então o `ps:scale worker=1` entra no pedido ao admin.
- **Teste novo, sem dependência nova:** o `tests/test_entrega.py` já lê o `compose.yaml` com o PyYAML, que está no lock.

### Partes

| Parte | Arquivos | Serve |
| --- | --- | --- |
| `Procfile` | `Procfile` na raiz: `web: streamlit run src/rag_fabrica/app/servidor.py --server.address=0.0.0.0 --server.port=$PORT --server.headless=true --server.fileWatcherType=none --browser.gatherUsageStats=false` e `worker: rag-worker executar` | RNF07 (mesma imagem e mesmos processos do Compose), RF02 (o worker consome a fila `jobs`) |
| Teste do `Procfile` | `tests/test_entrega.py`: dois processos, `web` com as opções do `app` do Compose, trocando só a porta por `$PORT`, e `worker` igual ao `command` do Compose | RNF07: o `Procfile` e o Compose não divergem em silêncio |
| Conferência local | Passo manual abaixo, com a saída registrada pelo `/verificar` | RNF07, RNF05 (chaves sem o `.env`) |
| Operação | `docs/processo/operacao-servidor.md`, seção "Fabroku": variáveis do painel (as `CHAVES` em uso, `HF_HOME=/modelos`, `RAG_EMBEDDER_THREADS`, `RAG_WORKER_MEMORIA_MAX_MB`, `RAG_URL_PUBLICA` e o `redirect_uri` `https://<domínio>/oauth2callback`); pedidos ao admin (`storage:ensure-directory --chown heroku` e `storage:mount` de `/dados` e `/modelos`, `builder-dockerfile:set`, `ps:scale worker=1`, `nginx:set` de `client-max-body-size` e `proxy-read-timeout`); deploy pela `main` com `fabroku deploy --skip-verify`; o que não roda pelo `fabroku run` (`ingerir`, `reindexar`; a ingestão é pela interface); riscos de RAM (sem limite, pico dobrado no deploy). A seção "HTTPS e endereço público" passa a apontar para ela | RNF10 (HTTPS pelo domínio), RNF05 (desvio: chaves no painel), RF11 (`RAG_ADMINS`) |
| Documentos vivos | `AGENTS.md` (Stack e Comandos), `docs/arquitetura/visao-geral.md` (implantação: Compose local e Fabroku), `docs/testes-manuais/014-acesso-bolsistas.md` se citar o proxy próprio; o ADR-0033 já está no índice | Rastreabilidade do ADR-0033 |
| Passo manual no Fabroku | Depois do admin: deploy, login, pergunta com fonte, redeploy | RNF10, RF12 |

O ADR-0033 continua Proposto: o aceite é do humano. Nenhum contrato do import-linter muda, porque nenhum módulo muda.

**CBB:** a entrega instrumenta o KM A4 só de forma indireta: põe o repositório de conhecimento num endereço que a Fábrica alcança. Não muda o que o artefato instrumenta, e nada daqui entra na avaliação: a rodada (SPEC-010) roda local, no Compose.

### Passo manual local (critério 2)

```sh
docker build -f docker/Dockerfile -t rag-fabrica .
# As chaves como variáveis do contêiner, sem /app/.env, como no Fabroku.
docker run --rm -d --name rf-web --env-file .env -e RAG_DIR_DADOS=/dados -e HF_HOME=/modelos -e PORT=5000 \
  -v rag-fabrica_dados:/dados -v rag-fabrica_modelos:/modelos -p 127.0.0.1:5000:5000 rag-fabrica \
  sh -c "<linha web do Procfile>"
curl -fsS http://127.0.0.1:5000/_stcore/health   # ok
docker run --rm --env-file .env -e RAG_DIR_DADOS=/dados -e HF_HOME=/modelos \
  -v rag-fabrica_dados:/dados -v rag-fabrica_modelos:/modelos rag-fabrica rag-worker executar --uma-vez
```

O `sh -c` simula a expansão de `$PORT`; se o Dokku não expandir no deploy, vale o risco 1.

### Passo manual no Fabroku (critério 5)

1. O humano roda `fabroku login` (abre o navegador). O agente cria o app da `main` e define as variáveis pela API; o primeiro build pode falhar, porque o Dockerfile ainda não está apontado.
2. O admin conclui os pedidos (pendência "Configuração do Fabroku pelo admin"), sobre o app criado.
3. O agente faz o deploy com `fabroku deploy --skip-verify` e lê o status e os logs.
4. O humano cadastra o `redirect_uri` no Google Cloud; login Google em `https://<domínio>`; uma pergunta com fonte clicável.
5. Novo deploy; o catálogo e o índice continuam lá (a mesma pergunta responde, e Admin › Repositórios lista os mesmos repositórios).

### Riscos

1. **`$PORT` no `Procfile` de app com Dockerfile:** se o Dokku não expandir a variável, o Streamlit recebe o texto `$PORT` e não sobe. Saída documentada: fixar `--server.port=5000`, a porta padrão do Dokku para Dockerfile sem `EXPOSE`, ou pedir `ports:set` ao admin.
2. **Dono dos volumes:** a imagem roda como `rag` (uid 1000). Diretório do host com outro dono impede a escrita em `/dados` e `/modelos`; o `--chown heroku` (1000:1000) resolve. Entra na lista do admin.
3. **`Dockerfile.dockerignore` sem BuildKit:** se o Dokku construir sem BuildKit, o arquivo é ignorado. A imagem não muda, porque o `Dockerfile` só copia `pyproject.toml`, `uv.lock`, `README.md` e `src/`, e o `git:sync` não traz `.env` nem `dados/` (estão no `.gitignore`); só o contexto do build fica maior.
4. **RAM:** sem `resource:limit`, os picos de 2,2 GB (app) e 2,9 GB (worker) dobram por alguns segundos no deploy (ADR-0033). Documentado; fora do escopo agir.
5. **Primeiro build sem o Dockerfile apontado:** criado antes do admin, o app cai no buildpack Python e o build deve falhar, ou instalar o PyTorch completo. Aceito: o deploy válido é o seguinte ao admin.
6. **Chaves fora do `.env`:** as variáveis vão para o banco do Fabroku e a configuração do Dokku (desvio do RNF05 previsto no ADR-0033). O agente as lê do `.env` e as envia sem exibi-las.
7. **Admin:** o passo manual pode não acontecer antes do `/verificar`. Nesse caso o critério 5 fica marcado como pendente na Verificação, e a decisão de fechar a entrega sem ele é do humano.

## Tarefas

- [x] 1. `Procfile` na raiz, com `web` e `worker`, e o teste em `tests/test_entrega.py` que o compara com o `compose.yaml`
- [x] 2. Conferência local da imagem com os comandos do `Procfile`, sem o `.env` montado (saída registrada no `/verificar`)
- [x] 3. Seção "Fabroku" em `operacao-servidor.md`, e a seção "HTTPS e endereço público" apontando para ela
- [x] 4. `AGENTS.md` (Stack e Comandos), `visao-geral.md` e o passo manual da SPEC-014, se citar o proxy próprio; a pendência do admin ganha o dono dos volumes
- [x] 5. Criação do app e variáveis no Fabroku pelo agente, pela CLI e pela API, depois do `fabroku login` do humano
- [x] 6. Deploy no Fabroku e passo manual, depois da configuração do admin
- [x] 7. CPU do worker no painel de ingestão, ao lado da RAM, contra as threads e os núcleos (pedido do humano em 2026-11-04)
- [x] 8. Horários da aplicação no fuso de São Paulo, também no servidor em UTC (pedido do humano em 2026-11-04)

## Verificação

Verificado em 2026-11-04, no commit `2005a04`, com a árvore limpa.

| Critério | Como | Resultado |
| --- | --- | --- |
| 1. `Procfile` com `web` e `worker`, e o teste contra o `compose.yaml` | `uv run pytest tests/test_entrega.py -v` | Passou: os três testes do `Procfile` (`declara_so_o_web_e_o_worker`, `web_usa_as_opcoes_do_app_do_compose_com_a_porta_do_dokku`, `worker_e_o_comando_do_worker_do_compose`), 15 passed no arquivo |
| 2. Imagem local sem `.env`, `web` responde e `worker --uma-vez` termina sem erro | Imagem construída no `2005a04`; `docker run` com `--env-file .env` e `PORT=5000`, a linha `web` do `Procfile` por `sh -c`, depois `rag-worker executar --uma-vez` | Passou: `/_stcore/health` devolveu `ok` e `/` devolveu 200; `test -e /app/.env` deu `sem-.env`; o fuso da imagem saiu `-03`; o worker terminou com código 0 |
| 3. Seção "Fabroku" em `operacao-servidor.md` | `grep` na seção: variáveis do painel, pedidos ao admin (`storage:mount`, `builder-dockerfile:set`, `nginx:set`), `fabroku deploy --skip-verify`, "O que não roda pelo `fabroku run`", "Riscos de RAM" | Passou: as cinco partes estão nas linhas 171 a 243 |
| 4. ADR-0033 no índice; `AGENTS.md` e `visao-geral.md` citam o Fabroku | `grep` | Passou: `docs/adr/README.md:57`, `AGENTS.md:61` e `:86`, `visao-geral.md:14` e `:49` |
| 5. Passo manual no Fabroku | Humano, no endereço público | Passou, segundo o humano: login Google com HTTPS, pergunta com fonte clicável e dados preservados depois de um redeploy. O agente não conferiu a escala do worker (a API responde 403 ao papel Aluno); o log do Dokku mostrou `worker (count=0)`, e o humano relatou o worker processando a fila na mesma imagem |
| 6. `uv run lint-imports` | Comando | Passou: `Contracts: 16 kept, 0 broken.` |
| 7. Testes passam | `uv run pytest` | Passou: `1541 passed, 4 deselected, 5 warnings in 84.29s` |

Fora do plano original, as tarefas 7 (CPU do worker no painel) e 8 (horários no fuso de São Paulo) estão cobertas pelos testes da suíte acima. O app 235 segue a branch `chore/054-implantacao-fabroku`; a volta para a `main` é depois do `/release`.

## Revisão acadêmica

Revisada em 2026-11-04, no commit `2d0a0b9`.

- **CBBs (KM):** A4, a plataforma. O artefato inteiro é uma ferramenta de KM, e o endereço público é onde a Fábrica o alcança. Entrega legítima, mas não central: serve só ao A4 e foi antecipada pelo humano, fora do caminho crítico (golden, SPEC-048, 049, 004 e 010). Não muda o que o artefato instrumenta.
- **Objetivo e DSR:** avança a etapa de demonstração do DSR e abre caminho para a avaliação com bolsistas (objetivo 5), que segue condicionada às pendências abaixo. A rodada de avaliação continua no Compose, com o índice congelado (ADR-0033, item 5).
- **Sem ressalva:** o RAG agêntico, a taxonomia e a classe Decisão, o `responder` da avaliação (RF19) e os segredos mascarados não foram tocados.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| 1 e 7. Tarefas 7 (CPU) e 8 (fuso) sem RF ou RNF, e o "Fora do escopo" vedando mudança de código | Aceitar como está: os dois pedidos do humano já estão em "Desvios e notas" | Aceito |
| 6. Sal do pseudônimo e e-mail do `RAG_ADMINS` em claro no log do Fabroku (RNF04) | Registrar como pendência; a primeira consulta já ocorreu com o sal atual | `pendencias.md`, "Sal do pseudônimo no Fabroku" |
| 11. RNF05 diz "chaves só no `.env`", e no Fabroku ficam no painel | Aceitar como está: o ADR-0033 e esta spec declaram o desvio | Aceito, até o aceite do ADR-0033 |
| 7. Bolsistas e repositórios privados com o endereço público no ar | Registrar como pendência: nenhum bolsista nem repositório privado entra até o termo e os provedores | `pendencias.md`, "Bolsistas e repositórios privados no endereço público" |

**Para o texto (Cap. 4):**
- A tabela Compose × Fabroku (`operacao-servidor.md`), com o motivo de manter os dois caminhos.
- O desvio do RNF05, o achado do mascaramento do log como limitação de privacidade, e o pico de RAM sem limite (risco R1 de `capacidade.md`).
- Os números de threads e tempo de ingestão (1 texto por segundo com 4 threads) e a CPU contra as threads como diagnóstico da lentidão.
- A pergunta provável da banca: por que a avaliação roda no Compose e não no ambiente público. A resposta é a reprodutibilidade (máquina conhecida, índice congelado, perfil fixado).
- Limitação: o painel de CPU mostra só o valor ao vivo, e o `resultado` do job não o guarda; as medidas de capacidade do Cap. 5 vêm de `capacidade.md`.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- Origem (roadmap de 2026-11-03): análise do Fabroku a partir da documentação (`llms-full.txt`) e dos repositórios `Fabroku_BackEnd`, `Fabroku_Plugin`, `Fabroku_CLI` e `Fabroku_FrontEnd`. O painel cria o app, define variáveis, dá domínio com Let's Encrypt e faz deploy por `dokku git:sync --build`; não monta volumes nem limita memória. O WebSocket do Streamlit passa pelo nginx do Dokku.
- Conferir no primeiro deploy se o Dokku expande `$PORT` no comando do `Procfile` em app de Dockerfile.
- Sugestão (`/plano`, fora do escopo): um `app.json` com `healthchecks` do Dokku em `/_stcore/health`, para o deploy só trocar o contêiner quando o app novo responder.
- Tarefa 1 (2026-11-03): a [documentação do Dokku](https://dokku.com/docs/processes/process-management/) diz que, em deploy por `git:sync`, o `Procfile` vem da raiz do código-fonte, não do `WORKDIR` da imagem; por isso a imagem não precisa copiá-lo. No agendador `docker-local` com builder que não é o Herokuish, referências como `$PORT` são substituídas antes de o comando ser dividido, o que reduz o risco 1 (ainda a conferir no primeiro deploy). O `Procfile` não tem linhas de comentário: a documentação só garante o comentário no fim da linha.
- Tarefa 2 (2026-11-03, imagem `sha256:f1530ef3…`): com as chaves só como variáveis do contêiner e sem `/app/.env` (`test -e` deu `sem-.env`), a linha `web` do `Procfile` por `sh -c` e `PORT=5000` respondeu `ok` em `/_stcore/health` e 200 em `/`, cerca de 2 s depois da subida. O `rag-worker executar --uma-vez` terminou com código 0: a agenda tinha vencido e enfileirou 2 sincronizações (jobs 20 e 21), que rodaram sobre o volume local sem mudança (`sem_mudancas: True`). O `/verificar` repete e registra a saída.
- Tarefa 3 (2026-11-03): além do plano, a seção "Fabroku" traz `RAG_EMBEDDER_THREADS=2` como ponto de partida (no Dokku a variável vale para os dois processos, e sem limite de CPU o PyTorch usaria todos os núcleos do host), o `proxy:build-config` depois do `nginx:set`, `client-max-body-size 25m` (o envio de documentos vai até 20 MB, e o padrão do nginx é 1 MB), a reindexação pelo admin com `dokku run` e o worker parado, e o backup da pasta de `/dados`.
- Tarefa 4 (2026-11-03): o passo manual da SPEC-014 citava o proxy próprio; ganhou uma nota de atualização que aponta para o Fabroku, e as opções A e B ficaram como registro para o Compose fora do Fabroku. O diagrama do `visao-geral.md` passou a nomear os dois caminhos. A pendência "HTTPS no endereço público" ganhou a nota de que o ADR-0033 propõe a resposta; não foi fechada, porque depende do aceite do ADR e do passo manual. A pendência do admin já tinha o dono dos volumes e o `ps:scale` desde o `/plano`.
- Tarefa 5 (2026-11-03): pela API, com o token da CLI lido sem ser exibido, o agente criou o projeto `rag-fabrica` e o app `rag-fabrica` (id 235, nome Dokku `rag-fabrica`, ramo `main`, domínio `rag-fabrica.class.fabricadesoftware.ifc.edu.br`), com 19 variáveis: as `CHAVES` preenchidas no `.env` local, mais `RAG_DIR_DADOS=/dados`, `HF_HOME=/modelos`, `RAG_LOGIN=google`, `RAG_URL_PUBLICA=https://rag-fabrica.class.fabricadesoftware.ifc.edu.br`, `RAG_EMBEDDER_THREADS=2`, `RAG_WORKER_MEMORIA_MAX_MB=3000` e um `RAG_COOKIE_SECRET` novo, gerado na hora e diferente do local. O repositório privado da conta pessoal funcionou: o Fabroku clonou pelo token do GitHub do humano e criou o webhook de deploy da `main`. O primeiro build falhou como o risco 5 previa, mas por outro motivo: o buildpack Python leu o `.python-version` e o `uv.lock` e instalou tudo, inclusive o `torch==2.14.1+cpu`; caiu porque a `main` ainda não tem o `Procfile` (`cat: /app/Procfile: No such file or directory`, contêiner reiniciado 7 vezes). Status `ERROR`, sem domínio gravado: o Let's Encrypt só roda depois de um deploy que passa.
- Achado da tarefa 5: o log do Fabroku só mascara variáveis cujo nome contém `KEY`, `SECRET`, `TOKEN`, `PASS`, `PWD`, `DSN` ou uma URL de banco ou fila. O `dokku config:set` registrou em claro o `RAG_SAL_PSEUDONIMO`, o `RAG_ADMINS` (um e-mail) e o `GOOGLE_CLIENT_ID`; quem vê os logs do app (os membros do projeto e os admins do Fabroku) vê esses valores. O sal do `.env` local é curto. Ficou em `pendencias.md` ("Sal do pseudônimo no Fabroku"); a decisão é do humano.
- **Desvio temporário do ADR-0033 (decidido pelo humano em 2026-11-03):** para o terreno ficar pronto antes da release, o app 235 passou a seguir a branch `chore/054-implantacao-fabroku` (`PATCH /api/apps/apps/235/`), e o agente disparou `fabroku deploy -a 235 --skip-verify`. Depois da release, o app volta para a `main`: isso entra nas tarefas antes do `/pr`. O deploy passou: `Procfile declares types -> web, worker`, `All checks successful (web.1)`, `Deploying worker (count=0)`; status `RUNNING`, `/_stcore/health` com 200 e `ok`, e certificado do Let's Encrypt válido para `rag-fabrica.class.fabricadesoftware.ifc.edu.br` (emissor YE1, até 2027-02-01). O build ainda foi pelo Herokuish, e a página falha com `PermissionError: [Errno 13] Permission denied: '/dados'`: o buildpack roda sem permissão na raiz, e `/dados` não existe nem está montada. O `builder-dockerfile:set` (imagem com `/dados` do usuário `rag`), o `storage:mount` e o `ps:scale worker=1` do admin resolvem; depois deles, basta um novo deploy.
- **Tarefa 7, fora do escopo original (pedida pelo humano em 2026-11-04):** a ingestão no servidor pareceu lenta, e a RAM sozinha não explica: o gargalo é a CPU, pelas threads do PyTorch (`RAG_EMBEDDER_THREADS=2` no Fabroku). O "Fora do escopo" dizia "mudança de código da aplicação"; o humano pediu para implementar aqui. O worker grava no progresso do job, a cada aviso, o uso de CPU desde o aviso anterior (`os.times` sobre `time.monotonic`, `adaptadores/sistema/cpu.py`), as threads da configuração e os núcleos que o processo enxerga (`os.sched_getaffinity`). O painel mostra "CPU do worker" como "195% de 200%" e, com as threads cheias e núcleos sobrando, sugere subir `RAG_EMBEDDER_THREADS`. Sem dependência nova e sem migração: o progresso é JSON, e os jobs antigos leem `None`. A carga do host (`os.getloadavg`) ficou de fora: no contêiner sem limite, mistura os outros apps do servidor e confunde mais do que ajuda. Sugestão para depois: textos por segundo e o tempo estimado até o fim do embedding.
- **Tarefa 8, fora do escopo original (pedida pelo humano em 2026-11-04):** quase toda a interface já convertia para `FUSO` (`America/Sao_Paulo`, `composicao/servicos_app.py`), mas três pontos usavam o fuso do processo, que no contêiner é UTC: o "atualizado às" do cartão do job e a hora das falhas recentes (`repositorios.py`, `astimezone()` sem argumento) e o "enviada em" do documento (`documentos.py`, que formatava o UTC direto). Os três passaram a usar o `FUSO`, com testes que põem o processo em UTC (fixture `servidor_em_utc`, em `tests/app/conftest.py`). A imagem ganhou `TZ=America/Sao_Paulo`, para os logs; a imagem já tinha o `tzdata`. Enquanto o build no Fabroku for pelo Herokuish, a variável `TZ` também vai no painel: o agente a acrescentou pela API (20 variáveis). O banco continua gravando em UTC.
- Tarefa 6 (2026-11-04): o admin aplicou a configuração. O deploy de `6adfc34` foi o primeiro pelo Dockerfile (os passos da imagem aparecem no log, inclusive o `useradd` e o `mkdir /dados /modelos`), o `PermissionError` em `/dados` sumiu, `All checks successful (web.1)` e status `RUNNING`, com `/_stcore/health` em 200. O humano testou de ponta a ponta no endereço público, com o worker processando a fila na mesma imagem. Discrepância registrada para o `/verificar`: o log de deploy do Dokku mostrou `Deploying worker (count=0)`, e o log de execução lido pela API (só as cerca de 100 últimas linhas) trouxe apenas o `web.1`; a rota de processos responde 403 ao papel Aluno, e o agente não consegue conferir a escala. A troca do ramo do app para a `main` fica para depois do `/release`: antes dele, a `main` não tem o `Procfile`, e o deploy falharia como o primeiro.
- **CI do PR #58 (2026-11-04, depois do `/pr`):** o `test_job_em_execucao_mostra_barra_e_progresso`, anterior à tarefa 8, calculava a hora esperada com `astimezone()` sem argumento, no fuso da máquina. Na máquina do humano (São Paulo) coincidia com a página; no CI, em UTC, esperava 12:00, e a página passou a mostrar 09:00, o certo. O teste passou a fixar 09:00. Só o teste mudou; a suíte passa em `TZ=UTC` e no fuso local (1541 passed).
- **Fim do desvio temporário (2026-11-04, depois da entrega):** no `/merge` do PR #58, o app 235 passou a seguir a `dev`, para não ficar apontando para a branch apagada (decisão do humano). Depois do merge da release v0.6.0 (PR #59, tag no `a7cfc75`), voltou para a `main`, como manda o ADR-0033. O deploy da `main` terminou às 11:06: `All checks successful (web.1)`, status `RUNNING` e `/_stcore/health` com 200. O log do Dokku segue com `worker (count=0)`.
