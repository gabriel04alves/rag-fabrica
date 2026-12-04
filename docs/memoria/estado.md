# Estado do projeto

**Atualizado em:** 2026-11-22

## Agora

- **SPEC-057, tarefas concluídas (2026-11-22), PR #67 em rascunho:** golden no domínio (`avaliacao/golden.jsonl`, com o formato em `avaliacao/README.md`) e `rag-avaliacao validar`; migração 025 (`consultas.origem` e `consultas.contexto`) e `Responder.rastrear` com variante e origem; a Base (uma chamada com o primário do compositor) e o sem A3 (sem o porquê, a classe A3, a revalidação e a linha do tempo); `rag-avaliacao rodar [--estimar]`, retomável, com congelamento conferido e registro da rodada; métricas sem juiz (Recall@k, MRR, abstenção correta por caso e origem, custo por papel); o juiz do RAGAS 0.4.3 atrás da porta `Juiz`, com cache e `julgar [--estimar]`; `relatorio` em Markdown e JSON com o resultado central; e `uso`, sobre uma cópia do banco só para leitura. Dependência nova: o grupo `avaliacao` (`ragas==0.4.3` e `langchain-community==0.4.1`), fora da imagem. **Decisão do humano na tarefa 12:** o `llama-3.3-70b-versatile` saiu da Groq, e o juiz passou a ser o `groq:openai/gpt-oss-120b` (revisão no ADR-0035, Proposto); a versão do perfil da rodada (SPEC-058) não pode usá-lo em nenhum papel. Chamada real do juiz conferida (fiel 1,0, infiel 0,0). Suíte: 1730 passed; 18 contratos. **Próximo passo:** `/verificar`.

- **SPEC-057 aprovada (2026-11-22):** branch `feat/057-avaliacao-implementada`, spec em `ativas/`, PR em rascunho. Decisões do humano no `/plano`: a Base gera com o primário do compositor (fecha a pendência "Gerador final igual"); a linha do tempo sai do sem A3 com o especialista do porquê, como no guia (revisão da decisão do roadmap); o juiz do RAGAS é o `groq:llama-3.3-70b-versatile`, com o `gemini:gemini-3.1-flash-lite` como plano B ([ADR-0035](../adr/0035-juiz-ragas-llama-na-groq.md), Proposto; a Mistral saiu por ser paga). Plano: `Responder` com variante, origem e `rastrear`; migração 025 (`consultas.origem` e `consultas.contexto`); CLI `rag-avaliacao` (`validar`, `rodar`, `julgar`, `relatorio`, `uso`); rodada em `dados/avaliacao/<rodada>/`; `ragas==0.4.3` num grupo fora da imagem; 15 tarefas, cerca de 15 h, com o RAGAS (tarefas 12 e 13) como corte. Abertas, em `pendencias.md`: o aceite do ADR-0035 e a cota da Groq para o juiz. **Próximo passo:** `/implementar`.

- **Roadmap revisto (2026-11-22, segundo), branch `docs/roadmap-2026-11-22`:** o golden de 50 perguntas do humano (Painel e Fabroku) entrou em `docs/eval/golden.jsonl`. As SPEC-004, 010, 031 e 011 foram absorvidas pelas SPEC-057 (implementa a avaliação contra saídas falsas) e 058 (cópia dos dados do teste, ingestão, rodada e resultados). A SPEC-048 foi abandonada, porque o humano não congela as implementações. A SPEC-012 é o primeiro corte. A avaliação tem dois resultados, o naturalístico e o técnico, e o marco passou para cerca de 2026-12-05. **Próximo passo:** `/pr` do roadmap, `/merge` e `/plano 057`.

- **SPEC-056 concluída (2026-11-22):** spec em `finalizadas/`, PR #64 pronto para revisão. RF20 (Could) e ADR-0034 Proposto: compartilhamento por link interno, só leitura e revogável, com continuação, e, a pedido do humano, os três pontos na barra lateral com compartilhar e exportar a conversa em `.json`. Verificada em `e625c61` (onze critérios; código idêntico ao de `e1c4937`) e revisada em `a5d7363`, sem ajuste. Abertas, em `pendencias.md`: o aceite do ADR-0034. **Próximo passo:** revisão no GitHub e `/merge`; depois, o fluxo de avaliação (SPEC-048, 004, 010).

- **SPEC-056, tarefa 12 concluída (2026-11-22):** o aceite da exportação em JSON entrou no RF20 (`funcionais.md` e referência da skill), decisão da revisão acadêmica. Todas as tarefas feitas. **Próximo passo:** `/verificar` e `/revisar` de novo.

- **SPEC-056, tarefa 11 (2026-11-22), pedido do humano:** os três pontos de cada conversa abrem "Opções da conversa", com compartilhar e "Exportar .json" (`app/menu_conversa.py`, `app/exportar.py`, `conversa_em_json` em `formatters/conversas.py`). O JSON leva as mensagens e as fontes clicáveis, sem o pseudônimo, o `consulta_id` nem os votos. A exportação entrou no RF20, não num RF próprio. Suíte verde; 16 contratos. Falta baixar o arquivo no navegador (passo manual). **Próximo passo:** `/verificar`.

- **SPEC-056, tarefa 10 (2026-11-22), ajuste estético pedido pelo humano:** o compartilhamento saiu do cabeçalho da conversa e foi para os três pontos ao lado de cada conversa na barra lateral, que abrem o diálogo "Compartilhar conversa" (`app/compartilhar.py`). Conferido no navegador (gerar, revogar, fechar e trocar de conversa). Suíte: 1582 passed; 16 contratos. **Próximo passo:** `/verificar`.

- **SPEC-056, tarefas concluídas (2026-11-22), PR #64 em rascunho:** RF20 (Could) e ADR-0034 Proposto; domínio, porta e migração `024_compartilhamentos.sql` (só o hash do token, um link ativo por conversa); casos de uso de compartilhar, revogar, estado, abrir e continuar em `aplicacao/chat/compartilhamento.py`; botão "Compartilhar" no chat (`app/compartilhar.py`), página `compartilhada` fora do menu e aviso na tela de entrada; corpo da mensagem em `components/mensagens.py`. Suíte: 1581 passed; 16 contratos. Falta o passo manual no navegador (critérios 2 e 6). **Próximo passo:** `/verificar`.

- **SPEC-056 aprovada (2026-11-22):** branch `feat/056-compartilhamento-conversas`, spec em `ativas/`, PR em rascunho. Plano: link interno com token aleatório guardado só como hash (aparece uma vez), no máximo um link ativo por conversa, fotografia pelo id da última mensagem, base da URL por `st.context.url`, vista só leitura na página `compartilhada` e "Continuar numa conversa minha" sem a consulta de origem. O `st.login` volta à raiz do app (conferido no Streamlit 1.66): quem não estava logado recebe o aviso para abrir o link de novo. RF20 com prioridade Could (decisão do humano); ADR-0034 Proposto na tarefa 1. **Próximo passo:** `/implementar`.

- **SPEC-055 concluída (2026-11-04):** spec em `finalizadas/`, PR #61 pronto para revisão. Admin › Projetos lista só os repositórios indexados, com o vinculado sem índice mantido no campo. Verificada em `99465a8` (oito critérios) e revisada em `9102130`, sem ajuste; o RF11 no núcleo foi aceito e o nome da página no `README.md` virou pendência. **Próximo passo:** revisão no GitHub e `/merge`.

- **Release v0.6.0 (2026-11-04):** PR #59 mergeado na `main`, tag `v0.6.0` no `a7cfc75` e `dev` realinhada. É a primeira versão no endereço público e a versão das entrevistas qualitativas com membros da Fábrica, combinadas com o orientador segundo o humano (`pendencias.md`, "Com o Fábio": falta o termo validado, a dispensa de CEP e o roteiro). O app 235 do Fabroku voltou a seguir a `main` e foi redeployado: o desvio temporário da SPEC-054 terminou.

- **SPEC-054 concluída (2026-11-04):** spec em `finalizadas/`, PR #58 pronto para revisão. Verificada em `2005a04` (sete critérios; o 5, o passo manual no Fabroku, passou pelo relato do humano) e revisada uma vez, sem ajuste. Fora do plano, a CPU do worker no painel e os horários no fuso de São Paulo. Abertas, em `pendencias.md`: o sal do pseudônimo no log do Fabroku, bolsistas e repositórios privados no endereço público, e o aceite do ADR-0033. O app 235 segue a branch da entrega e volta para a `main` depois do `/release`, porque a `main` ainda não tem o `Procfile`.

- **SPEC-054 em andamento (2026-11-03), tarefas 1 a 5 concluídas, PR #58 em rascunho:** `Procfile` na raiz (`web` na porta `$PORT` e `worker`) com três testes contra o `compose.yaml`; imagem conferida sem o `.env` (health `ok` e `worker --uma-vez` com código 0); seção "Fabroku" em `operacao-servidor.md` (variáveis do painel, pedidos ao admin, deploy, `fabroku run`, riscos de RAM, backup); `AGENTS.md`, `visao-geral.md`, o passo manual da SPEC-014 e a pendência de HTTPS citam o Fabroku. Pela documentação do Dokku, o `Procfile` vem do código-fonte e o `$PORT` é substituído. Suíte: 1529 passed; 16 contratos. **Tarefa 5 concluída:** app `rag-fabrica` (id 235) criado pela API, com 19 variáveis, seguindo a `main` do repositório privado; o primeiro build falhou como previsto, porque a `main` não tem o `Procfile`. Pendência nova: "Sal do pseudônimo no Fabroku" (o log do Fabroku mostra o sal e o e-mail do `RAG_ADMINS`). **Desvio temporário (decidido pelo humano):** o app segue a branch `chore/054-implantacao-fabroku` até a release. O deploy passou (web no ar com HTTPS válido em `https://rag-fabrica.class.fabricadesoftware.ifc.edu.br`, worker com `count=0`), mas a página falha com `Permission denied: '/dados'` até o admin apontar o Dockerfile e montar as pastas. **Falta a tarefa 6:** depois dos comandos do admin, um novo deploy e o passo manual (login, pergunta com fonte, redeploy). Antes do `/pr`, o app volta para a `main`.

- **SPEC-054, tarefa 7 concluída (2026-11-04), fora do escopo original, a pedido do humano:** o painel de ingestão mostra a CPU do worker ao lado da RAM ("195% de 200%"), com as threads e os núcleos gravados no progresso do job, e sugere subir `RAG_EMBEDDER_THREADS` quando as threads estão cheias e sobram núcleos. Sem dependência nova nem migração. Suíte: 1539 passed; 16 contratos. Continua faltando a tarefa 6.

- **SPEC-054, tarefa 8 concluída (2026-11-04), a pedido do humano:** todos os horários da interface no fuso de São Paulo, mesmo com o servidor em UTC (três pontos corrigidos), e `TZ=America/Sao_Paulo` na imagem e no painel do Fabroku. Suíte: 1541 passed.

- **SPEC-054, tarefas concluídas (2026-11-04):** o admin aplicou a configuração; o build é pelo Dockerfile, `/dados` está montado e o humano testou de ponta a ponta no endereço público. O log do Dokku ainda mostra `worker (count=0)`, e a API não deixa o agente conferir a escala (403): registrado para o `/verificar`. **Próximo passo:** `/verificar`. Depois do `/release`, o app 235 volta a seguir a `main` (antes disso, a `main` não tem o `Procfile`).

- **SPEC-054 aprovada (2026-11-03):** branch `chore/054-implantacao-fabroku`, spec em `ativas/`, PR em rascunho. Plano: `Procfile` com `web` e `worker` e teste contra o `compose.yaml`, conferência local da imagem sem o `.env`, seção "Fabroku" em `operacao-servidor.md` e documentos vivos. Pedido do humano: o agente cria o app e define as variáveis pela CLI `fabroku` e pela API REST, depois do `fabroku login` do humano; o MCP do Fabroku não entra (só lê status e logs e faz redeploy). Ficam com o admin: volumes com dono uid 1000, caminho do Dockerfile, nginx e `ps:scale worker=1` (acrescentados à pendência).

- **SPEC-053 concluída (2026-11-02):** spec em `finalizadas/`, PR #55 pronto para revisão. `docs/arquitetura/dados.md` registra cada armazenamento, o chunk com os metadados, os dados sensíveis e o ciclo de vida, conferido contra o código. Verificada em `9137c81` (a primeira rodada falhou no critério 3, corrigido na tarefa 7) e revisada uma vez. Abertas, em `pendencias.md`: retenção dos dados pessoais, `dados.md` e a avaliação, e três divergências do código.

- **SPEC-034 concluída (2026-11-02):** spec em `finalizadas/`, PR #53 pronto para revisão. Verificada em `5b80bf1` e revisada duas vezes (a segunda sem ajuste). Abertas: ADR-0032 para aceite e as pendências "Números da arquitetura no texto" e "SPEC-034 antes da rodada".

- **SPEC-034, tarefa 23 concluída (2026-11-02):** a verificação de `5d03c50` falhou só na documentação (`visao-geral.md:99` citava `app/utils.py`, removido na tarefa 22). A linha foi corrigida, e o `grep` nos documentos vivos não acha mais o caminho. Próximo passo: `/verificar` e `/revisar` de novo.

- **SPEC-034, ajustes do `/revisar` concluídos (2026-11-02), tarefas 21 e 22:** a revisão
  acadêmica (commit `6b88ced`) abriu duas pendências: os números da arquitetura no Cap. 4 e a
  SPEC-034 antes da rodada no roadmap e na skill, esta para o próximo `/roadmap`. Também pediu
  dois ajustes. Tarefa 21: o [ADR-0032](../adr/0032-contextos-e-regras-de-projeto.md), Proposto,
  registra os seis contextos e as regras R1 a R17 com a catraca; está no índice e em
  `pendencias.md`. Tarefa 22: `duracao` foi para `formatters/jobs.py`, `faixa_de_data` e
  `_sem_acento` para `formatters/conversas.py`, e `app/utils.py` saiu. A catraca ficou vazia.
  Verificação: 1526 passed, 4 deselected, 5 warnings; 16 contratos; 15 guardas. Próximo passo:
  `/verificar` e `/revisar` de novo.

- **SPEC-034, tarefas 18 a 20 concluídas (2026-11-01), fim da Fase 7 e de todas as tarefas:**
  os testes de domínio e de aplicação foram para `tests/dominio/<contexto>/` e
  `tests/aplicacao/<contexto>/` (64 `git mv`, 12 `__init__.py`, 22 linhas de import; nenhuma
  asserção mudou). `pandas>=3.0.6` e `altair>=6.3.0` foram declaradas no `pyproject.toml`; o
  `uv.lock` só ganhou quatro linhas, nenhuma versão mudou, e nada saiu porque toda dependência
  tem uso. O relatório final está em `revisao-2026.md` ("Depois da Fase 7"): módulos acima do
  teto 6 → 0, pastas acima de 12 módulos 2 → 0, ciclos 1 → 0, contratos 9 → 16, 15 guardas.
  `visao-geral.md` ganhou "Contextos" (com as figuras) e as regras R1 a R17; a referência da
  skill foi atualizada; cinco caminhos antigos foram corrigidos nos documentos vivos.
  Verificação: 1526 passed, 4 deselected, 5 warnings em 80.57s; 15 guardas e 16 contratos.
  **Em aberto, do humano:** as três exceções da R17 em `app/utils.py` (manter ou pôr ao lado do
  chamador); não foi decidido. Próximo passo: `/verificar`, que inclui o passo manual pelo
  Compose (pergunta com fonte clicável, com `MODO_MULTIAGENTE` ligado e desligado).

- **SPEC-034, tarefa 17 concluída (2026-11-01), fim da Fase 6:** `interface.py` virou
  `app/components/` (`icones`, `campos`, `navegacao`, `tabela`, `estados`), `tabelas.py` virou
  `app/formatters/` (sem Streamlit; o `provedores.py` está fora da árvore), as funções genéricas
  foram para `app/utils.py`, e o `painel_ingestao` (72 linhas) virou 13, com três funções no
  mesmo arquivo. Definições movidas por script, com a mesma AST; nenhuma asserção de teste mudou
  (só imports). A catraca de tamanho ficou vazia. **Decisão do humano em aberto:** a R17 pede
  2 ou mais usuários por função de `utils.py`, e `duracao`, `faixa_de_data` e `sem_acento` têm um
  só; seguindo o critério da spec, entraram como três exceções permanentes na categoria `utils`
  da catraca (e a guarda passou a contar o pacote inteiro). Alternativa: pô-las ao lado do
  chamador. Verificação: 1526 passed, 4 deselected, 5 warnings em 79.16s; 15 guardas e 16
  contratos; zero ciclos. Sem mudança de dependências, hashes ou comportamento. Próximo passo: o
  humano decide se segue para a Fase 7 (tarefas 18 a 20) e a exceção da R17.

- **SPEC-034, tarefa 16 concluída (2026-11-01), fim da Fase 5:** `composicao.py` virou o
  pacote `composicao/` (`settings`, `login`, `factories`, `servicos_worker`, `servicos_app`),
  e o `montar_app` (91 linhas) virou 14, com `_montar_base`, `_montar_responder` e seis
  montagens por área. Só `composicao/settings.py` lê `.env` e ambiente. Dois desvios da
  árvore, anotados na spec: `ModoLogin` fica em `settings.py` (evita ciclo `settings` ↔
  `login`) e as fábricas do SQLite e do armazém ficam em `factories.py`, que o app e o
  worker dividem. Testes existentes só mudam `composicao._embedder` e `_fila` para
  `composicao.factories.*`, o `monkeypatch` do embedder, os filtros de nome de modelo e o
  `test_segredos.py`. Duas exceções saíram da catraca; restam `app/tabelas.py` e
  `painel_ingestao`, da Fase 6. Verificação: 1526 passed, 4 deselected, 5 warnings em 80.32s;
  15 guardas e 16 contratos; zero ciclos. Sem mudança de dependências, hashes ou
  comportamento; nenhuma pendência nova. Próximo passo: o humano decide se segue para a
  Fase 6 (tarefa 17) ou corta.

- **SPEC-034, tarefas 9 a 15 concluídas (2026-11-01), fim da Fase 4:**
  aplicação nos seis contextos (`ingestao`, `resposta`, `chat`, `gestao`,
  `contas`, `perfil`), `conversa_da_pessoa` e `colecoes.py` fora dos acoplamentos,
  `simples.py` dividido em `estrategia`, `recuperacao` e `saida`, `Responder`,
  fluxo multiagente e `Ingerir` em passos, prompts em pacote por papel, camada
  prata em `ativos/` e documentos em `gestao/documentos/`. Nenhuma inconsistência
  de código achada nas tarefas 1 a 8 do Codex. Dois módulos fora da árvore aprovada
  (`ativos/mascara.py`, para não fazer ciclo, e `ativos/utils.py`, pela R17), e
  `perfil.py` já foi para `perfil/parametros.py` na tarefa 9. Contratos novos: ordem da
  aplicação, entradas sem `ingestao` e `resposta` e multiagente sem o `simples`, cada um
  com teste de quebra. Verificação: 1526 passed, 4 deselected, 5 warnings in 78.18s;
  15 guardas e 16 contratos; zero ciclos. Catraca: restam `composicao.py`,
  `montar_app`, `app/tabelas.py` e `painel_ingestao`. Sem mudança de dependências,
  hashes ou comportamento; nenhuma pendência nova. Relatório com o retrato depois da
  Fase 4. Próximo passo: o humano decide se segue para a Fase 5 (tarefa 16) ou corta.

- **SPEC-034, tarefas 6, 7 e 8 concluídas (2026-11-01), fim da Fase 3:**
  adaptadores SQLite por agregado, GitHub por responsabilidade, documentos
  e sistema em pacotes; `embedder_local.py` e `provedores.py` renomeados.
  Catálogo em `sqlite/catalogo/`, conforme decisão de `5a79a0c`, mantém a
  raiz abaixo de 12 módulos. APIs e construtores preservados; consulta e
  etapas continuam na mesma transação. Seis exceções retiradas, nenhuma nova.
  Verificação final: 1512 passed, 4 deselected, 5 warnings in 78.73s;
  14 guardas e 14 contratos; zero ciclos. Auditorias de AST, SQL, GraphQL,
  módulos movidos e diff dos dez arquivos de teste confirmam preservação.
  READMEs, visão geral, referências vivas e retrato depois da fase atualizados.
  Sem mudança de dependências ou hashes, nenhuma pendência nova. Próximo
  passo: o humano decide se segue ou corta. Tarefa 9 não iniciada.

- **SPEC-034, tarefa 7 concluída (2026-11-01):** `github/` separado em
  cliente, textos GraphQL, mappers, organização, rastreador e identidades.
  API e textos preservados; seis nomes compartilhados perdem `_` (R8).
  Verificação: 1512 passed, 4 deselected, 5 warnings in 79.01s;
  14 guardas e 14 contratos; 146 testes dirigidos. Teste existente só muda
  o alvo de `monkeypatch` da URL. Nenhuma exceção ou dependência nova.
  Próximo passo autorizado: tarefa 8 e fechamento da Fase 3.

- **SPEC-034, tarefa 6 concluída (2026-11-01):** SQLite separado em
  `database.py`, `mappers.py`, sete adaptadores por agregado e `catalogo/`
  com quatro partes e `completo.py`, conforme decisão de `5a79a0c`.
  API e construtores preservados; registro da consulta em passos na mesma
  transação. Cinco exceções retiradas; AST e literais SQL conferidos.
  Verificação: 1512 passed, 4 deselected, 5 warnings in 80.49s;
  14 guardas e 14 contratos; 168 testes dirigidos. Testes existentes só
  mudam um import, um caminho de definição e as chamadas do auxiliar
  `conectar`, que perdeu `_` conforme R8. Próximo passo autorizado:
  tarefas 7 e 8, para fechar a Fase 3.

- **SPEC-034, auditoria das tarefas 6 a 8 (2026-11-01):** o pedido de
  implementá-las encontrou as três já commitadas (`4a7a993`, `382bbb7`,
  `84a1a35`) e marcadas, então nada foi refeito. Auditoria: 1512 passed,
  4 deselected; 14 guardas e 14 contratos; árvore de `adaptadores/` igual
  à da spec (com `sqlite/catalogo/`), um README por pacote, nenhum caminho
  antigo fora de specs e retratos históricos, diff de `tests/` só com
  imports, alvos de `monkeypatch`, caminhos e exceções retiradas. Única
  inconsistência: o passo "Comece" do `/implementar` não tinha sido feito
  (Status ainda `Aprovada`, roadmap desatualizado); corrigido em `9e22c8d`,
  e este bullet e o "Próximo passo" estavam desatualizados.

- **SPEC-034, tarefa 5 concluída (2026-11-01), fim da Fase 2:** portas
  divididas nos 11 módulos previstos, com API raiz reexportada e `Catalogo`
  como soma de repositórios, inventário, projetos e consultas. Casos de uso
  anotados pelo agregado; `Perguntar` usa `CatalogoDaConversa`, soma apenas
  de projetos e repositórios no consumidor. Construtores e fakes preservados.
  Três exceções de `portas/__init__.py` retiradas (`modulos`, `init`, `all`).
  Verificação: 1512 passed, 4 deselected, 5 warnings in 80.16s (0:01:20);
  14 guardas de arquitetura e 14 contratos mantidos; 69 testes dirigidos.
  Testes existentes só mudam dois caminhos de definição em `test_fronteiras.py`.
  READMEs, visão geral e retrato depois da fase atualizados. Sem mudança de
  comportamento, hash ou dependência; nenhuma pendência nova. Próximo passo:
  o humano decide se segue ou corta; tarefa 6 não iniciada.

- **SPEC-034, tarefas 3 e 4 concluídas (2026-11-01), fim da Fase 1:**
  domínio nos seis contextos, entidades, gestão e perfil divididos e agentes
  em seis módulos. `gestao/situacao.py` foi escolhido por Gabriel para
  evitar o ciclo com o progresso; pendência fechada. API raiz preservada,
  sem ciclos nem TYPE_CHECKING. Contratos de ciclos e ordem do domínio,
  com dois testes de quebra (11 casos). Cinco exceções do domínio retiradas.
  Verificação: 1512 passed, 4 deselected, 5 warnings in 79.34s (0:01:19); 14 guardas de arquitetura e
  14 contratos mantidos. Relatório com o retrato depois da fase, READMEs e
  apontamentos vivos atualizados. Nenhuma asserção existente, comportamento,
  hash ou dependência mudou. Movimentos e divisão da tarefa 3 em `178a924`
  e `c95153f`; tarefa 4 em commit próprio. Próximo passo: o humano decide
  se segue ou corta; tarefa 5 não iniciada.

- **SPEC-034, tarefa 2 concluída (2026-11-01), fim da Fase 0:** guardas em
  `tests/arquitetura/`, catraca com motivos e limites que não crescem, README
  de `app_pages` e docstrings ausentes. Três contratos novos (adaptadores
  independentes, protegidos pela composição e entradas sem portas), cada um
  com teste de quebra. Verificação: 1.501 testes passaram, quatro desmarcados,
  cinco avisos; 14 guardas de arquitetura e 12 contratos mantidos.
  Desvios registrados na spec: quatro inicializadores vazios também sem
  docstring; __all__ do domínio com dois nomes duplicados, na catraca até a
  tarefa 3. Nenhuma asserção existente ou comportamento mudou.
  Próximo passo: o humano decide se segue ou corta; não iniciar tarefa 3
  sem solicitação.

- **SPEC-034, tarefa 1 concluída (2026-11-01):** `scripts/medir_arquitetura.py`
  e [`revisao-2026.md`](../arquitetura/revisao-2026.md) registram nomes, regras
  e o retrato de antes: 14.505 linhas, 96 módulos, 790 funções; seis módulos,
  duas classes e seis funções acima dos tetos. Uma componente cíclica reúne
  os dois ciclos por pares do domínio. Convenções de contagem no relatório.
  Verificação: 1.484 testes passaram, quatro desmarcados, cinco avisos;
  nove contratos mantidos. Nenhuma mudança em `src`, testes ou dependências.
  Ao fim da tarefa 1, a Fase 0 ainda estava aberta.

- **SPEC-034** (revisão da arquitetura): **aprovada** em 2026-11-01, em [`ativas/`](../specs/ativas/034-revisao-arquitetura.md), branch `refactor/034-revisao-arquitetura`, [PR #53](https://github.com/gabriel04alves/rag-fabrica/pull/53) em rascunho. Antecipada pelo humano para antes da SPEC-004, com a dependência da SPEC-011 dispensada. O plano passou por quatro versões no `/plano`; a aprovada é uma arquitetura interpretável pela árvore, sem mudança de comportamento:
  - estrutura híbrida: as camadas ficam com os nomes de hoje (Ports & Adapters, ADR-0005), e dentro delas entram os padrões em inglês (`database`, `client`, `queries`, `mappers`, `settings`, `factories`, `components`, `formatters`, `utils` com escopo);
  - os mesmos seis contextos no domínio e na aplicação (`ingestao`, `resposta`, `chat`, `gestao`, `contas`, `perfil`), com a ordem conferida por contrato;
  - 13 arquivos viram pastas;
  - 17 regras (R1 a R17), conferidas por `tests/arquitetura/` com catraca e por contratos novos do import-linter;
  - documentação no mesmo commit de cada tarefa;
  - 20 tarefas em 8 fases, cerca de 12 h; o humano decide o corte no fim de cada fase, e o mínimo útil são as Fases 0 a 3.

- **Guia de conceitos (2026-10-31):** o guia de consolidação trazido pelo Gabriel virou [`conceitos.md`](conceitos.md), nível 0 da hierarquia de verdade para conceitos do TCC. Disseminado em `AGENTS.md` (seção "Conceitos do TCC"), `docs/README.md`, skill `tcc-rag-fabrica` (todas as referências: correspondência KAM → KM corrigida, "instrumenta" no lugar de "implementa", classes pelo nome, condições da avaliação), glossário e pendências (seção nova com os itens **[ABERTO]**). A conferência do resto do projeto é a [SPEC-052](../specs/backlog/052-revisao-consistencia-conceitos.md), em Rascunho no backlog; nenhum ADR, requisito ou spec além dela foi editado. Commit próprio na branch `feat/049-capacidade-ingestao`, por decisão do Gabriel.

- **Brand book:** identidade verbal e visual consolidada em [`identidade/brand-book.md`](../identidade/brand-book.md), criada em 2026-10-31 para orientar a consistência do restante do projeto. Revisado para a versão 1.2 com as skills de frontend e UI/UX: escopo inclui documentos, regras distinguem recomendações e exceções do login, mensagens por estado, acessibilidade e representação de `[geral]` corrigidas contra o código. Os 44 testes do tema passaram; revisão documental, sem certificação visual em navegador.

- **SPEC-051** (copiar resposta): **concluída** em 2026-11-01, em [`finalizadas/`](../specs/finalizadas/051-copiar-resposta.md), no mesmo PR da 049 ([#52](https://github.com/gabriel04alves/rag-fabrica/pull/52)), por autorização do humano. Verificada com o passo manual no navegador e revisada, sem ajustes.

- **SPEC-049** (prontidão para o deploy: travas da ingestão, armazenamento, capacidade e explicabilidade): **concluída** em 2026-11-01, em [`finalizadas/`](../specs/finalizadas/049-capacidade-ingestao.md), [PR #52](https://github.com/gabriel04alves/rag-fabrica/pull/52) pronto para revisão, junto com a SPEC-051. Verificada duas vezes (`e6a078c`, `2310451`) e revisada duas vezes: a primeira revisão pediu as tarefas 23 e 24 (rastreio do `rag-agentico.md` alinhado ao guia de conceitos, links das pendências); a segunda registrou a linha do KM B4 na pendência "Definição de KM B4". Travas (clone sem checkout, teto de blob, threads do embedder, limites no Compose, limite de execuções e de fila, teto de memória do worker), painel de ingestão ao vivo, medidas em [`capacidade.md`](../arquitetura/capacidade.md), guia [`operacao-servidor.md`](../processo/operacao-servidor.md) e [`rag-agentico.md`](../arquitetura/rag-agentico.md).

- **SPEC-050** (apresentação do login): **concluída** em 2026-10-30, em [`finalizadas/`](../specs/finalizadas/050-login-depurador.md), verificada em `48810de` e revisada; [PR #51](https://github.com/gabriel04alves/rag-fabrica/pull/51) pronto para revisão. Login refeito, menu nativo de tema e Configurações do admin recolhidas no chat. Disposição e estados do depurador saíram da spec e viraram pendência.

- Fase: implementação.
- **SPEC-045** (skill e documentos alinhados ao RAG agêntico e ao KM): **concluída** em 2026-10-30, em [`finalizadas/`](../specs/finalizadas/045-alinhamento-documentos-rag-agentico.md), branch `docs/045-alinhamento-documentos-rag-agentico`, [PR #50](https://github.com/gabriel04alves/rag-fabrica/pull/50) em rascunho. A skill nova (KM do IT-CMF, RAG agêntico como núcleo), o ADR-0030 (Proposto), o glossário e as pendências já estavam em três commits da branch, idênticos ao material que o humano trouxe em `temp/` (fora do Git). Os ajustes no restante dos documentos foram feitos: fluxo de entrega, visão geral, glossário, Bônus dos requisitos, análise de modelos e notas nas pendências.
- **SPEC-015** (sincronização incremental e agendada): **concluída** em 2026-10-30, em [`finalizadas/`](../specs/finalizadas/015-sincronizacao-incremental.md), branch `feat/015-sincronizacao-incremental`, [PR #47](https://github.com/gabriel04alves/rag-fabrica/pull/47) pronto para revisão. Verificada em `65a6936` (1.383 testes, 9 contratos) e revisada duas vezes: a tarefa 10 (regravar o `sha` do chunk sem embedding) veio da revisão; a pausa da sincronização na rodada de avaliação ficou para a SPEC-010. O passo manual com o worker foi adiado pelo humano ([`testes-manuais/015-sincronizacao.md`](../testes-manuais/015-sincronizacao.md)), e o critério segue desmarcado. Diferença por chunk contra a collection, issues e PRs por `updatedAt`, agenda (migração 023) conferida pelo `rag-worker executar` e a página Admin › Sincronização.
- **SPEC-017** (perfis editáveis e política de resposta): **concluída** em 2026-10-30, em [`finalizadas/`](../specs/finalizadas/017-perfis-politica.md), branch `feat/017-perfis-politica`, [PR #45](https://github.com/gabriel04alves/rag-fabrica/pull/45) pronto para revisão. Verificada em `7b85a72` (1.319 testes, 9 contratos) e revisada em `c278307`: sem ajuste de código, quatro pendências novas (origem `politica` na SPEC-031, política não vazia na rodada, obediência sem número, passo manual). O passo manual de recusa real nos dois modos ficou adiado pelo humano, e o critério segue desmarcado. Página Admin › Resposta: temperatura, top-k, limiar e política em texto, cada mudança numa versão nova do perfil (migração 022); a pergunta proibida vira abstenção com origem `politica`, sem fontes e sem verificador. Sem política, instruções e hashes iguais (F2).
- **SPEC-026** (gestão dos modelos no Admin): **concluída** em 2026-10-28, em [`finalizadas/`](../specs/finalizadas/026-gestao-modelos.md), branch `feat/026-gestao-modelos`, [PR #44](https://github.com/gabriel04alves/rag-fabrica/pull/44) pronto para revisão. Verificada em `e2510e5` (1.269 testes, 9 contratos, passo manual em [`testes-manuais/026-gestao-modelos.md`](../testes-manuais/026-gestao-modelos.md) aprovado) e revisada em `790599b`: sem ajuste de código, quatro pendências novas ou reduzidas (mapa na rodada, gerador final, modelo da consulta e das etapas, RF09 na skill). Desvios na spec: a composição passou os provedores já na tarefa 4, e o modo simples passou a receber o `fallback`. Antecipada pelo humano, antes da avaliação. O [ADR-0018](../adr/0018-geracao-com-fallback-entre-provedores.md) e o [ADR-0028](../adr/0028-cadeia-de-modelos-por-papel.md) foram validados contra o RAG agêntico e aceitos: o mapa papel → cadeia `provedor:modelo` vai para o perfil versionado (migração 021), o `.env` só semeia a primeira versão com mapa, o `Responder` lê o mapa uma vez por pergunta e aceita uma versão fixada para a rodada, e a página Admin › Modelos cria a versão seguinte. Oito tarefas.
- **SPEC-043** (ramos principais e em andamento): **concluída** em 2026-10-27, em [`finalizadas/`](../specs/finalizadas/043-ramos-principais-e-em-andamento.md), branch `feat/043-ramos-principais-e-em-andamento`, [PR #43](https://github.com/gabriel04alves/rag-fabrica/pull/43) pronto para revisão. Verificada em `7994846` e revisada em `7e479b2`: sem ajuste de código; o passo manual ficou adiado pelo humano (pendência), e o `feature/new-version` fora do índice foi aceito como delimitação. Antecipada pelo humano: a plataforma vem antes dos mecanismos de avaliação. [ADR-0027](../adr/0027-ramos-principais-e-em-andamento.md) aceito, e o ADR-0017 substituído em parte. Classe do ramo no domínio (`classificar_ramos`), seleção dos arquivos na ingestão (o expurgo vem do `substituir`), `classe` e `no_indice` em `repositorios_ramos` (migração 020), metadado `em_andamento` (filtrado com `$ne`, que casa as collections antigas), ramos nos commits e PRs, busca em duas etapas nos dois modos, rótulo e nota fixa "em andamento", aviso `fora_do_indice`, `--estimar` com os textos poupados e a página de repositórios. 1.220 testes (as 5 falhas conhecidas do Windows), 9 contratos.
- **SPEC-044** (ramo nomeado na pergunta): **concluída** em 2026-10-26, em [`finalizadas/`](../specs/finalizadas/044-ramo-nomeado-na-pergunta.md), integrada à `dev` pelo PR #42. Reconhecimento do ramo no núcleo (pergunta e reescrita), filtro `ramo` só sobre os chunks de arquivo, citação pela ponta do ramo pedido, aviso de onde o conteúdo está sem LLM, `consultas.ramo` e `ramo_situacao` (migração 019); o nome do ramo sai do texto do embedding com o filtro ativo (tarefa 8). Verificada em `c0e5b76` (1.179 testes, 9 contratos, passo manual nos dois modos) e revisada: duas pendências (pergunta sobre ramo no golden; A3 e o ramo no modo simples).
- **SPEC-042** (modelos por papel no modo agêntico): **concluída** em 2026-10-25, em [`finalizadas/`](../specs/finalizadas/042-modelos-por-agente.md), branch `feat/042-modelos-por-agente`, [PR #41](https://github.com/gabriel04alves/rag-fabrica/pull/41) pronto para revisão. Cadeia de modelos por papel no `.env` (`RAG_MODELO_<PAPEL>` acima do nível), fallback só na sobrecarga com cada tentativa no teto, sem fallback na avaliação ([ADR-0028](../adr/0028-cadeia-de-modelos-por-papel.md), Proposto), depurador com a etapa `sobrecarga`. Medida com 16 perguntas em dois mapas e 4 no mapa L (orquestrador na Gemini, correção da verificação) ([`analise-modelos.md`](../arquitetura/analise-modelos.md)): o humano julgou o mapa G melhor; a recomendação é o mapa G com cadeias e o compositor na Groq, porque o `gemini-3.6-flash` tem cerca de 20 chamadas por dia. O fallback foi visto com provedores reais (consulta 52). Achados: o modelo do perfil (20 por dia) não aguenta Base e RAG simples na rodada; a renumeração das citações estraga colchetes dentro de código (pendências). O contêiner do Compose roda o código da branch; o `.env` local voltou ao de antes da medida.
- **SPEC-039** (modo multiagente, spin-off): **concluída** em 2026-10-25, em [`finalizadas/`](../specs/finalizadas/039-modo-multiagente.md), branch `feat/039-modo-multiagente`, [PR #38](https://github.com/gabriel04alves/rag-fabrica/pull/38) pronto para revisão. Implementação própria no núcleo (`aplicacao/multiagente/`): orquestrador (plano em JSON), quatro especialistas por classe em paralelo com busca filtrada por `tipo_fonte`, compositor com `[n]` e `[geral]` e estilo didático, verificador com uma revalidação; teto de 9 chamadas (`aplicacao/chamadas.py`); modo simples em `aplicacao/simples.py`, sem mudança de comportamento. `GeradorOpenAICompativel` (Groq, Ollama) e `RAG_MODELO_LEVE`, `MEDIO`, `FORTE`; flag `MODO_MULTIAGENTE` ligada por padrão. Migração 018. Selo "conhecimento geral" no chat. Modo desenvolvedor: interruptor do admin e depurador ao vivo no chat. Verificada em `bf617ad` (1.096 testes, 9 contratos, integração da Groq ok) e revisada academicamente em `29164ac`, sem ajuste de código. Passo manual feito, com uma limitação: perguntas que nomeiam o ramo `dev` saem como abstenção errônea (tratada na [SPEC-043](../specs/backlog/043-ramos-principais-e-em-andamento.md)). [ADR-0025](../adr/0025-modo-multiagente-implementacao-propria.md) e [ADR-0026](../adr/0026-resposta-aberta-com-atribuicao-de-origem.md) seguem Propostos.
- **SPEC-025** (linha do tempo e perguntas de histórico): concluída em 2026-10-25 e em [`finalizadas/`](../specs/finalizadas/025-linha-do-tempo.md), [PR #36](https://github.com/gabriel04alves/rag-fabrica/pull/36) pronto para revisão. `TipoFonte.LINHA_DO_TEMPO` (A3, por regras e sem LLM, em períodos que cabem num chunk), `data` nos ativos A3, no Chroma e na fonte salva, `closedAt` e `mergedAt` na GraphQL, trechos A3 em ordem de data só no contexto e regra fixa nas `INSTRUCOES` (hash novo). 946 testes, 8 contratos. Passo manual (consulta 55): cobre 2024-03 a 2025-11, cita a linha do tempo, o link do período filtra no GitHub. Limitação aceita pelo humano: em "Qual o histórico do projeto?" a busca não a traz (9º lugar, por 0,001); sem contexto fixo ([passo manual](../testes-manuais/025-linha-do-tempo.md)). A revisão abriu três pendências: contagem em todos os ramos contra o link do ramo padrão, a linha do tempo na A3 e na ablação, e perguntas de histórico no golden.
- **SPEC-032** (embedder local): concluída em 2026-10-25 e em [`finalizadas/`](../specs/finalizadas/032-embedder-local.md), [PR #35](https://github.com/gabriel04alves/rag-fabrica/pull/35) pronto para revisão. EmbeddingGemma 2 (padrão) e Harrier-0.6b em CPU e fp32, escolhidos por `RAG_EMBEDDER`; revisão dos pesos no nome da collection e em `consultas` (migração 017); `rag-worker reindexar` refaz tudo da camada bruta. Entrou o `torchvision` (o processador do EmbeddingGemma 2 o exige). Passo manual feito: `fabricaTransparencia` em 3 min 12 s (EmbeddingGemma 2) e 6 min 37 s (Harrier), resposta com fontes, também no Compose. 918 testes (mais 3 de `integracao`), 8 contratos. As collections do Gemini ficaram para a SPEC-033. Verificada e revisada em 2026-10-25; a tarefa 10 da revisão (embedder local no `AGENTS.md` e na skill) foi concluída. Próximo: `/verificar` e `/revisar` de novo.
- **SPEC-038** (mapa do repositório na ingestão): concluída em 2026-10-24 e em [`finalizadas/`](../specs/finalizadas/038-mapa-repositorio.md). Retomada com o replanejamento pedido pelo humano: o mapa de cada repositório do escopo vai para o contexto de toda resposta com evidência (`IndiceVetorial.mapa`), sem contar como evidência nem entrar em `consultas.trechos`, e a regra do diagrama foi para as `INSTRUCOES`, sem o gatilho `pede_diagrama` da SPEC-019. Passos manuais repetidos (consultas 48 a 52): diagrama com citação ao mapa; as três de "por quê" citam as mesmas fontes A3. 884 testes, 7 contratos. O hash das `INSTRUCOES` mudou.
- **SPEC-030** (revisão de estilo e usabilidade da interface): concluída em 2026-10-22 e em [`finalizadas/`](../specs/finalizadas/030-usabilidade-interface.md). O [PR #32](https://github.com/gabriel04alves/rag-fabrica/pull/32) está pronto para revisão. Verificada em `91128af` (880 testes, 7 contratos) e revisada: sem ajuste de código, uma pendência nova (medida de usabilidade). As tarefas 10 a 18 vieram da revisão do humano (R1 a R15) e da auditoria com a `ui-ux-pro-max` (U1 a U9).
  - Navegação na barra lateral, como nas interfaces de chat conhecidas: "Configurações" no topo, com as páginas de admin à vista (fora do chat, abaixo de "Voltar ao chat"), conversas com busca e cabeçalhos de data no meio, menu da conta (Perfil, Sair) no fim. Inventário e Repositórios numa página só; campos de edição gravam ao mudar; ícone em todo rótulo; "—" nas células vazias; fontes do chat recolhidas; tema da barra lateral com contraste testado. Capturas em `docs/capturas/030/revisao/`. Suíte: 880 testes verdes.
  - Doze telas, não cinco: a auditoria com as skills `developing-with-streamlit` e `ui-ux-pro-max` decide a disposição, a ordem, a largura e o agrupamento dos elementos, e as convenções vão para `docs/arquitetura/interface.md`.
  - Tema em `src/rag_fabrica/app/.streamlit/config.toml`, ao lado do script principal, para entrar na imagem; contraste testado a partir do arquivo nos modos claro e escuro. Sem ADR nem dependência nova.
  - A confirmação por `st.dialog` foi descartada: o `AppTest` não alcança o botão do diálogo depois do rerun.
- **SPEC-022** (permissão por projeto, ADR-0016) foi concluída em 2026-10-21 e está em [`finalizadas/`](../specs/finalizadas/022-permissao-projeto.md). O [PR #31](https://github.com/gabriel04alves/rag-fabrica/pull/31) está pronto para revisão.
  - Verificada em `33a906e` (823 testes, 7 contratos e os passos manuais de Admin › Projetos e de dois usuários) e revisada: sem ajuste de código; a pendência da skill sobre a permissão por projeto segue aberta.
  - Projeto aberto ou restrito, com `projetos_usuarios` (migração 16) editada só pelo admin. A conferência fica em `IniciarConversa`, `AbrirConversa`, `Perguntar` e `AbrirDocumento`, a cada chamada; o `responder` não mudou (RF19), e um contrato impede o app de importá-lo.
- **SPEC-019** (diagramas mermaid nas respostas) foi concluída em 2026-10-21 e está em [`finalizadas/`](../specs/finalizadas/019-mermaid.md). O [PR #29](https://github.com/gabriel04alves/rag-fabrica/pull/29) está pronto para revisão.
  - Verificada em `1b50422` (797 testes, 6 contratos e o passo manual do diagrama no app) e revisada: sem ajuste de código, três pendências novas (nota do diagrama e fidelidade, diagrama no golden e nas métricas, mapa do repositório).
  - Gatilho fixo por termos de estrutura ou fluxo (`pede_diagrama`), nota didática no conteúdo do prompt (as `INSTRUCOES` não mudam), conferência do diagrama em `dominio/resposta/diagramas.py`, citações só fora dos blocos mermaid e `st.mermaid_chart` no chat, com o inválido como código.
- **SPEC-018** (feedback nas respostas) foi concluída em 2026-10-21 e está em [`finalizadas/`](../specs/finalizadas/018-feedback.md). O [PR #26](https://github.com/gabriel04alves/rag-fabrica/pull/26) está pronto para revisão.
  - Verificada em `dd4e2d9` (747 testes, 6 contratos e o passo manual de votar, comentar, trocar, desmarcar e reabrir) e revisada duas vezes.
  - Cada resposta do chat, inclusive a abstenção, tem o polegar e um comentário opcional. O voto fica na tabela `feedback` (migração 15), ligado à consulta, com o id pseudônimo; o núcleo confere o dono e mascara o comentário. O termo de consentimento está na versão 2, e todos aceitam de novo.
  - A revisão acadêmica pediu a tarefa 7: o Admin › Painel mostra as respostas avaliadas, a taxa de votos positivos e quantas têm comentário, sem o texto do comentário nem quem votou. O comentário livre, só com segredos mascarados, foi aceito como delimitação.
- **SPEC-002** (inventário da organização e projetos) foi concluída em 2026-10-18 e está em [`finalizadas/`](../specs/finalizadas/002-inventario-projetos.md). O [PR #5](https://github.com/gabriel04alves/rag-fabrica/pull/5) está pronto para revisão.
  - Verificada: 179 testes, 6 contratos do import-linter e o inventário real dos 46 repositórios da `fabricadesoftware-ifc`, com as pontas de 576 ramos.
  - Revisada três vezes; as decisões abriram pendências para o orientador (classe A3 fraca), para o ADR-0017 (todos os ramos) e para o acesso do token aos privados.
- **SPEC-001** (fatia vertical) foi concluída e integrada à `dev` (PR #3), assim como o roadmap revisado (PR #4).
- O código fica em `src/rag_fabrica/`: domínio, portas, aplicação (`ingerir`, `responder`), adaptadores (git, GitHub, Chroma, Gemini, SQLite), composição, app Streamlit e o worker `rag-worker`.

## Próximo passo

`/implementar` da SPEC-057, na ordem das tarefas, com o RAGAS (tarefas 12 e 13) como corte se faltar prazo. Antes do julgamento real, o humano confere no console da Groq a cota do `llama-3.3-70b-versatile` e decide entre o plano Developer e o plano B. A 052 segue em paralelo. A SPEC-058 começa com o fechamento do formulário do estudo (cerca de 2026-12-01): primeiro a cópia do Chroma e do `catalogo.db` do Fabroku, antes de qualquer reingestão. Nenhum deploy no Fabroku durante a semana de teste. Seguem com o humano: o aceite dos ADR-0032 a 0035, os provedores para projeto restrito, a revogação do primeiro token do GitHub colado no chat e o 401 na ingestão do `Fabroku_BackEnd`, que bloqueia a 058 se continuar.

## Prazos conhecidos

- 2026-10-21 (era 2026-10-18): marco Fatia vertical (uma pergunta de "por quê" respondida com citação; catálogo com contagem por classe).
- 2026-10-25: data-limite para o núcleo fechar (fechado em 2026-10-20, `v0.2.0`). A busca híbrida passou para o marco Melhoria das respostas (roadmap de 2026-10-22).
- 2026-10-26: marco Melhoria das respostas (entregas F1 antes do congelamento do índice).
- 2026-10-28: marco Lapidação do RAG agêntico (SPEC-042 e 044; depois disso, índice, perfil e modelos congelam).
- Cerca de 2026-12-01: fechamento do formulário do estudo com os membros da Fábrica; início da SPEC-058 (roadmap de 2026-11-22, segundo).
- Cerca de 2026-12-05 (era 2026-11-08, a confirmar com o orientador): marco Avaliação, com o resultado naturalístico (questionário e registros de uso) e o técnico (golden de 50 perguntas em Painel e Fabroku, quatro configurações, rodada única).
- Texto final com o orientador: era meados de novembro; a nova data fica com o orientador.

## Histórico

| Data | Marco |
| --- | --- |
| 2026-10-04 | Especificação do artefato escrita |
| 2026-10-14 | Estrutura `docs/` criada para o desenvolvimento com agentes |
| 2026-10-14 | Guia de uso das skills de `.claude/skills/` adicionado ao `AGENTS.md` |
| 2026-10-14 | Codex retirado dos documentos; ADR-0013 proposto para substituir o 0006 |
| 2026-10-14 | Repositório publicado no GitHub (privado) |
| 2026-10-14 | Fluxo de entrega por commands, GitFlow e revisão acadêmica documentados; ADR-0014 proposto |
| 2026-10-14 | Roadmap planejado: 21 entregas, da fatia vertical (SPEC-001) ao bônus (SPEC-021) |
| 2026-10-18 | Pendências da primeira indexação fechadas: ADRs 0007 a 0012 aceitos; ADR-0015 (nomes da taxonomia) e ADR-0016 (permissão por projeto) |
| 2026-10-18 | SPEC-001 (fatia vertical) planejada e aprovada |
| 2026-10-18 | SPEC-001: tarefas concluídas (scaffold, fronteiras, CI, ingestão, `responder`, chat) |
| 2026-10-18 | SPEC-001 concluída |
| 2026-10-18 | Roadmap revisado: SPEC-003 antes da 002, Fatia vertical em 2026-10-21, SPEC-022 e 023 novas |
| 2026-10-18 | SPEC-002 (inventário e projetos) planejada e aprovada, antes da SPEC-003 |
| 2026-10-18 | SPEC-002: tarefas concluídas (domínio, SQLite, portas, casos de uso, GitHub, worker, páginas de admin) |
| 2026-10-18 | SPEC-002 verificada (inventário real de 46 repositórios) e revisada; ADR-0017 (todos os ramos) proposto |
| 2026-10-18 | SPEC-002: tarefas da revisão concluídas (ramos, SHA, repositório vazio) |
| 2026-10-18 | SPEC-002: segunda verificação (ramos e SHA no inventário real) e segunda revisão, com uma tarefa nova (ponta de cada ramo) |
| 2026-10-18 | SPEC-002: tarefa da segunda revisão concluída (ponta de cada ramo e CSV dos ramos) |
| 2026-10-18 | SPEC-002: terceira verificação (pontas dos ramos reproduzem as contagens) e terceira revisão, sem ajustes |
| 2026-10-18 | SPEC-002 concluída |
| 2026-10-18 | Roadmap revisado: ADR-0017 aceito, SPEC-024 (todos os ramos) depois da 003; ajustes nas 003, 004, 005 e 015 |
| 2026-10-18 | SPEC-003 (ingestão completa) planejada e aprovada |
| 2026-10-18 | SPEC-003: tarefas concluídas (domínio, segredos, classificação, commits, issues e PRs, prata, citação, worker) |
| 2026-10-18 | SPEC-003 verificada: oito critérios passaram; a ingestão real falhou na cota de embeddings |
| 2026-10-18 | SPEC-003: segunda verificação, mesma falha (cota de embeddings); índice do `fabricaTransparencia` ainda é anterior à SPEC-003 |
| 2026-10-18 | SPEC-003: tarefa 11 concluída (espera da cota de embeddings no 429) |
| 2026-10-18 | SPEC-003 verificada: todos os critérios passaram (terceira rodada, `fabricaTransparencia` com 155 chunks da classe A3) |
| 2026-10-18 | SPEC-003 revisada: sem ajustes; pendências novas (data de coleta, cota diária) e dado da classe A3 levado ao orientador |
| 2026-10-18 | Roadmap revisado: SPEC-025 (linha do tempo e perguntas de histórico) nova; SPEC-008 com a autoria de commits, PRs e revisões pelo handle |
| 2026-10-18 | SPEC-003 concluída |
| 2026-10-18 | Roadmap revisado: SPEC-026 (modelos de geração com fallback para a Groq) e SPEC-027 (provedor de embeddings trocável: Mistral e Ollama) novas, depois da 006; ADRs 0018 e 0019 propostos; o modelo sai da SPEC-017, e a SPEC-023 reaproveita o perfil de indexação |
| 2026-10-18 | Tag `v0.1.0` na `main` (PR #9): marco Fatia vertical |
| 2026-10-18 | SPEC-024 (arquivos de todos os ramos) planejada e aprovada |
| 2026-10-18 | SPEC-024: tarefas concluídas (domínio, leitura por ramo, prata, embedding deduplicado, Chroma, SQLite, worker, docs e custo medido) |
| 2026-10-18 | SPEC-024: troca para o `gemini-embedding-2` (ADRs 0020 e 0021 aceitos), segunda verificação com todos os critérios e revisão acadêmica com a tarefa 13 |
| 2026-10-18 | SPEC-024 concluída |
| 2026-10-18 | Roadmap revisado: SPEC-028 (gestão dos projetos) e SPEC-029 (acompanhamento da indexação) novas, no Núcleo |
| 2026-10-18 | SPEC-028 (gestão dos projetos) planejada e aprovada |
| 2026-10-18 | SPEC-028: tarefas concluídas (porta, SQLite, casos de uso, página de admin, docs) |
| 2026-10-18 | SPEC-028 verificada e revisada, sem ajustes |
| 2026-10-18 | SPEC-028 concluída |
| 2026-10-18 | SPEC-005 (gestão dos repositórios) planejada e aprovada |
| 2026-10-18 | SPEC-005: tarefas concluídas (domínio, SQLite, Chroma, portas, casos de uso, worker, composição, página Admin › Repositórios e docs) |
| 2026-10-18 | SPEC-005 concluída, com o passo manual de Reindexar e Sincronizar herdado pela SPEC-006 |
| 2026-10-19 | SPEC-006 (perfil versionado e registro de consultas) planejada e aprovada |
| 2026-10-19 | SPEC-006: tarefas 1 a 9 concluídas (perfil, portas, SQLite, casos de uso, `responder`, pseudônimo, composição, chat e docs) |
| 2026-10-19 | SPEC-006 verificada (374 testes, passo manual da SPEC-005 com o `fabricaNeeds_backEnd`) e revisada, sem ajustes; quatro pendências novas |
| 2026-10-19 | SPEC-006 concluída |
| 2026-10-19 | SPEC-007 concluída |
| 2026-10-19 | Roadmap revisado: SPEC-029 para Complementos, SPEC-026 e 027 para Avaliação, critérios de calibração e de registro nas SPEC-004 e 010 |
| 2026-10-20 | SPEC-008 verificada (passo manual pendente) e revisada, sem ajustes |
| 2026-10-20 | SPEC-008 concluída |
| 2026-10-20 | SPEC-029 (acompanhamento da indexação) planejada e aprovada, com o progresso também na CLI |
| 2026-10-20 | SPEC-029: tarefas concluídas (domínio, fila e migração 11, `Ingerir`, execução, fronteira, CLI, página e docs) |
| 2026-10-20 | SPEC-029 concluída: verificada (493 testes em disco Linux), revisada sem ajustes e encerrada com os passos manuais em `testes-manuais/` |
| 2026-10-20 | SPEC-013 concluída: verificada duas vezes (a segunda sem o texto da pergunta no painel), revisada sem ajustes e com a decisão do objetivo 6 levada ao orientador |
| 2026-10-20 | Roadmap revisado: SPEC-030 (revisão de estilo e usabilidade) nova; SPEC-010 dividida, com a SPEC-031 (métricas sem juiz); SPEC-004 para Avaliação; SPEC-026 e 027 para Complementos |
| 2026-10-20 | SPEC-009 concluída: entrega com Docker Compose; marco Núcleo fechado |
| 2026-10-20 | Tag `v0.2.0` na `main` (PR #23): marco Núcleo |
| 2026-10-20 | SPEC-014 (login Google, papéis e consentimento) planejada e aprovada, sem depender da pendência do CEP |
| 2026-10-20 | SPEC-014: tarefas concluídas (domínio, `usuarios`, `Entrar`, segredos mascarados, composição, lançador `st.App`, sessão, Usuários, Minha conta, Compose e docs) |
| 2026-10-21 | SPEC-014 concluída |
| 2026-10-21 | SPEC-016 (documentos por upload) planejada e aprovada; pendência do RF04 fechada com as classes A2 e A4 (ADR-0022 proposto) |
| 2026-10-21 | SPEC-016: tarefas concluídas (domínio, portas, SQLite, extrator, Chroma, casos de uso, worker, `responder`, composição, interface e docs) |
| 2026-10-21 | SPEC-016: mudanças do humano concluídas (vários documentos, descrição, versão nova, Admin › Documentos e remoção) |
| 2026-10-21 | SPEC-016 verificada duas vezes e revisada; pendências novas (congelamento, permissão e cota) e a classe A4 levada ao orientador |
| 2026-10-21 | SPEC-016 concluída |
| 2026-10-21 | SPEC-018 (feedback nas respostas) planejada e aprovada; termo de consentimento na versão 2 por decisão do humano |
| 2026-10-21 | Roadmap revisado: SPEC-032 (embedder local), 033 (não regressão), 034 (revisão da arquitetura) e 035 (FastAPI) novas; SPEC-027 reescrita; ADR-0023 proposto |
| 2026-10-21 | SPEC-018: tarefas concluídas (domínio, SQLite, casos de uso, chat, termo na versão 2 e docs) |
| 2026-10-21 | SPEC-018 verificada e revisada duas vezes; o painel passou a mostrar as avaliações (tarefa 7) |
| 2026-10-21 | SPEC-018 concluída |
| 2026-10-21 | Roadmap revisado: SPEC-036 (roteamento de consultas) e 037 (ablação) novas no Bônus, de prioridade baixa e primeiras no corte; coluna `fonte_esperada` na SPEC-004 |
| 2026-10-21 | SPEC-019 (diagramas mermaid nas respostas) planejada e aprovada |
| 2026-10-21 | SPEC-019: tarefas concluídas (domínio, gatilho do prompt, citações, chat e docs) |
| 2026-10-21 | SPEC-019: tarefa 6 (nota do diagrama didática, com estrutura parcial), pedida pelo humano |
| 2026-10-21 | SPEC-019 verificada e revisada; três pendências novas |
| 2026-10-21 | SPEC-019 concluída |
| 2026-10-21 | Roadmap revisado: SPEC-038 (mapa do repositório) nova, no marco Avaliação, antes da SPEC-010 |
| 2026-10-21 | SPEC-022 (permissão por projeto) planejada e aprovada |
| 2026-10-21 | SPEC-022: tarefas concluídas (domínio, migração 16, casos de uso, conferência, contrato, interface, docs) |
| 2026-10-21 | SPEC-022 verificada e revisada |
| 2026-10-21 | SPEC-022 concluída |
| 2026-10-22 | SPEC-030 concluída: tema, navegação na barra lateral, Repositórios com o inventário, gravar ao mudar |
| 2026-10-22 | Roadmap revisado: ferramenta (F1, F2) separada do método de avaliação (M); marco Melhoria das respostas (2026-10-26) com as SPEC-038, 032, 025 e 020 (flag `BUSCA_HIBRIDA`); golden em paralelo |
| 2026-10-22 | SPEC-038 (mapa do repositório) planejada e aprovada |
| 2026-10-24 | SPEC-038 concluída (mapa no contexto de toda resposta e diagrama sem gatilho) |
| 2026-10-25 | SPEC-032 concluída: embedder local (EmbeddingGemma 2, Harrier) e `rag-worker reindexar`; verificada e revisada duas vezes |
| 2026-10-25 | SPEC-025 (linha do tempo e perguntas de histórico) planejada e aprovada |
| 2026-10-25 | SPEC-025 concluída: linha do tempo por regras (A3), datas nos trechos A3 e resumo cronológico; verificada, revisada, com a limitação da busca aceita e três pendências |
| 2026-10-25 | Roadmap revisado: modo multiagente (SPEC-039) no lugar do roteamento (SPEC-036, abandonada); SPEC-037 vira a ablação do modo multiagente; `fonte_esperada` sai da SPEC-004 |
| 2026-10-25 | SPEC-039 (modo multiagente, spin-off) planejada e aprovada; ADR-0025 proposto |
| 2026-10-25 | SPEC-039: tarefas concluídas (domínio, portas, adaptadores Groq e Ollama, estratégias, orquestrador, especialistas, compositor, verificador, registro, chat, composição, contrato, docs e skill) |
| 2026-10-25 | SPEC-039 concluída: verificada em `bf617ad` e revisada academicamente em `29164ac`, com a limitação do ramo `dev` (SPEC-043); PR #38 pronto para revisão |
| 2026-10-25 | Roadmap revisado para o RAG agêntico: modo agêntico como artefato avaliado (SPEC-010 com cinco configurações, 037 compara os modos), marco Lapidação (042 e 044, nova), 043 dividida, 026 reescrita, 020 ao Bônus, SPEC-045 nova e Avaliação proposta para 2026-11-05 |
| 2026-10-25 | Tag `v0.3.0` na `main` (PR #40): release da `dev` com o roadmap do RAG agêntico |
| 2026-10-25 | SPEC-042 (modelos por papel) planejada e aprovada; ADR-0028 proposto |
| 2026-10-25 | SPEC-042 concluída: verificada em `c6375a0` e revisada em `f2ceec2`, com duas pendências para a SPEC-010 (gerador final e mapa na rodada) |
| 2026-10-26 | SPEC-044 (ramo nomeado na pergunta) planejada e aprovada |
| 2026-10-26 | SPEC-044 concluída |
| 2026-10-26 | SPEC-043 (ramos principais e em andamento) planejada e aprovada; ADR-0027 aceito |
| 2026-10-27 | SPEC-043 concluída: verificada em `7994846` e revisada em `7e479b2`, com o passo manual adiado e três pendências novas |
| 2026-10-27 | SPEC-026 (gestão dos modelos no Admin) planejada e aprovada; ADR-0018 e ADR-0028 aceitos |
| 2026-10-28 | SPEC-026 concluída: verificada em `e2510e5` e revisada em `790599b`, com o mapa de modelos por papel no perfil versionado e quatro pendências; PR #44 pronto para revisão |
| 2026-10-30 | SPEC-017 concluída: verificada em `7b85a72` e revisada em `c278307`, com o passo manual adiado e quatro pendências; PR #45 pronto para revisão |
| 2026-10-30 | Roadmap revisado: ADR-0029 proposto (conexões com provedores cifradas no SQLite), com as diretivas da implementação; o rascunho da SPEC-046 foi absorvido nele e não entra no roadmap |
| 2026-10-30 | SPEC-015 concluída: verificada em `65a6936` e revisada duas vezes, com o passo manual adiado; PR #47 pronto para revisão |
| 2026-10-30 | Roadmap revisado (segundo) para a fase de finalização: RAG agêntico como núcleo, sem comparação entre os modos; SPEC-047 (explicabilidade), 048 (polimento) e 049 (capacidade de ingestão) novas; 004, 010, 011, 012, 031, 034, 035 e 045 reescritas; 020, 021, 023, 027, 033, 037 e 040 abandonadas e, com a 036, na pasta nova `abandonadas/` |
| 2026-10-30 | Tag `v0.4.0` na `main` (PR #48): release da `dev` com as SPEC-042, 044, 043, 026, 017 e 015 |
| 2026-10-30 | SPEC-045 aprovada: branch apoiada nos três commits da skill nova (KM do IT-CMF, ADR-0030 Proposto); o plano acrescenta o alinhamento do restante dos documentos |
| 2026-10-30 | SPEC-045 concluída: verificada em `e1318e2` e revisada; ADR-0030 segue Proposto, com pendência aberta; PR #50 pronto para revisão |
| 2026-10-30 | SPEC-050: quatro tarefas de implementação concluídas; login, disposição do depurador, acabamento e documentação; próxima etapa `/verificar` |
| 2026-10-30 | SPEC-050 planejada e aprovada por solicitação do humano; login e depurador, com Codex como apoio adicional (ADR-0031 Proposto) |
| 2026-10-30 | SPEC-050 concluída: verificada em `48810de` e revisada; depurador fora da entrega, com pendência aberta; PR #51 pronto para revisão |
| 2026-10-31 | SPEC-049 planejada e aprovada; absorveu a SPEC-047 (Parte B) e foi antecipada antes da 048 por pedido do humano |
| 2026-11-01 | SPEC-049 concluída: verificada e revisada duas vezes, com as tarefas 23 e 24 da revisão |
| 2026-11-01 | SPEC-051 concluída, no mesmo PR da 049 |
| 2026-11-01 | SPEC-034 (revisão da arquitetura) antecipada, planejada em fases, com contextos e estrutura híbrida, e aprovada |
| 2026-11-01 | SPEC-034: tarefas 1 a 20 concluídas; próxima etapa `/verificar` |
| 2026-11-02 | SPEC-034 concluída: núcleo em seis contextos, regras R1 a R17 conferidas por 16 contratos e 15 guardas, catraca vazia, ADR-0032 Proposto (PR #53) |
| 2026-11-02 | Roadmap revisado: Postgres e armazenamento de objetos avaliados e deixados como trabalhos futuros; SPEC-053 (registro do armazenamento de dados) no backlog |
| 2026-11-02 | SPEC-053 concluída: `docs/arquitetura/dados.md` registra onde cada dado vive, para que serve e quem o usa (PR #55) |
| 2026-11-02 | Tag `v0.5.0` na `main` (PR #56): release da `dev` com as SPEC-045, 050, 049, 034 e 053 |
| 2026-11-03 | Roadmap revisado: SPEC-054 (implantação no Fabroku) nova e ADR-0033 proposto; SPEC-034 registrada como feita antes da rodada; 048 antes da 052 |
| 2026-11-03 | SPEC-054 aprovada: implantação no Fabroku, com o app e as variáveis configurados pelo agente pela CLI |
| 2026-11-04 | SPEC-055 concluída: só repositórios indexados no vínculo do projeto (PR #61) |
| 2026-11-04 | SPEC-054 concluída: `Procfile`, guia de operação do Fabroku, CPU do worker no painel e horários no fuso de São Paulo (PR #58) |
| 2026-11-04 | Tag `v0.6.0` na `main` (PR #59): release da `dev` com a SPEC-054; primeira versão no Fabroku e versão das entrevistas qualitativas |
| 2026-11-22 | Roadmap revisto: SPEC-056 (compartilhamento de conversas por link interno, só leitura, revogável e com continuação), antecipada antes do fluxo de avaliação |
| 2026-11-22 | SPEC-056 concluída (PR #64): conversa compartilhada por link interno e exportação em JSON; RF20 e ADR-0034 (Proposto) |
| 2026-11-22 | Roadmap revisto (segundo): golden de 50 perguntas em Painel e Fabroku; SPEC-057 e 058 absorvem as SPEC-004, 010, 031 e 011; SPEC-048 abandonada; avaliação com resultado naturalístico e técnico; marco Avaliação em cerca de 2026-12-05 |
| 2026-11-22 | Tag `v0.7.0` na `main` (PR #65): release da `dev` com as SPEC-055 (e o hotfix) e 056 e o roadmap de 2026-11-22 |
| 2026-11-22 | SPEC-057 aprovada: avaliação implementada contra saídas falsas; Base com o gerador do compositor, linha do tempo fora do sem A3, juiz no Llama 3.3 70B da Groq (ADR-0035) |
