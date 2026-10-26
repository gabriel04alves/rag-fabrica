# SPEC-044: Ramo nomeado na pergunta: busca restrita ao ramo e aviso de onde o conteúdo está

- **Status:** Em andamento (2026-10-26)
- **Tipo:** feat
- **Requisitos:** RF06, RF12, RF14, RNF03; toca RF07
- **CBBs:** B2 (lê os `ramos` que a captura de todos os ramos, C1, já guarda: ADR-0017)
- **ADRs relacionados:** [ADR-0017](../../adr/0017-ingerir-todos-os-ramos.md), [ADR-0025](../../adr/0025-modo-multiagente-implementacao-propria.md) (Proposto)
- **Depende de:** SPEC-024, SPEC-039
- **Marco:** Lapidação do RAG agêntico (2026-10-28)
- **Branch:** `feat/044-ramo-nomeado-na-pergunta`
- **PR:** pendente: não havia PR em rascunho para a branch no `/implementar` (2026-10-26)

## Objetivo

Quem pergunta por um ramo ("o que já tem desenvolvido na dev?") recebe a resposta sobre o conteúdo desse ramo, com citações, em vez de uma abstenção. Se o ramo não tem a evidência, a resposta diz onde ela está. A entrega mexe só na recuperação e não muda o índice: os chunks de código e de documentação já guardam a lista `ramos`.

Veio da divisão da SPEC-043 no roadmap de 2026-10-25 (segundo). Corrige a limitação do passo manual da SPEC-039, em que duas perguntas sobre o `dev` do `fabricaTransparencia` saíram como abstenção errônea.

## Fora do escopo

- Classes de ramo (principal, integração, em andamento), o limite de 5 ramos em andamento, o expurgo e a prioridade do principal na busca: ficam na SPEC-043, com o ADR-0027.
- Guardar o ramo nos chunks de commit, PR e issue, e filtrar a trajetória (A3) de um ramo: SPEC-043, porque muda o índice.
- Reindexar ou mudar a ingestão.
- O orquestrador escolher o ramo: o reconhecimento fica no núcleo, como o escopo (os agentes não escolhem o repositório, ADR-0025).

## Pronto quando

- [x] O nome oficial do ramo é normalizado num ponto só do núcleo: `origin/dev`, `DEV` e `dev` são reconhecidos como o mesmo ramo, e toda saída (rótulo, texto, registro, mensagem de ausência) mostra o nome como no GitHub, com a caixa original (teste).
- [x] Se a pergunta nomeia um ramo do catálogo do escopo, a busca de código e de documentação fica restrita aos chunks que trazem esse ramo em `ramos`, no modo simples e no agêntico (teste com o índice falso e com o Chroma real em `tmp_path`).
- [x] A resposta descreve o que o ramo tem, com as citações rotuladas pelo ramo quando ele não é o padrão (RF12; teste).
- [x] Se o ramo nomeado não tem evidência abaixo do limiar, a resposta diz em que ramo o conteúdo existe, ou que o ramo existe e não tem o conteúdo, em vez de só se abster. O registro continua marcando abstenção quando não há evidência no ramo (RF14; teste).
- [x] Se a pergunta nomeia um ramo que nenhum repositório do escopo tem ("ramo X", "branch X" ou um nome de integração conhecido, como `develop`), a resposta abre dizendo que o ramo não existe e lista os ramos do repositório, e a busca segue sem o filtro (teste).
- [x] A pergunta reescrita com o histórico ("e na dev?") também reconhece o ramo (teste).
- [x] A consulta registra o ramo reconhecido e a situação (no ramo, em outro ramo, sem conteúdo, inexistente) (RNF03; teste e migração).
- [x] Passo manual no `fabricaTransparencia`: "O que já tem desenvolvido na dev do repo?" e "Desenhe um diagrama do projeto com base no que está rodando na dev" descrevem o conteúdo do `dev`, com citações; uma pergunta sobre um ramo inexistente recebe o aviso.
- [x] `uv run lint-imports` passa (RNF01).
- [x] Testes passam.

## Plano

Sem dependência nova e sem ADR: muda a recuperação dentro das portas que já existem. O índice não muda; só os chunks de arquivo (`codigo`, `doc`) têm a lista `ramos` (`aplicacao/ativos.py`), e é sobre eles que o filtro age.

### Onde fica cada parte

| Parte | Módulo | Serve |
| --- | --- | --- |
| Nome do ramo: `normalizar_ramo` (tira `origin/` e `refs/heads/`, compara sem caixa) e `reconhecer_ramo(texto, ramos)`, que devolve o nome oficial do catálogo, como no GitHub | `dominio/ramos.py` (novo) | RF06, RF12 |
| Nomes de integração conhecidos (`dev`, `develop`, `development`, `homolog`, `staging`, `main`, `master`), para reconhecer o ramo que o repositório não tem | `dominio/ramos.py` | RF14 |
| `TipoFonte.tem_ramos` (`codigo`, `doc`): os tipos que o filtro restringe | `dominio/modelos.py` | RF06 |
| `IndiceVetorial.buscar(..., ramo=None)`: com ramo, os chunks de arquivo precisam trazê-lo em `ramos`; issue, PR, commit, autoria, mapa e linha do tempo passam (a SPEC-043 cuida deles) | `portas/__init__.py`, `adaptadores/chroma.py`, `tests/fakes.py` | RF06 |
| Pedido e Registro levam o ramo; `EstrategiaSimples.recuperar` e `Ferramentas.buscar` passam o ramo ao índice; o trecho de arquivo achado no filtro passa a citar o ramo pedido, com a ponta dele (`RepositorioIndexado.ramos`) | `aplicacao/simples.py`, `aplicacao/multiagente/ferramentas.py`, `fluxo.py` | RF12, B2 |
| Reconhecimento no `Responder`, na pergunta e, com histórico, na reescrita; a regra da reescrita manda manter o nome do ramo | `aplicacao/responder.py`, `aplicacao/prompt.py` (`INSTRUCOES_REESCRITA`, hash novo) | RF06 |
| Nota no conteúdo do prompt quando há ramo pedido ("a pergunta é sobre o ramo X; os trechos de código e documentação são desse ramo"), sem mudar as `INSTRUCOES` | `aplicacao/prompt.py` (`montar_conteudo`), `multiagente/prompts.py` | RF07, RF12 |
| Mapa do repositório: com um ramo pedido que não é o padrão, o mapa (que é do ramo padrão) não entra no contexto, para o diagrama não misturar ramos | `simples.py` (`mapas`), `fluxo.py` | RF07 |
| Aviso de onde o conteúdo está, montado pelo núcleo, sem chamada ao LLM: na abstenção, uma busca sem o filtro (só embedding e Chroma) diz em que ramos o conteúdo aparece; sem nada abaixo do limiar, diz que o ramo existe e não tem o conteúdo. Ramo inexistente: aviso no início, com os ramos do repositório, e busca sem filtro | `aplicacao/responder.py`, texto em `aplicacao/ramos.py` (novo) | RF14 |
| `consultas.ramo` e `consultas.ramo_situacao` (`no_ramo`, `em_outro_ramo`, `sem_conteudo`, `inexistente`) | migração `019_ramo_consultas.sql`, `dominio` (`Consulta`), `adaptadores/sqlite` | RNF03 |
| Modo desenvolvedor: evento "Ramo" com o nome reconhecido e a situação | `responder.py` | apoio |

### Regras do reconhecimento

- O catálogo é a lista de ramos de cada repositório do escopo na última ingestão (`RepositorioIndexado.ramos`), não o GitHub.
- O nome casa como palavra inteira, com ou sem `origin/`, sem caixa. Nome sem `/`, `-`, `_` nem dígito (como `dev`, `main`, `docs`) só conta com uma pista antes: `ramo`, `branch`, `na`, `no`, `da`, `do`, `em`, `origin/` ou crase. Assim "o que tem na dev" reconhece, e "docs do projeto" não.
- Mais de um ramo casado: fica o nome mais longo; empate, o primeiro na pergunta. Ramos comparados (dois ramos na mesma pergunta) ficam fora do escopo.
- Escopo com vários repositórios: o filtro vale em todos; no que não tem o ramo, os arquivos somem da busca e o aviso diz em quais repositórios o ramo não existe. Só é `inexistente` se nenhum repositório do escopo o tem.

### Verificação de cada critério

| Critério | Como |
| --- | --- |
| Normalização | testes de `dominio/ramos.py`: `origin/dev`, `DEV`, `dev`, `refs/heads/dev` → `dev`; o nome do catálogo `Dev` sai como `Dev` |
| Filtro nos dois modos | testes com o `IndiceFalso` no simples e no multiagente, e um teste do `IndiceChroma` em `tmp_path` com `$contains` na lista `ramos`, junto do filtro de tipo e de documentos |
| Citação rotulada | teste do `com_fontes`: trecho em `main` e `dev` achado com o filtro `dev` cita `dev` e a ponta dele, com "(ramo dev)" quando o padrão é `main` |
| Aviso sem evidência | testes do `Responder`: conteúdo só em outro ramo, ramo sem o conteúdo; `abstencao` continua verdadeira |
| Ramo inexistente | teste: "na develop" com o repositório só com `dev` |
| Reescrita | teste com histórico e a reescrita falsa "... no ramo dev" |
| Registro | teste do SQLite com a migração 019 |
| Passo manual | `docs/testes-manuais/044-ramo-nomeado.md`, no `fabricaTransparencia`, nos dois modos |
| Fronteiras e suíte | `uv run lint-imports`, `uv run pytest` |

### Riscos

- **Falso positivo do nome:** um ramo chamado como uma palavra comum (`teste`, `docs`) filtraria sem querer. A pista obrigatória para nomes simples reduz isso; o evento "Ramo" no modo desenvolvedor mostra quando acontece.
- **Busca a mais na abstenção:** o aviso faz uma segunda busca sem filtro, só quando há ramo e abstenção. Custa embedding local e Chroma, não cota de LLM; o teto de 9 chamadas não muda.
- **Avaliação:** muda as respostas das perguntas que nomeiam um ramo e o hash da reescrita. Entra antes do congelamento da SPEC-010 (F1). O golden (SPEC-004) pode ter uma pergunta que nomeia o `dev`; anotar como sugestão lá.
- **Filtro `$contains` em lista no Chroma 1.5.9:** conferido no `/plano` com um teste em diretório temporário (resultado em "Desvios e notas").

## Tarefas

Cada tarefa é um commit e tem teste.

- [x] 1. Domínio: `dominio/ramos.py` (normalizar, reconhecer com a pista, nomes de integração) e `TipoFonte.tem_ramos`.
- [x] 2. Porta e adaptadores: `IndiceVetorial.buscar(..., ramo=None)`, `IndiceChroma` com `$or` entre `ramos $contains` e os tipos sem ramos, `IndiceFalso`; teste do Chroma em `tmp_path`.
- [x] 3. Recuperação nos dois modos: ramo no `Pedido`, `recuperar` e `Ferramentas.buscar` filtram, o trecho de arquivo passa a citar o ramo pedido e a ponta dele, e o mapa sai com o ramo pedido fora do padrão.
- [x] 4. Reconhecimento no `Responder` (pergunta e reescrita), regra na `INSTRUCOES_REESCRITA` e nota no conteúdo do prompt simples e do multiagente.
- [x] 5. Aviso: onde o conteúdo está, ramo sem conteúdo e ramo inexistente, montado no núcleo; abstenção mantida no registro.
- [x] 6. Registro: migração 019, `Consulta.ramo` e `ramo_situacao`, SQLite e evento "Ramo" no modo desenvolvedor.
- [x] 7. Docs: `visao-geral.md`, `requisitos/funcionais.md` (RF06, RF14), `aprendizados.md` se o Chroma surpreender, e o roteiro do passo manual em `docs/testes-manuais/`.
- [x] 8. Correção da verificação: com o filtro ativo, o nome do ramo e a pista dele saem do texto que vai ao embedding (`sem_ramo_no_texto`), no modo simples, nos especialistas e na busca do aviso.

## Verificação

**2026-10-26, commit `c0e5b76`** (segunda rodada, depois da tarefa 8). No Windows, com `PYTHONUTF8=1`: sem ele, 3 testes de fronteira falham por ler arquivos em cp1252, também na base.

| Critério | Como | Resultado |
| --- | --- | --- |
| Normalização do nome | `tests/dominio/test_ramo_nomeado.py` | Passou |
| Filtro nos dois modos | `test_chroma.py -k ramo` (Chroma em `tmp_path` e `IndiceFalso`), `test_ramo_recuperacao.py`, `test_ramo_responder.py` (simples e multiagente) | Passou |
| Citação rotulada pelo ramo | `test_arquivo_achado_no_filtro_cita_o_ramo_pedido_e_a_ponta_dele`, `test_simples_busca_no_ramo_da_pergunta_e_avisa_o_modelo` | Passou |
| Aviso sem evidência, abstenção mantida | `test_conteudo_so_em_outro_ramo_diz_onde_ele_esta`, `test_ramo_sem_o_conteudo_diz_que_o_ramo_existe`, `test_multiagente_sem_evidencia_no_ramo_tambem_avisa` | Passou |
| Ramo inexistente | `test_ramo_inexistente_abre_com_o_aviso_e_busca_sem_filtro`, `test_escopo_com_repositorio_sem_o_ramo_avisa_quais` | Passou |
| Reescrita com histórico | `test_reescrita_com_historico_tambem_reconhece_o_ramo` | Passou |
| Registro (migração 019) | `test_registra_o_ramo_pedido_e_a_situacao`, `test_registro_guarda_o_ramo_e_a_situacao` (4 situações), `user_version` 19 | Passou |
| Passo manual no `fabricaTransparencia` | humano, no app do Compose com a imagem refeita em `c0e5b76`, nos dois modos ([roteiro](../../testes-manuais/044-ramo-nomeado.md)) | Passou. Na primeira rodada (`189af25`), as perguntas sobre o `dev` respondiam pelo `.devcontainer`; corrigido na tarefa 8 |
| `uv run lint-imports` | comando | Passou: 9 contratos |
| Testes | `uv run pytest` | Passou: 1.179; as 5 falhas são de ambiente do Windows e também falham na base `94e0b20` (2 de link simbólico em `test_git.py`, 3 do lançador em `test_servidor.py`) |

```text
5 failed, 1179 passed, 4 deselected, 8 warnings in 243.75s (0:04:03)
Contracts: 9 kept, 0 broken.
```

Conferência no índice real do Compose, só busca, sem LLM (ramo `dev`):

```text
codigo · O que já foi desenvolvido na dev do repo?
  core/dataframe_manager.py 0.335 · components/widgets/select_if.py 0.339 · core/dataframe_manager.py 0.344 · home.py 0.351
codigo · Quais arquivos e funcionalidades existem no ramo dev?
  core/dataframe_manager.py 0.304 · core/utils.py 0.311 · core/utils.py 0.313 · .devcontainer/devcontainer.json 0.315
```

Observação para o `/revisar`: no modo simples, as mesmas perguntas não trazem arquivo no top-k, só PRs e commits (distância perto de 0,2), porque o k é dividido entre todos os tipos e o filtro de ramo não age sobre eles. A resposta fala do `dev` pelos PRs; o humano julgou o passo manual aprovado nos dois modos.

## Revisão acadêmica

**2026-10-26, commit `bf3e3bc`**, com a skill `tcc-rag-fabrica` (contexto acadêmico, requisitos, decisões e avaliação).

- **CBB:** B2 (métodos habilitadores: chat, citação e abstenção). A entrega lê os `ramos` que a captura (C1, ADR-0017) já guarda e não muda a captura.
- **Objetivo:** 4 (recuperação em linguagem natural, com citação e proveniência), na etapa de projeto e demonstração da DSR.
- **Sem ressalva:** RAG e não agente (o aviso é montado pelo núcleo, sem LLM; a busca extra só usa embedding e Chroma; 2 chamadas no simples e teto de 9 no agêntico); avaliação pelo mesmo `responder` (RF19); reprodutibilidade (`consultas.ramo`, `ramo_situacao`, ponta do ramo no SHA citado) e segredos mascarados no registro; nada do "Fora do escopo"; dentro do marco de 2026-10-28.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| Nenhuma pergunta do golden nomeia um ramo: o filtro fica sem número na avaliação | Registrar como pendência | `pendencias.md`, "Pergunta sobre ramo no golden" (para o `/plano 004`) |
| Com ramo nomeado, os A3 não são filtrados e, no modo simples, ocupam o top-k (só PRs e commits na verificação) | Registrar como pendência | `pendencias.md`, "A3 e o ramo nomeado no modo simples" (decidir depois da avaliação, junto da SPEC-043) |
| A spec citava B2 e C1, mas a entrega não toca captura | Ajustar: só B2, com o C1 como origem do dado | Cabeçalho da spec e linha do roadmap |
| O RF07 da skill ainda descrevia o gatilho `TERMOS_DIAGRAMA`, removido na SPEC-038 | Atualizar agora | `.claude/skills/tcc-rag-fabrica/references/requisitos.md` |

### Para o texto

- **Cap. 4, decisão de projeto:** o ramo é metadado de filtro, não texto da busca. O passo manual mostrou que a palavra "dev" na pergunta puxava `.devcontainer/devcontainer.json` para o primeiro lugar no embedding (consultas 3 e 5, distância 0,319 e 0,327). Com o filtro no metadado e o nome fora do texto do embedding, a busca passa a abrir pelo código do ramo (`core/dataframe_manager.py`, `home.py`). É um exemplo concreto do limite da semelhança vetorial com identificadores, que justifica o filtro estruturado.
- **Cap. 4, abstenção (RF14):** o aviso de onde o conteúdo está é montado por regras, sem chamada ao LLM, e o registro continua marcando a abstenção. A abstenção fica informativa sem gerar texto que o modelo poderia inventar.
- **Cap. 4, reconhecimento no núcleo:** o ramo é reconhecido por regras (catálogo da última ingestão, pista antes do nome simples), não pelo orquestrador, como o escopo; nenhum agente escolhe onde buscar (ADR-0025).
- **Pergunta da banca que a entrega abre:** "e se a pergunta nomear o ramo por engano ou com uma palavra comum?". Resposta: a pista obrigatória para nomes simples, o aviso do ramo inexistente com a lista de ramos e o evento "Ramo" no modo desenvolvedor, além de `consultas.ramo_situacao` para auditar.
- **Limitação a declarar:** issues, PRs e commits não guardam ramo; o filtro age só sobre código e documentação (SPEC-043 e pendência acima).

## Desvios e notas

- Pontos para o `/plano`, herdados da SPEC-043:
  - o Chroma aceita filtro por lista (`$contains` no metadado `ramos`) ou é preciso outro formato;
  - a pergunta reescrita com histórico ("e na dev?") também precisa reconhecer o ramo;
  - nomes de integração variam (`dev`, `Dev`, `develop`, `development`), e a pergunta pode usar um nome que o repositório não tem.
- `/plano` (2026-10-26): no Chroma 1.5.9, `{"ramos": {"$contains": "dev"}}` filtra a lista `ramos`, também dentro de `$and` com `tipo_fonte`; o chunk sem `ramos` não casa. Conferido num `PersistentClient` em diretório temporário. O `$or` com os tipos sem ramos fica conferido no teste da tarefa 2.
- `/plano` (2026-10-26): critérios novos para o ramo inexistente e a reescrita com histórico, que eram pontos herdados da SPEC-043; a situação do ramo entrou no critério do registro.
- Entra antes do congelamento da SPEC-010 porque muda as respostas avaliadas (F1). Se não fechar até 2026-10-28, vai para depois da avaliação, e a abstenção errônea em perguntas que nomeiam um ramo fica como limitação no texto (ordem de corte).
- Tarefa 1 (2026-10-26): `TipoFonte.tem_ramos` não entrou: `TipoFonte.e_arquivo` já é exatamente `codigo` e `doc`, e o filtro usa ela. A situação do ramo (`SituacaoRamo`) e o `RamoReconhecido` ficam em `dominio/ramos.py`.
- Tarefa 1 (2026-10-26): o ramo fora do catálogo só é reconhecido depois de `ramo` ou `branch` quando o nome está entre crases, tem `/`, `-`, `_` ou dígito, ou é um nome de integração; com `origin/` em qualquer lugar; ou como nome de integração com pista (`na develop`). Uma palavra qualquer depois de `ramo` ("qual o ramo padrão?", "qual ramo tem o login?") não vira ramo inexistente.
- Tarefa 2 (2026-10-26): no Chroma 1.5.9, o filtro `{"$or": [{"ramos": {"$contains": ramo}}, {"tipo_fonte": {"$nin": ["codigo", "doc"]}}]}` funciona dentro do `$and` com `tipo_fonte` e `documento_id`; o mesmo teste roda contra o `IndiceChroma` em `tmp_path` e o `IndiceFalso`.
- Tarefa 3 (2026-10-26): o mapa que a própria busca traz (o especialista de código busca `codigo` e `mapa`) continua passando pelo filtro, como o Plano diz para os tipos sem ramos; só o mapa de contexto sai com o ramo pedido fora do padrão.
- Tarefa 4 (2026-10-26): o mapa que a busca traz também sai quando o ramo pedido não é o padrão do repositório (`no_ramo`), não só o mapa de contexto: os dois são do ramo padrão, e o diagrama misturaria ramos. Revê a nota da tarefa 3.
- Tarefa 4 (2026-10-26): o reconhecimento fica em `aplicacao/ramos.py` (`reconhecer`), que o `Responder` chama com a pergunta e a reescrita; o ramo do catálogo na pergunta vem antes do da reescrita. A nota do ramo (`nota_do_ramo`) entra no conteúdo do modo simples, dos especialistas e do compositor; as `INSTRUCOES` não mudam, a `INSTRUCOES_REESCRITA` ganhou a regra de manter o ramo (hash novo nos dois modos).
- Tarefa 5 (2026-10-26): o aviso vai depois do texto da abstenção e antes de "Quem trabalhou na área"; o do ramo inexistente e o dos repositórios sem o ramo abrem a resposta. A busca sem filtro da abstenção é a do modo simples (`recuperar`), também no modo agêntico, e não entra em `consultas.trechos`. Os ramos listados no aviso de inexistente vão até 8 por repositório.
- Tarefa 7 (2026-10-26): o Chroma não surpreendeu (o `$or` com `$nin` funcionou de primeira), então `aprendizados.md` não mudou. Sugestão para a SPEC-004: uma pergunta do golden que nomeia o `dev`, para a avaliação medir o filtro.
- Tarefa 8 (2026-10-26), da verificação: no passo manual, as perguntas sobre o `dev` respondiam pelo `.devcontainer/devcontainer.json`. Nas consultas 3 e 5 do Compose, o filtro funcionou (todo o código veio do `dev`), mas esse arquivo ficou em primeiro entre os trechos de código (distância 0,319 e 0,327, à frente de `home.py`): a palavra "dev" da pergunta e das subperguntas do orquestrador ("no ramo dev") casava com o nome do arquivo no embedding. Com o filtro, o ramo já está na busca, e o nome sai do texto do embedding; o texto que fica no registro e no prompt não muda.
