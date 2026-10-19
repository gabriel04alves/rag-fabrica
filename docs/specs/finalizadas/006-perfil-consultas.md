# SPEC-006: Perfil versionado e registro de consultas

- **Status:** Concluída (2026-10-19)
- **Tipo:** feat
- **Requisitos:** RF16, RF09 (só a versão do perfil), RNF03, RNF04, RNF09
- **CBBs:** C4, Suporte
- **ADRs relacionados:** ADR-0005, ADR-0008
- **Depende de:** SPEC-001
- **Marco:** Núcleo (2026-10-25)
- **Branch:** `feat/006-perfil-consultas`
- **PR:** [#15](https://github.com/gabriel04alves/rag-fabrica/pull/15)

## Objetivo

O `responder` passa a ler a configuração de um perfil versionado (modelo gerador, temperatura, top-k e limiar de abstenção), e toda consulta fica registrada com o que a avaliação e a analítica de uso (C4) precisam. A reprodutibilidade vale desde a primeira consulta.

## Fora do escopo

- Tela para editar o perfil e a política de resposta (SPEC-017); aqui o perfil inicial vem de uma semente, e uma versão nova é criada por caso de uso.
- Escolher o gerador definitivo (`pendência: Gerador`); a semente usa o modelo assumido, marcado com `PENDENTE:`.
- Painel de uso (SPEC-013).
- Definir a meta de latência do RNF09; aqui a latência só é medida.

## Pronto quando

- [x] O perfil fica no SQLite com versões imutáveis; alterar um parâmetro cria a versão seguinte e nunca sobrescreve a anterior (teste).
- [x] O `responder` usa o modelo, a temperatura, o top-k e o limiar da versão ativa do perfil (teste com portas falsas). Aqui o limiar só descarta trechos acima da distância; a mensagem de abstenção e a calibração do limiar são da SPEC-007.
- [x] Toda resposta gera uma linha em `consultas` com pergunta, escopo, ativos e classes recuperados, versão do perfil, modelo, latência e tokens (RF16, RNF03, RNF09, teste).
- [x] `consultas` registra o embedder que gerou o índice consultado e, em cada trecho recuperado, o ramo citado e o blob, além do SHA (RNF03; revisão da SPEC-024, que trocou o modelo de embedding e passou a ingerir todos os ramos). A versão do perfil de indexação vem da SPEC-027 (ADR-0019) (teste).
- [x] As consultas feitas depois de uma versão nova do perfil registram essa versão (teste).
- [x] `consultas` guarda um id pseudônimo do usuário, nunca o e-mail (RNF04, teste).
- [x] `consultas` guarda também o texto da resposta e as fontes citadas. Uma falha de geração vira uma linha com o erro, sem resposta, em vez de não deixar registro (C4, objetivo 6; vindo da revisão da SPEC-001, teste).
- [x] Os critérios "Reindexar" e "Sincronizar" da SPEC-005 passam no passo manual com o worker real, com o resultado na Verificação desta spec (pendência herdada).
- [x] `uv run lint-imports` passa (RNF01).
- [x] Testes passam.

## Plano

### Decisões do plano

| Ponto | Escolha | Motivo |
| --- | --- | --- |
| Onde fica o nome do modelo | No perfil (SQLite). A semente da versão 1 vem do `GEMINI_MODELO_GERADOR` do `.env`, lido só pela composição; depois disso o `.env` não muda o perfil | ADR-0021: modelo é configuração, nunca constante no núcleo |
| Porta `Gerador` | `gerar(instrucoes, conteudo, parametros)` recebe modelo e temperatura a cada chamada e devolve `Geracao(texto, tokens_entrada, tokens_saida)`; sai a propriedade `modelo` | O perfil ativo é lido a cada pergunta, e a versão nova vale sem reiniciar o app; os tokens vêm do `usage_metadata` da resposta |
| Imutabilidade | A tabela `perfis` só recebe `INSERT`: gatilhos `BEFORE UPDATE` e `BEFORE DELETE` abortam | RNF03 e regra 6 da skill: versão nunca é sobrescrita, nem por engano |
| Versão ativa | A de maior número | Sem campo "ativo" para manter coerente; voltar a valores antigos é criar uma versão nova com eles |
| Limiar | Trechos com distância acima do limiar são descartados antes da geração; sem nenhum, cai no caminho "sem trechos" que já existe. Semente `2.0` (distância cosseno máxima: não filtra nada), marcada `PENDENTE:` | Cumpre "o `responder` usa o limiar" sem mudar o comportamento atual; a calibração e a mensagem de abstenção ficam com a SPEC-007 (RF14) |
| Id pseudônimo | Porta `Pseudonimizador` e adaptador `PseudonimizadorHmac` (HMAC-SHA256 com sal do `.env`, chave nova `RAG_SAL_PSEUDONIMO`, obrigatória para o app) | RNF04: sem o sal, o id não volta ao e-mail; o sal é segredo e fica no adaptador, como a chave da Gemini (RNF05) |
| Falha | Exceção no embedding da pergunta, na busca ou na geração vira linha em `consultas` com `erro` e sem resposta; depois a exceção segue. O chat mostra `st.error` em vez do traceback | Critério do C4 (objetivo 6): falha também é dado de uso |
| Embedder | `consultas.embedder` guarda `Embedder.nome`; a versão do perfil de indexação fica para a SPEC-027 | ADR-0019 ainda Proposto |

### Módulos tocados

| Camada | Arquivo | Mudança | Serve a |
| --- | --- | --- | --- |
| Domínio | `dominio/perfil.py` (novo) | `Perfil` (versão, modelo, temperatura, top-k, limiar, criado em) e `ParametrosPerfil`, com validação de faixa | RF09, RNF03 |
| Domínio | `dominio/modelos.py` | `Geracao`; `Consulta` ganha usuário, versão do perfil, embedder, resposta, fontes, tokens e erro | RF16, RNF03, RNF04, RNF09 |
| Portas | `portas/__init__.py` | `Perfis` (`ativo`, `criar_versao`, `listar`) e `Pseudonimizador`; `Gerador` muda de assinatura | RNF01 |
| Aplicação | `aplicacao/perfil.py` (novo) | `CriarVersaoPerfil` (exige admin, recusa versão igual à ativa) e `SemearPerfil` (cria a versão 1 se não há nenhuma) | RF09, RF11 |
| Aplicação | `aplicacao/responder.py` | Lê o perfil ativo, aplica top-k e limiar, passa modelo e temperatura ao gerador, recebe o `Usuario`, registra tudo e registra a falha | RF16, RNF03, RNF04, RNF09, RF19 |
| Adaptadores | `adaptadores/sqlite/migracoes/008_perfis_consultas.sql` (nova) | Tabela `perfis` com gatilhos; colunas novas em `consultas` (`usuario`, `perfil_versao`, `embedder`, `resposta`, `fontes`, `tokens_entrada`, `tokens_saida`, `erro`) | RF16 |
| Adaptadores | `adaptadores/sqlite/__init__.py` | `PerfisSqlite`; `registrar_consulta` grava os campos novos e, em cada trecho, `tipo_fonte`, `ramo` e `blob` | RF16, RNF03 |
| Adaptadores | `adaptadores/gemini.py` | `GeradorGemini.gerar` com modelo e temperatura por chamada e tokens do `usage_metadata` | RNF09 |
| Adaptadores | `adaptadores/pseudonimo.py` (novo) | `PseudonimizadorHmac` | RNF04 |
| Composição | `composicao.py` | Lê `RAG_SAL_PSEUDONIMO`, semeia o perfil, monta o `Responder` com `Perfis` e `Pseudonimizador`; expõe `criar_versao_perfil` em `ServicosApp` | RNF05, RF09 |
| Interface | `app/app_pages/chat.py` | Passa `casos.usuario` ao `responder` e mostra a falha com `st.error` | RF16 |
| Docs | `.env.example`, `visao-geral.md`, `aprendizados.md` se houver armadilha | Chave nova e tabela `perfis` | — |

Sem dependência nova: `hmac` e `hashlib` são da biblioteca padrão. Os contratos do import-linter não mudam; os módulos novos ficam nas camadas que já existem. Nenhum ADR novo: as escolhas acima cabem nos ADRs 0005, 0008 e 0021.

### Verificação de cada critério

| Critério | Como |
| --- | --- |
| Versões imutáveis | `tests/adaptadores/test_sqlite_perfis.py`: criar a versão 2 mantém a 1; `UPDATE` e `DELETE` direto em `perfis` levantam erro. `tests/aplicacao/test_perfil.py`: versão igual à ativa é recusada; quem não é admin recebe `AcessoNegado` |
| `responder` usa o perfil | `test_responder.py` com `PerfisFalso`: o top-k vai ao índice, trechos acima do limiar não chegam ao gerador, modelo e temperatura chegam ao `GeradorFalso` |
| Linha completa em `consultas` | Teste do `responder` com fakes e teste do SQLite lendo a linha gravada |
| Embedder, ramo e blob | O mesmo teste do SQLite, conferindo a coluna `embedder` e o JSON de `ativos` |
| Versão nova registrada | Duas perguntas com uma versão nova entre elas: `perfil_versao` 1 e 2 |
| Id pseudônimo | A linha não contém o id original; o mesmo id com o mesmo sal dá o mesmo pseudônimo, com outro sal não |
| Resposta, fontes e erro | `GeradorFalso` que levanta: uma linha com `erro`, sem `resposta`, e a exceção propagada |
| Pendência da SPEC-005 | Passo manual da tarefa 10, com a saída do worker na Verificação |
| `lint-imports` e testes | `uv run lint-imports` e `uv run pytest` |

### Riscos

- **Cota da Gemini:** o passo manual herdado depende da cota diária de embedding. Se ela acabar de novo, o passo fica registrado como pendente, como na SPEC-005.
- **Mudança da porta `Gerador`:** quebra os fakes e o teste do adaptador. A SPEC-026 (cadeia de modelos) constrói sobre esta assinatura, por isso ela recebe os parâmetros em vez de um modelo fixo no construtor.
- **`.env` e perfil divergentes:** depois da semente, trocar `GEMINI_MODELO_GERADOR` não muda nada. Fica escrito no `.env.example`; trocar o modelo passa a ser criar uma versão do perfil (tela nas SPEC-017 e 026).
- **Consultas antigas:** as linhas da fatia vertical ficam com as colunas novas nulas; o painel (SPEC-013) precisa tratar o nulo.

## Tarefas

1. [x] Domínio: `Perfil`, `ParametrosPerfil` e `Geracao`; `Consulta` com os campos novos (teste de validação).
2. [x] Portas `Perfis` e `Pseudonimizador` e fakes (`test_portas.py`). A mudança do `Gerador` foi para a tarefa 6.
3. [x] SQLite: migração 008 (`perfis` com gatilhos e colunas de `consultas`) e `PerfisSqlite` (teste de imutabilidade).
4. [x] SQLite: `registrar_consulta` com os campos novos e `tipo_fonte`, `ramo` e `blob` em cada trecho (teste).
5. [x] Casos de uso `SemearPerfil` e `CriarVersaoPerfil`, com `exigir_admin` (teste).
6. [x] Porta `Gerador` com modelo e temperatura por chamada e `Geracao`, no fake e no `GeradorGemini`; `responder` lendo o perfil ativo: top-k, limiar, modelo, temperatura, tokens, usuário pseudônimo e registro da falha (teste).
7. [x] Adaptador `PseudonimizadorHmac` (teste sem rede). Feita antes da tarefa 6, que precisa dele.
8. [x] Composição e chat: `RAG_SAL_PSEUDONIMO`, semente, `criar_versao_perfil`, usuário no `responder` e `st.error` na falha (testes da composição e do chat).
9. [x] Docs: `.env.example` e `visao-geral.md` (tabela `perfis`).
10. [x] Pendência herdada da SPEC-005: com a cota renovada, rodar `uv run rag-worker executar --uma-vez` (marca o job 12 como interrompido), pedir Sincronizar e Reindexar pela página Admin › Repositórios com o menor repositório ingerido, rodar o worker de novo e registrar a saída na Verificação. Sem código; entra no `/verificar`.

## Verificação

**2026-10-19, commit `847b3f9`.** Todos os critérios passaram.

| Critério | Como | Resultado |
| --- | --- | --- |
| Versões imutáveis | `test_sqlite_perfis.py` (versão 2 mantém a 1; `UPDATE` e `DELETE` em `perfis` abortam com "imutável") e `test_perfil.py` (versão igual recusada, só admin) | Passou |
| `responder` usa o perfil ativo | `test_responder.py`: `test_usa_modelo_temperatura_e_top_k_do_perfil_ativo`, `test_trechos_acima_do_limiar_nao_chegam_ao_gerador`, `test_nenhum_trecho_abaixo_do_limiar_nao_chama_o_gerador` | Passou |
| Linha completa em `consultas` | `test_registra_a_consulta_com_ativos_e_latencia` e `test_registrar_consulta_grava_perfil_usuario_resposta_e_tokens`. Consulta real pelo `responder` da composição: linha com `perfil_versao` 1, `modelo` `gemini-3.8-flash`, 15.109 ms, 2.084 tokens de entrada e 316 de saída, 8 ativos das classes código, documentação e raciocínio | Passou |
| Embedder, ramo e blob | Mesmo teste do SQLite. Na consulta real, `embedder` `gemini-embedding-2-768`, e cada ativo traz `sha`, `ramo` e `blob` | Passou |
| Versão nova registrada | `test_versao_nova_do_perfil_vale_na_consulta_seguinte` (versões 1 e 2) e `test_semente_do_perfil_usa_o_modelo_do_env_uma_vez` | Passou |
| Id pseudônimo | `test_registra_o_pseudonimo_e_nunca_o_id` e `test_pseudonimo.py`. Na consulta real, `usuario` `ff63dd03a27518b7`; o id `admin-local` não aparece em nenhuma linha de `consultas` | Passou |
| Resposta, fontes e falha | `test_falha_da_geracao_vira_linha_com_erro`, `test_registrar_consulta_com_erro_fica_sem_resposta` e `test_falha_da_geracao_mostra_erro_e_fica_registrada` (chat com `st.error`). Na consulta real, `resposta` e `fontes` gravadas, com `fontes_citadas` 1 | Passou |
| Reindexar e Sincronizar da SPEC-005 | Passo manual descrito abaixo, com o worker real | Passou |
| `lint-imports` | `uv run lint-imports` | Passou: 6 contratos |
| Testes | `uv run pytest` | Passou: 374 testes |

**Passo manual herdado da SPEC-005.** Este clone não tinha `dados/`, então o job 12 citado na SPEC-005 não existe aqui. Com o sal novo no `.env`:

1. `rag-worker ingerir fabricadesoftware-ifc/fabricaNeeds_backEnd`, o menor repositório que o token alcança (53 textos pelo `--estimar`): SHA `3a50926`, 53 chunks (código 24, documentação 3, raciocínio 26) e 5 ramos.
2. **Sincronizar:** o botão `sincronizar` da página Admin › Repositórios, clicado pelo `AppTest` sobre o `main.py` com a composição real (SQLite e Chroma em disco), enfileirou o job 1 (`reprocessar: false`). `rag-worker executar --uma-vez` o concluiu. As pontas dos 5 ramos em `repositorios_ramos` são iguais às do `git ls-remote --heads` do remoto.
3. **Reindexar:** o botão `reindexar` enfileirou o job 2 (`reprocessar: true`), e o worker o concluiu. A contagem por classe foi regravada com `ingerido_em` novo (12:38 → 12:39 UTC); os valores são os mesmos porque o repositório não mudou.

O clique foi feito pelo `AppTest` do Streamlit sobre a página real, não com o navegador.

Saída real:

```text
========== 374 passed, 1 deselected, 3 warnings in 128.24s (0:02:08) ===========
Contracts: 6 kept, 0 broken.
job 1 (ingestao) concluido: {'sha': '3a509264b0aabe4f3605dd69e1562b489efde1cc', ... 'reprocessado': False}
pontas iguais ao remoto
(2, 'concluido', None)
depois: ('{"codigo": 24, "documentacao": 3, "raciocinio": 26}', '2026-10-19T12:39:08.348527+00:00')
{'usuario': 'ff63dd03a27518b7', 'perfil_versao': 1, 'modelo': 'gemini-3.8-flash', 'embedder': 'gemini-embedding-2-768', 'latencia_ms': 15109, 'tokens_entrada': 2084, 'tokens_saida': 316, 'fontes_citadas': 1, 'erro': None}
```

**Observações para o `/revisar`:**

- A tabela `jobs` guarda o id cru em `solicitado_por` (`admin-local` nos jobs 1 e 2). Com o login Google (SPEC-014), esse id passaria a ser o e-mail. Fora do escopo desta spec, que trata de `consultas` (RNF04).
- `projetoMarkowitz_backend` e `fabricaEleicoes_backEnd` aparecem no `gh` do humano, mas o token do `.env` recebe `NOT_FOUND` deles. É um dado para a pendência "Repositórios privados no token".
- A consulta real levou 15,1 s com uma só chamada ao LLM, mais que os 5,0 s e 8,2 s da fatia vertical. É um dado para a pendência "Meta de latência (RNF09)".

## Revisão acadêmica

**2026-10-19, commit `afcb021`.** Sem ajustes nesta entrega: os quatro pontos viraram pendências, por decisão do humano.

- **CBBs:** C4 (analítica de uso: o log que alimenta o painel e a métrica C4) e Suporte (perfil versionado, RF09).
- **Objetivo:** avança o objetivo específico 4 (log de consultas) e dá a base do 6 (perguntas sem resposta, que ainda pedem a abstenção explícita). Na DSR, é projeto e desenvolvimento, e prepara a avaliação: a SPEC-010 lê versão do perfil, modelo, embedder e SHAs de cada resposta.
- **Passaram sem ressalva:** rastreio (RF16, RF09, RNF03, RNF04, RNF09), RAG e não agente (uma chamada ao LLM), taxonomia (`classe` e `tipo_fonte` em cada ativo registrado, o que serve à ablação "RAG sem A3") e prazo (critério do marco Núcleo fechado em 19/10).

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| O `responder` sempre usa a versão mais recente do perfil; a rodada da avaliação não fixa uma versão (RF19) | Pendência para a SPEC-010 | `pendencias.md`, "Perfil fixo na avaliação" |
| `consultas` não registra a origem (chat ou avaliação), o projeto nem a abstenção explícita | Pendência, cada campo na spec que o usa (SPEC-007, 010 e 013) | `pendencias.md`, "Campos que faltam em `consultas`" |
| A pergunta e o texto do erro vão sem máscara para `consultas` e para o embedding (RF18, RNF05) | Pendência, na SPEC-007 ou na SPEC-014 | `pendencias.md`, "Segredo na pergunta e no erro" |
| `jobs.solicitado_por` grava o id cru, que vira e-mail com o login Google (RNF04) | Pendência para a SPEC-014 | `pendencias.md`, "Id cru em `jobs.solicitado_por`" |
| Dados da verificação: 15,1 s por consulta e dois repositórios privados fora do alcance do token | Acrescentados às pendências que já existiam | `pendencias.md`, "Meta de latência (RNF09)" e "Repositórios privados no token" |

### Para o texto

- **Cap. 4, perfil versionado:** a versão é imutável no próprio banco (gatilhos recusam UPDATE e DELETE), e cada consulta registra a versão que a respondeu. É a decisão que a skill pede para justificar ("perfil versionado"): reprodutibilidade antes de conveniência (RNF03). O modelo fica na configuração, não no código (ADR-0021); o `.env` só semeia a versão 1.
- **Cap. 4, privacidade:** o id do usuário vira um HMAC-SHA256 com sal secreto, não um hash simples. Um hash simples de e-mail se desfaz por dicionário, porque os e-mails do IFC seguem um padrão conhecido. Base para a LGPD (RNF04) e para a avaliação com bolsistas, se ela entrar.
- **Cap. 4, falha como dado:** uma falha de geração também vira linha em `consultas`, com o erro. Liga a analítica de uso (C4) ao objetivo 6.
- **Cap. 5, números:** uma consulta real levou 15,1 s, com 2.084 tokens de entrada e 316 de saída, numa só chamada ao `gemini-3.8-flash`. A meta do RNF09 sai dessa série, depois da SPEC-007.
- **Delimitações:** o limiar inicial não filtra nada até a calibração na SPEC-007; o painel e a avaliação ainda dependem de campos que as SPEC-007, 010 e 013 acrescentam.
- **Perguntas da banca:** "Por que HMAC e não hash?" (dicionário de e-mails). "Como garantir que a avaliação usou um só perfil?" (resposta depende da pendência da SPEC-010). "O log de uso mistura as perguntas da avaliação?" (resposta depende do campo de origem).

## Desvios e notas
- **Pendência herdada da SPEC-005 (2026-10-18):** a SPEC-005 foi encerrada por decisão do humano com dois critérios sem o passo manual: "Reindexar" (job concluído e contagem por classe atualizada) e "Sincronizar" (pontas mostradas passam a ser as do remoto). Os testes automáticos passaram; o passo manual parou na cota diária de embedding. Para fechar: com a cota renovada, rodar `uv run rag-worker executar --uma-vez` (marca como interrompido o job 12, que ficou `executando`), pedir Sincronizar e Reindexar pela página Admin › Repositórios com o menor repositório ingerido e rodar o worker de novo. Registrar o resultado na Verificação desta spec.

- **Tarefas 6, 7 e 8 (2026-10-19):** a tarefa 7 veio antes da 6. O `Responder` muda de assinatura, e o `test_composicao` e os testes do chat montam o app; por isso a tarefa 6 também liga o `Responder` na composição (perfis, semente, sal) e passa o usuário no chat. A tarefa 8 fica com o `criar_versao_perfil` em `ServicosApp`, o `st.error` no chat e os testes da composição.
- **Tarefas 2, 6 e 7 (2026-10-19):** a mudança da porta `Gerador` saiu da tarefa 2 e o `GeradorGemini` saiu da tarefa 7; os dois foram para a tarefa 6, com o `responder`. Mudar a porta sem mudar quem a chama deixaria commits com testes quebrados. A porta recebe `modelo` e `temperatura` como argumentos, não um objeto `parametros`: o top-k e o limiar não são do gerador.

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
