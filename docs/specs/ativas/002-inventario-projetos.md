# SPEC-002: Inventário da organização e projetos na interface

- **Status:** Em andamento
- **Tipo:** feat
- **Requisitos:** RF01, RNF02, RNF05, RNF04, RF02 (parcial: a fila `jobs`), RF11 (parcial: papel conferido no núcleo, sem login)
- **CBBs:** C1, B3
- **ADRs relacionados:** ADR-0001, ADR-0002, ADR-0005, ADR-0008, ADR-0011, ADR-0017 (Proposto)
- **Depende de:** SPEC-001
- **Marco:** Núcleo (2026-10-25)
- **Branch:** `feat/002-inventario-projetos`
- **PR:** [#5](https://github.com/gabriel04alves/rag-fabrica/pull/5)

## Objetivo

O admin vê numa página o inventário dos repositórios da organização, com as métricas do levantamento, cria projetos, associa repositórios a eles e escolhe pela interface o que entra na ingestão. O inventário é a parte de identificação do C1 e alimenta o diagnóstico do Cap. 5 (objetivo específico 1).

## Fora do escopo

- Estado detalhado dos repositórios e as ações sincronizar, reindexar, pausar e remover (SPEC-005).
- Coleta de issues, PRs e commits para o índice (SPEC-003); aqui o inventário só conta.
- Login pelo Google e tabela `usuarios` (SPEC-014); o papel vem de um admin local definido na composição.
- Permissão por projeto (SPEC-022, ADR-0016).
- Ler as threads para julgar se explicam decisões (o "teste decisivo" do levantamento); o inventário só conta candidatos.
- Limpar a conversa ao trocar de projeto e salvar o histórico (SPEC-007).

## Pronto quando

- [x] A página Admin › Inventário lista os repositórios da organização (`GITHUB_ORG`) com arquivos e linhas de código depois do filtro de ruído, presença de README, docs e ADR, issues e PRs com 3 ou mais comentários (conversa mais comentários de revisão), commits e contribuidores por semestre e por ano, período de atividade (primeiro e último commit), linguagem e visibilidade (teste do caso de uso com fakes e passo manual).
- [x] Atualizar o inventário grava um pedido em `jobs`, que o worker (`rag-worker executar`) executa sem travar a interface; a execução registra status, contagens e erros por repositório em `jobs`, e um job interrompido não fica em "executando" para sempre (RNF02, teste).
- [x] A tabela do inventário pode ser baixada em CSV para o diagnóstico do Cap. 5, sem e-mails nem nomes de pessoas; contribuidores entram só como contagem (RNF04, teste).
- [x] O admin cria um projeto e associa repositórios do inventário; um projeto com dois repositórios aparece no seletor de escopo do chat (RF01, teste e passo manual).
- [x] Marcar um repositório para ingestão grava um job, e o worker o executa com o caso de uso `Ingerir` da SPEC-001; só o worker escreve no Chroma (teste e contrato do import-linter).
- [x] Os casos de uso de admin recusam usuário sem papel de admin, conferido no núcleo (teste).
- [x] O token do GitHub só é lido na composição e não aparece em log, em `jobs` nem na tela, nem quando a API responde com erro (RNF05, teste).
- [x] `uv run lint-imports` passa (RNF01).
- [x] Testes passam.

## Plano

### Visão

Três peças novas sobre o núcleo da SPEC-001:

- a fila `jobs`, com o laço do worker (RF02, RNF02);
- o levantamento do inventário, que é a parte de identificação do C1 e o objetivo específico 1;
- os projetos (RF01, B3), com as páginas de admin no `st.navigation`.

Nenhuma dependência nova: a API do GitHub é chamada com `urllib` e o CSV sai do módulo `csv`, ambos da biblioteca padrão.

### Domínio (`dominio/`)

| Entidade | Conteúdo | Serve |
| --- | --- | --- |
| `Papel` (`Enum`) e `Usuario` | `ADMIN` e `USUARIO`; usuário com id e papel. Até a SPEC-014, o único usuário é o admin local, criado na composição | RF11 (parcial) |
| `AcessoNegado` | Exceção dos casos de uso de admin | RF11 |
| `Projeto` | Id, nome e repositórios | RF01, B3 |
| `MetadadosRepositorio` | Repositório, visibilidade e linguagem principal, vindos da API | C1 |
| `Commit` | Data e um id opaco do autor (hash do e-mail, feito no adaptador) | C1, RNF04 |
| `LinhaInventario` | Métricas de um repositório, ou o erro dele | C1 |
| `Job` | Id, tipo (`inventario`, `ingestao`), parâmetros, status (`pendente`, `executando`, `concluido`, `erro`), datas, resultado e erro | RF02, RNF02 |

O semestre é `AAAA.1` (janeiro a junho) ou `AAAA.2` (julho a dezembro), e o ano é `AAAA`, ambos calculados no domínio. O ano entra porque a Fábrica também tem bolsistas do ensino médio, cujo vínculo segue o ano letivo.

### Portas (`portas/`)

| Porta | Métodos | Adaptador |
| --- | --- | --- |
| `Organizacao` (nova) | `listar_repositorios(org)`; `contar_discussoes(repo, minimo)`, que devolve as issues e os PRs com `minimo` comentários ou mais | `adaptadores/github.py`, GraphQL v4 com `urllib` |
| `Historico` (nova) | `commits(repo)`, que devolve `list[Commit]` | `ColetorGit`, com `git log` no clone da camada bruta |
| `Fila` (nova) | `enfileirar`, `proximo` (reserva atômica), `concluir`, `falhar`, `interromper_executando`, `listar` | `adaptadores/sqlite/` |
| `Catalogo` (estendida) | Inventário (`salvar_inventario`, `listar_inventario`) e projetos (`criar_projeto`, `associar`, `listar_projetos`) | `adaptadores/sqlite/` |

- Comentários de um PR são os da conversa mais os das threads de revisão; os de uma issue, os da conversa.
- A GraphQL pagina de 100 em 100.
- O adaptador nunca põe o corpo da resposta nem os cabeçalhos na mensagem de erro, só o status e a operação. É o que impede o token de vazar para `jobs` (RNF05).

### Casos de uso (`aplicacao/`)

| Módulo | Caso de uso | Quem chama | Exige admin |
| --- | --- | --- | --- |
| `acesso.py` | `exigir_admin(usuario)` | Todos os de admin | — |
| `levantamento.py` | `LevantarInventario(org)` | Worker | Não |
| `inventario.py` | `ListarInventario`, `ExportarInventarioCsv` | App | Sim |
| `projetos.py` | `CriarProjeto`, `AssociarRepositorios` | App | Sim |
| `projetos.py` | `ListarProjetos`, `EscopoDoProjeto` (repositórios indexados do projeto, entrada do `responder`) | App (chat) | Não |
| `jobs.py` | `SolicitarInventario`, `SolicitarIngestao`, `ListarJobs` | App | Sim |
| `execucao.py` | `ExecutarProximoJob`: reserva um job, despacha por tipo para `LevantarInventario` ou `Ingerir` e grava o resultado ou o erro | Worker | Não |

`LevantarInventario` percorre os repositórios da organização. Para cada um:

1. `Coletor.capturar` clona ou atualiza na camada bruta (ADR-0009), e o clone é reaproveitado pela ingestão e pela autoria.
2. O `classificar` da SPEC-001 serve de filtro de ruído.
3. `Historico.commits` dá os commits e contribuidores por semestre e por ano.
4. `Organizacao.contar_discussoes` dá as issues e os PRs com 3 ou mais comentários.

Um repositório que falha (vazio, sem acesso) vira uma linha com erro, e os outros seguem.

Métricas do inventário:

- arquivos de código e documentação que passam no filtro, e linhas dos arquivos de código;
- README na raiz; docs (`docs/` ou arquivo de documentação fora o README); ADR (diretório `adr` ou `decisions`, ou arquivo `ADR-*`);
- issues e PRs com 3 ou mais comentários;
- commits e contribuidores distintos por semestre e por ano (um contribuidor que atua nos dois semestres conta uma vez no ano);
- primeiro e último commit, linguagem e visibilidade.

O CSV tem colunas fixas mais uma coluna de commits e uma de contribuidores por semestre e por ano.

### SQLite (migração `002_inventario_projetos.sql`)

- `repositorios` é reconstruída com `sha`, `colecao`, `chunks_por_classe` e `ingerido_em` anuláveis. Passa a guardar todo repositório conhecido, e os da SPEC-001 são copiados. `listar_repositorios` devolve só os indexados.
- `inventario`: uma linha por repositório (FK), com as métricas, `semestres` e `anos` em JSON, `erro` e `levantado_em`. Não guarda descrição, e-mail nem nome de pessoa.
- `projetos` (id, nome único, criado_em) e `projeto_repositorios` (FKs, chave composta).
- `jobs`: id, tipo, parametros (JSON), status, solicitado_por, criado_em, iniciado_em, concluido_em, resultado (JSON) e erro, com índice em `status`. A reserva é um `UPDATE ... RETURNING` numa transação `BEGIN IMMEDIATE`. Esta spec cria a tabela que a SPEC-003 e a SPEC-005 usam.

### Worker (`cli/worker.py`)

- `rag-worker executar [--uma-vez] [--intervalo 5]`: ao iniciar, marca como `erro` ("interrompido") os jobs que ficaram em `executando`; depois consome a fila em laço.
- `rag-worker ingerir <owner/repo>` continua, para uso direto.

### Interface (`app/`)

- `main.py` vira o ponto de entrada com `st.navigation`: "Chat" para todos, e a seção "Admin" (Inventário, Projetos) só para quem tem papel de admin. As páginas ficam em `app/app_pages/` (skill `developing-with-streamlit`).
- **Inventário:** botão "Atualizar inventário"; `st.dataframe` com seleção de linhas e botão "Ingerir selecionados"; `st.download_button` para o CSV; um painel de jobs recentes num `st.fragment(run_every="5s")`, que mostra o status sem travar a página.
- **Projetos:** formulário para criar projeto e `st.multiselect` com os repositórios do inventário para associar.
- **Chat:** seletor de projeto e, dentro dele, os repositórios indexados, todos marcados. Sem projeto, um aviso aponta para Admin › Projetos.

### Composição e configuração

- Nova chave `GITHUB_ORG` no `.env.example`.
- O inventário exige `GITHUB_TOKEN`, porque a GraphQL do GitHub não aceita chamada anônima. Sem ele, o job de inventário falha com mensagem clara. O token precisa só de leitura de metadados, conteúdo, issues e PRs (ADR-0011).
- `montar_worker` passa a montar `ExecutarProximoJob`; `montar_app` ganha os casos de uso novos e o `usuario_local()`, com papel de admin.

### Fronteiras (import-linter)

Os módulos novos cabem nos cinco contratos atuais. Entra um sexto, "A interface não executa trabalho do worker (RF02)": `rag_fabrica.app` não importa `aplicacao.ingerir`, `aplicacao.levantamento` nem `aplicacao.execucao`. Ele usa `allow_indirect_imports = true`, porque a composição importa esses módulos.

### Verificação de cada critério

| Critério | Como |
| --- | --- |
| Métricas do inventário | Teste de `LevantarInventario` com fakes (semestres, anos, ADR, filtro, linha com erro); passo manual na organização real |
| Job de inventário | Teste de `ExecutarProximoJob` com SQLite temporário e de `interromper_executando`; passo manual com `rag-worker executar` e a página aberta |
| CSV sem dados pessoais | Teste: o CSV não tem `@` nem nome de autor, e os contribuidores são números |
| Projeto no seletor | Teste de `EscopoDoProjeto` e da página de chat com `streamlit.testing` (`AppTest`) |
| Ingestão por job | Teste: `SolicitarIngestao` grava o job, e o worker chama `Ingerir`; contrato novo do import-linter |
| Papel de admin | Teste: cada caso de uso de admin levanta `AcessoNegado` com `Papel.USUARIO` |
| Token | Teste do adaptador contra um servidor HTTP local que responde 401 ecoando o cabeçalho: o erro gravado em `jobs` não contém o token. Teste do `repr` da configuração; `test_segredos.py` continua valendo |
| Fronteiras e testes | `uv run lint-imports` e `uv run pytest` |

### Riscos

- **Tempo e disco do levantamento:** clonar todos os repositórios da organização pode demorar e ocupar alguns GB. O clone fica na camada bruta e é reaproveitado. Se pesar demais, um clone `--filter=blob:none` reduz o volume; a troca entra em "Desvios e notas".
- **Repositório vazio ou sem acesso:** vira linha com erro, sem derrubar o job.
- **Limite da GraphQL (5.000 pontos por hora):** a contagem pede 100 issues ou PRs por página; uma organização de algumas centenas de repositórios cabe numa execução.
- **Migração da `repositorios`:** reconstruir a tabela pode perder o catálogo da SPEC-001. Um teste aplica a 002 sobre um banco na versão 1 com dados.
- **Ordem do roadmap:** a SPEC-002 sai antes da 003, ao contrário do roadmap revisado. Ela não depende da 003, e a tabela `jobs` passa a ser criada aqui, como a 003 já previa.

## Tarefas

- [x] Domínio: `Papel`, `Usuario`, `AcessoNegado`, `Projeto`, `MetadadosRepositorio`, `Commit`, `LinhaInventario`, `Job` e o cálculo do semestre e do ano, com testes
- [x] Migração 002 e adaptador SQLite: `repositorios` reconstruída, `inventario`, `projetos`, `projeto_repositorios` e `jobs`, com teste da migração sobre um banco da SPEC-001
- [x] Portas `Organizacao`, `Historico` e `Fila`, `Catalogo` estendida, e fakes em `tests/fakes.py`
- [x] `exigir_admin` e os casos de uso de projetos (`CriarProjeto`, `AssociarRepositorios`, `ListarProjetos`, `EscopoDoProjeto`), com testes de papel
- [x] `LevantarInventario`, `ListarInventario` e `ExportarInventarioCsv`, com testes das métricas e do CSV sem dados pessoais
- [x] Casos de uso da fila (`SolicitarInventario`, `SolicitarIngestao`, `ListarJobs`, `ExecutarProximoJob`), com testes de sucesso, erro e job interrompido
- [x] Adaptador `github.py` (GraphQL com `urllib`) e `Historico` no `ColetorGit`, com testes contra servidor HTTP local e repositório git temporário, incluindo o erro que não expõe o token
- [x] Composição (`GITHUB_ORG`, admin local, casos de uso novos) e `rag-worker executar`, com testes
- [x] Interface: `st.navigation`, páginas Admin › Inventário e Admin › Projetos e seletor de projeto no chat, com testes `AppTest`
- [x] Contrato do import-linter "A interface não executa trabalho do worker", `README.md`, `AGENTS.md` (comando `rag-worker executar`) e `docs/arquitetura/visao-geral.md` atualizados
- [x] Inventário conta commits e contribuidores de todos os ramos (`git log --all`) e registra o número de ramos e o ramo mais ativo; arquivos e linhas seguem no ramo padrão até o ADR-0017 (revisão acadêmica)
- [x] Inventário guarda o SHA medido de cada repositório, na tabela e no CSV, com a migração 003 (RNF03, revisão acadêmica)
- [ ] Repositório vazio aparece como "repositório vazio, sem commits", e não com a mensagem crua do git (revisão acadêmica)

## Verificação

**2026-10-18, commit `cfe1133`.** Todos os critérios passaram.

| Critério | Como | Resultado |
| --- | --- | --- |
| Inventário com as métricas | `test_metricas_do_levantamento`, `test_sem_readme_docs_nem_adr`; job real 4 na organização `fabricadesoftware-ifc`; página conferida pelo humano | Passou: 46 repositórios em 2 min 13 s, 3 vazios como linha com erro |
| Job de inventário sem travar, com status e erros | `test_worker_executa_inventario`, `test_recupera_jobs_interrompidos`, `test_executar_*`; leitura de `jobs` por outro processo durante o job real (1 ms, status `executando`); painel de jobs conferido pelo humano | Passou. Os jobs reais 1 a 3 falharam por token e ficaram com `erro` e mensagem (RNF02) |
| CSV sem dados pessoais | `test_csv_tem_colunas_por_semestre_e_ano_e_nenhum_dado_pessoal`; CSV real sem `@`; download conferido pelo humano | Passou |
| Projeto com dois repositórios no seletor | `test_projeto_com_dois_repositorios_no_seletor_de_escopo`, `test_projeto_com_dois_repositorios_vira_escopo`; manual: projeto criado, associado e visível no seletor do chat | Passou. O passo manual usou um repositório; os dois repositórios ficam cobertos pelo `AppTest` |
| Ingestão por job com o `Ingerir` | `test_worker_executa_ingestao_com_o_caso_de_uso_da_spec_001`, `test_marcar_para_ingestao_grava_jobs`, `test_pagina_executando_trabalho_do_worker_quebra_o_contrato`; job real 5 pela interface | Passou: `fabricaTransparencia` com 37 chunks de código e 3 de documentação, e uma pergunta respondida com fontes |
| Papel de admin no núcleo | `test_casos_de_admin_recusam_usuario`, `test_fila_so_para_admin`, `test_inventario_so_para_admin`, `test_usuario_sem_papel_nao_ve_as_paginas_de_admin` | Passou |
| Token fora de log, `jobs` e tela | `test_erro_http_nao_expoe_o_token`, `test_token_nao_vaza_para_jobs_quando_a_api_falha`, `test_painel_de_jobs_mostra_erro_sem_token`, `test_so_a_composicao_le_o_ambiente`; busca do token real em `catalogo.db`, no WAL e nos logs do worker | Passou: não aparece em nenhum |
| `uv run lint-imports` | Comando | Passou: 6 contratos |
| Testes | `uv run pytest` | Passou: 173 |

```text
================= 173 passed, 1 deselected, 1 warning in 6.67s =================
A interface não executa trabalho do worker (RF02) KEPT
Contracts: 6 kept, 0 broken.

job 4 (inventario) concluido: {'repositorios': 46, 'com_erro': 3, 'erros': [...]}
job 5 (ingestao) concluido: {'codigo': 37, 'documentacao': 3}
```

O que o levantamento real mostrou, para o `/revisar`:

- **Classe A3 fraca na organização:** 2 issues e 25 PRs com 3 ou mais comentários, somando os 46 repositórios. Pela tabela do levantamento na skill, menos de 10 nos três projetos escolhidos pede aviso ao orientador.
- **Ramo padrão:** o inventário mede só o ramo padrão do clone. Dez repositórios têm só o README nele, e alguns têm muitos commits (`fabricaHackathon_frontEnd`: 157), o que sugere que o código está em outro ramo.
- **Visibilidade:** nenhum repositório privado apareceu; falta saber se a organização não tem nenhum ou se o token não os alcança.
- **ADR:** só um repositório tem ADR (`Fabroku_BackEnd`).
- **Repositório vazio:** a linha de erro traz a mensagem crua do git; uma mensagem como "repositório vazio" leria melhor.

## Revisão acadêmica

**2026-10-18, commit `f6b73de`.**

- **CBBs:** C1 (identificação: o inventário da organização) e B3 (projetos como estrutura do repositório de ativos), com a fila `jobs` como suporte de RF02 e RNF02.
- **Objetivo específico 1:** caracterizar o estado atual; o inventário é a tabela do diagnóstico. Em parte, também o objetivo 3 (segregação de contextos por projeto).
- **Etapa da DSR:** projeto e desenvolvimento (3), com uma primeira demonstração (4) sobre a organização real.
- **Sem ressalva:** a regra "RAG, não agente" (o `responder` não mudou), a taxonomia (o filtro reaproveita o `classificar` do `Enum` único), a avaliação (nenhum caminho paralelo), os segredos (token testado e conferido no banco real) e o escopo.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| Classe A3 fraca: 2 issues e 25 PRs com 3 ou mais comentários nos 46 repositórios | Levar ao orientador, depois do teste decisivo nos três projetos | `pendencias.md` (Com o Fábio, classe A3 fraca) |
| O inventário e a ingestão medem só o ramo padrão; vários repositórios trabalham em `dev` | O humano quer ingerir sempre todos os ramos e commits, como parte central do trabalho. O inventário conta todos os ramos nesta entrega; a ingestão ganha ADR e spec própria | Tarefa nova; [ADR-0017](../../adr/0017-ingerir-todos-os-ramos.md) Proposto; `pendencias.md` |
| Nenhum repositório privado no inventário, embora o humano tenha acesso a alguns | Conferir o acesso do token e rodar de novo; se não houver privados, a SPEC-022 entra na ordem de corte | `pendencias.md` (Repositórios privados no token) |
| O inventário não guarda o SHA medido (RNF03) | Ajustar nesta entrega | Tarefa nova |
| Campo Requisitos omitia RNF04, RF02 e RF11 parciais | Corrigido na spec | Spec |
| Mensagem crua do git para repositório vazio | Ajustar nesta entrega | Tarefa nova |
| "Contribuidores" conta e-mails de autor distintos; uma pessoa com dois e-mails conta duas vezes | Aceito como está | Delimitação no texto (Cap. 5) |

### Para o texto

- **Cap. 5, diagnóstico (objetivo 1):** a tabela do inventário (CSV) caracteriza a organização: 46 repositórios entre 2019 e 2026, a presença rara de ADR (1 repositório) e de docs, e a atividade por semestre e por ano, que mostra a rotatividade. O ano entra por causa dos bolsistas do ensino médio.
- **Cap. 5, achado:** a escassez de discussão em issues e PRs. É evidência sobre o CBB C1 e sobre a cultura (B1, fora do escopo) e alimenta as recomendações do objetivo 6.
- **Cap. 4, decisões de projeto:**
  - inventário como job do worker, para não travar a interface (RF02);
  - autor como hash do e-mail, para que a autoria não saia do adaptador (RNF04);
  - token somente leitura sem vazamento em erro (RNF05);
  - papel conferido no núcleo (ADR-0002).
- **Pergunta da banca que se abre:** "se as issues quase não têm discussão, onde está o porquê?". A resposta depende do teste decisivo e da conversa com o orientador: mensagens de commit, descrições de PR e proveniência (B4).
- **Delimitações:**
  - contribuidores contados por e-mail distinto;
  - arquivos e linhas medidos no ramo padrão até o ADR-0017;
  - o inventário conta candidatos e não julga se uma thread explica uma decisão.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- Tarefa 9: a escolha do que ingerir é um `st.multiselect` ao lado da tabela, e não a seleção de linhas do `st.dataframe`. O `AppTest` não simula a seleção de linhas, e o multiselect deixa o pedido testável. A tabela continua mostrando o inventário.
- Tarefa 9: as páginas ficam em `app/app_pages/` com `__init__.py`, para que o import-linter também confira os imports delas.
- Tarefa 6: a porta `Fila` ganhou `obter(job_id)`, para o worker devolver o job terminado sem varrer a lista.
- Tarefa 2: salvar o inventário substitui o levantamento anterior. Um repositório que saiu da organização sai da tabela.
- Tarefa 11: o "ramo mais ativo" ficou como `ramo_mais_recente`, o ramo com o commit mais recente, que é verificável sem heurística. O inventário também registra o `ramo_padrao`, para mostrar quando o trabalho está fora dele. Os commits vêm de `git log --remotes=origin`: todos os ramos do remoto, cada commit uma vez. As colunas entram pela migração 003.
- Tarefa 12: o SHA entrou pela migração 004, e não pela 003 prevista, porque a 003 já tinha sido usada pelos ramos na tarefa 11. A migração aplicada ao banco real não pode ser editada depois.
- Sugestão: colunas "arquivado" e "fork" no inventário, úteis para o diagnóstico; ficam fora porque não estão na lista do levantamento.
