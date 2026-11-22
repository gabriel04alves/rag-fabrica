# SPEC-056: Compartilhamento de conversas por link interno, só leitura, revogável e com continuação

- **Status:** Concluída (2026-11-22)
- **Tipo:** feat
- **Requisitos:** RF20 (novo, escrito nesta entrega); toca RF06, RF11, RF12, RF16, RF18, RNF01, RNF04
- **CBBs (KM):** B5
- **ADRs relacionados:** ADR-0016; ADR-0034 (a propor nesta entrega, status Proposto)
- **Depende de:** SPEC-007, SPEC-014, SPEC-022 (concluídas)
- **Marco:** Complementos; antecipada pelo humano (2026-11-22), antes do fluxo de avaliação
- **Branch:** `feat/056-compartilhamento-conversas`
- **PR:** #64

## Objetivo

Responde ao feedback dos usuários, que pediram um jeito de compartilhar conversas entre si. O dono de uma conversa gera um link interno. Quem abre o link precisa estar logado e ter permissão no projeto, e vê a conversa só para leitura, como estava no momento do compartilhamento, com as citações. Se quiser, copia a conversa para uma conversa própria e continua perguntando. O dono pode revogar o link.

## Fora do escopo

- Compartilhar com pessoas escolhidas pelo e-mail ou ter uma lista "Compartilhadas comigo" (opção B do roadmap de 2026-11-22). Mostraria os e-mails dos usuários a quem não é admin e ligaria o pseudônimo a um e-mail (RNF04).
- Exportar a conversa em Markdown ou PDF (opção C). Fica como sugestão; a SPEC-051 já copia uma resposta de cada vez. A exportação em JSON entrou depois, a pedido do humano (tarefa 11).
- Importar uma conversa exportada.
- Link público, sem login. O app tem repositórios privados e projetos restritos.
- Expiração automática do link. Depende da pendência "Retenção dos dados pessoais".
- Contar compartilhamentos e aberturas no painel de uso. Fica como sugestão: seria insumo para o KM B6.
- Editar a conversa compartilhada ou colaborar nela em tempo real.
- Copiar para quem recebe os votos (RF17) ou o depurador do modo desenvolvedor.
- Levar quem não estava logado de volta ao link depois do `st.login`. O Streamlit volta à raiz do app; a tela de entrada só avisa para abrir o link de novo.
- Qualquer mudança no `responder`, no prompt, no índice ou na avaliação (RF19).

## Pronto quando

- [x] Só o dono gera o link de compartilhamento de uma conversa, e a interface deixa copiá-lo. O link aparece uma vez, na geração; cada conversa tem no máximo um link ativo, e gerar outro revoga o anterior e refaz a fotografia. O núcleo confere o dono e a permissão no projeto (teste do caso de uso).
- [x] Quem abre o link já logado, com permissão no projeto, vê a conversa só para leitura. As citações clicáveis, o mermaid e as fontes aparecem como no chat; os votos e o depurador não (teste e passo manual no navegador). Quem abre sem estar logado vê, na tela de entrada, o aviso de abrir o link de novo depois de entrar.
- [x] A vista mostra a conversa como estava no momento do compartilhamento: mensagens gravadas depois não aparecem (teste).
- [x] O link mostra uma mensagem em português e nenhum conteúdo quando a pessoa não tem permissão no projeto restrito, quando o projeto foi removido, quando o link foi revogado e quando o token é inválido. A conferência fica no núcleo, não na interface (teste).
- [x] O dono revoga o link, e a abertura seguinte já falha (teste).
- [x] "Continuar numa conversa minha" cria, para quem recebeu, uma conversa nova com o projeto e os repositórios que seguem no projeto e no índice, e com o histórico copiado até a fotografia. As respostas copiadas não levam a consulta de origem, então não têm voto nem depurador. A pergunta seguinte usa esse histórico, como no aceite do RF06 ("e no frontend?") (teste e passo manual).
- [x] Nada liga quem recebe a quem compartilhou. A tabela nova não guarda e-mail nem quem recebeu, e a vista não mostra quem compartilhou. O token é aleatório, não sai de ids e é guardado só como hash. Abrir o link e continuar não gravam em `consultas`. As perguntas feitas na conversa continuada vão para `consultas` com o pseudônimo de quem pergunta (RNF04, RF16; teste).
- [x] Os três pontos ao lado de cada conversa na barra lateral abrem "Opções da conversa", com compartilhar e "Exportar .json". O JSON traz o título, o projeto, os repositórios, as mensagens com data e as fontes com link clicável e autoria pelo handle. Não traz o id pseudônimo, o `consulta_id` nem os votos (RF12, RF13, RNF04; teste e passo manual no navegador).
- [x] O RF20 está em `docs/requisitos/funcionais.md` e o ADR-0034 está em `docs/adr/` como Proposto. `docs/arquitetura/dados.md`, `docs/arquitetura/visao-geral.md` e `docs/memoria/glossario.md` registram a tabela nova e o termo "conversa compartilhada".
- [x] `uv run lint-imports` e `uv run pytest tests/arquitetura -v` passam (RNF01).
- [x] Testes passam.

## Plano

### Decisões do plano

| Decisão | Escolha | Por quê |
| --- | --- | --- |
| Base da URL do link | `st.context.url` (Streamlit 1.66), reduzido à origem, mais a rota `compartilhada?t=<token>` | É a URL que o navegador vê, a mesma na máquina local e no Fabroku atrás do nginx. Evita uma variável nova no `.env` e no painel do Fabroku |
| Token | `secrets.token_urlsafe(32)` no núcleo; o banco guarda só o SHA-256 | Biblioteca padrão, sem dependência nova. Quem lê o banco não reconstrói o link; por isso o link aparece uma vez, como uma chave de API |
| Links por conversa | No máximo um ativo, garantido por índice único parcial; gerar outro revoga o anterior | A interface fica simples (ativo ou não) e o dono controla qual fotografia circula |
| Fotografia | O id da última mensagem no momento do compartilhamento; `Conversas.mensagens` ganha o limite opcional `ate` | As mensagens só recebem INSERT; o id é estável, e uma contagem não seria se um dia houver apagamento |
| Login no meio do caminho | Aviso na tela de entrada quando a URL traz o token | O callback do `st.login` redireciona para a raiz (`starlette_auth_routes._redirect_to_base`) e o parâmetro se perde. Guardar o token antes do login exigiria JavaScript ou cookie próprio |
| Respostas copiadas na continuação | `consulta_id` vai como `None` | O voto e o depurador ficam com a conversa de origem (fora do escopo), e a consulta não aponta para quem compartilhou |

### Núcleo (RF20, RF06, RF11; KM B5)

- `dominio/chat/compartilhamento.py`: `Compartilhamento` (id, conversa, `ate_mensagem`, `criado_em`, `revogado_em`) e `ConversaCompartilhada`, a vista só leitura (título, projeto, repositórios, mensagens, data), sem o dono. Exceções `CompartilhamentoInvalido` e `CompartilhamentoRevogado`, com mensagem em português.
- `portas/conversas.py`: porta `Compartilhamentos` (`criar`, `ativo_da_conversa`, `por_hash`, `revogar`); em `Conversas`, `ultima_mensagem(conversa_id)` e o `ate` opcional de `mensagens`.
- `aplicacao/chat/compartilhamento.py`, casos de uso que conferem o dono (`conversa_da_pessoa`) ou a permissão (`exigir_permissao`) no núcleo:
  - `CompartilharConversa(usuario, conversa_id) -> str`: dono e permissão no projeto; projeto removido e conversa sem mensagem são recusados; revoga o ativo e devolve o token novo.
  - `RevogarCompartilhamento(usuario, conversa_id)`: só o dono.
  - `CompartilhamentoDaConversa(usuario, conversa_id) -> Compartilhamento | None`: o estado para a interface, só para o dono.
  - `AbrirCompartilhada(usuario, token) -> ConversaCompartilhada`: hash, link existente e não revogado, projeto existente e permitido; mensagens até a fotografia, com `consulta_id` retirado.
  - `ContinuarCompartilhada(usuario, token) -> Conversa`: abre como acima, cria a conversa de quem recebeu com o escopo vigente e copia o histórico. Nenhum dos dois grava em `consultas`.
- O cálculo do escopo vigente (repositórios que seguem no projeto e no índice) sai do `Perguntar._escopo` para uma função do módulo, usada pelos dois, sem mudar o comportamento do `Perguntar`.

### Adaptadores e dados (RNF04)

- Migração `024_compartilhamentos.sql`: `compartilhamentos` (id, `conversa_id` com FK e `ON DELETE CASCADE`, `token_hash` único, `ate_mensagem`, `criado_em`, `revogado_em`) e índice único parcial em `conversa_id` onde `revogado_em IS NULL`. Sem e-mail, sem quem recebeu, sem contagem de aberturas.
- `adaptadores/sqlite/compartilhamentos.py` (`CompartilhamentosSqlite`) e, em `conversas.py`, `ultima_mensagem` e o `ate`. Falsos em `tests/fakes.py`.
- `composicao/servicos_app.py` monta os cinco casos de uso.

### Interface (RF12, RF07, RNF01)

- `app/components/mensagens.py`: o corpo da mensagem (texto com mermaid, abstenção, fontes recolhidas) sai do `chat.py` para ser usado pelo chat e pela vista. O chat continua igual.
- `chat.py`: no cabeçalho da conversa, um `st.popover("Compartilhar")` com a explicação e "Gerar link", que mostra o link num `st.code` (com botão de copiar) e o aviso de que ele não volta a aparecer. Com link ativo, mostra a data, "Gerar link novo" e "Revogar". *Substituído pelas tarefas 10 e 11: os três pontos na barra lateral.*
- Tarefa 11 (exportação em JSON, pedido do humano em 2026-11-22): `app/menu_conversa.py` (os três pontos e o `st.dialog` "Opções da conversa"), `app/compartilhar.py` (a seção do link) e `app/exportar.py` (o `st.download_button`). O JSON é montado só no clique (`data` como função), a partir de `abrir_conversa`, que já confere o dono no núcleo; sem caso de uso novo. A serialização fica em `formatters/conversas.py` (`conversa_em_json`, `nome_do_arquivo`), sem Streamlit. Formato `rag-fabrica/conversa`, versão 1. O link do documento enviado ganha a origem de `st.context.url`, como o link compartilhado.
- `app_pages/compartilhada.py`: página fora do menu, com `url_path="compartilhada"` em `main.py`, como a do documento. Lê `t`, chama `AbrirCompartilhada`, mostra a conversa sem votos nem depurador e o botão "Continuar numa conversa minha", que põe o id em `st.session_state.conversa_id` e vai para o chat.
- `sessao._tela_entrar`: com `t` na URL, um aviso para abrir o link de novo depois de entrar.

### Verificação de cada critério

| Critério | Como |
| --- | --- |
| 1, 4, 5, 7 | Testes dos casos de uso com os falsos (`tests/aplicacao/`) e do adaptador com SQLite em arquivo temporário (`tests/adaptadores/`) |
| 2, 3 | Teste do caso de uso (fotografia) e `AppTest` da página com `at.query_params["t"]`; passo manual no navegador no `/verificar` |
| 6 | Teste do caso de uso: a pergunta seguinte na conversa continuada passa o histórico copiado ao `responder` falso; passo manual |
| 8 | Conferência dos documentos no `/verificar` |
| 9, 10 | `uv run lint-imports`, `uv run pytest tests/arquitetura -v` e `uv run pytest` |

### RF, CBB e métrica

- O RF20 (novo) é o requisito; instrumenta o KM B5 (Compartilhamento). Toca o RF06 (histórico), o RF11 (permissão no núcleo), o RF12 (citações na vista), o RF16 e o RNF04 (pseudônimo, nada que ligue as pessoas) e o RF18 (o histórico já está mascarado).
- Sem métrica da avaliação: a rodada não exercita a interface, e o `responder` não muda (RF19). No texto, entra como descrição do mecanismo.

### Contratos do import-linter

Nenhum contrato novo. Os atuais conferem que o núcleo não importa Streamlit nem SQLite e que a interface só chama casos de uso; `secrets` e `hashlib` são da biblioteca padrão. Sem dependência nova.

### Riscos

- O login perde o link: mitigado pelo aviso; quem já está logado (cookie de 30 dias) abre direto.
- O link que aparece uma vez pode se perder: o dono gera outro, o que também revoga o anterior.
- `chat.py` tem 325 linhas, perto do teto de 400 da catraca: a extração para `components/mensagens.py` vem antes do popover.
- A tabela nova não tem prazo de retenção (pendência "Retenção dos dados pessoais"); guarda só o hash, a conversa e datas.
- Projetos restritos e bolsistas no endereço público seguem travados pela pendência "Bolsistas e repositórios privados no endereço público"; a entrega respeita a regra, não a destrava.

## Tarefas

- [x] 1. RF20 em `docs/requisitos/funcionais.md` (resumo e detalhe, prioridade Could, decidida pelo humano no `/plano`) e na referência de requisitos da skill; ADR-0034 Proposto, no índice de `docs/adr/README.md`, e a linha do aceite em `pendencias.md`.
- [x] 2. Domínio e portas: `Compartilhamento`, `ConversaCompartilhada`, as exceções, a porta `Compartilhamentos`, `ultima_mensagem` e o `ate` em `Conversas`; falsos em `tests/fakes.py`. Testes do domínio.
- [x] 3. Migração `024_compartilhamentos.sql`, `CompartilhamentosSqlite` e os acréscimos em `ConversasSqlite`. Testes do adaptador, com o índice único parcial e a cascata.
- [x] 4. Casos de uso em `aplicacao/chat/compartilhamento.py` e o escopo vigente extraído do `Perguntar`. Testes: dono, permissão, projeto removido, token inválido e revogado, fotografia, continuação com o histórico na pergunta seguinte, nada em `consultas`.
- [x] 5. Composição: os casos de uso em `ServicosApp`. Teste da composição.
- [x] 6. Extrair o corpo da mensagem do `chat.py` para `app/components/mensagens.py`, sem mudar o chat. Os testes do chat seguem passando.
- [x] 7. Popover "Compartilhar" no chat, com o link de `st.context.url`. Teste `AppTest`.
- [x] 8. Página `compartilhada.py`, rota em `main.py`, "Continuar numa conversa minha" e o aviso na tela de entrada. Testes `AppTest`: vista, mensagens de recusa, continuação.
- [x] 9. `dados.md`, `visao-geral.md`, glossário e `aprendizados.md` (o `st.login` volta à raiz).
- [x] 10. Ajuste estético, a pedido do humano: o compartilhamento sai do cabeçalho da conversa e vai para os três pontos ao lado de cada conversa na barra lateral, que abrem um diálogo. Testes `AppTest` e conferência no navegador.
- [x] 11. Exportar a conversa em `.json` pelos três pontos, a pedido do humano (fora do escopo original). `menu_conversa.py`, `exportar.py`, `conversa_em_json` e `nome_do_arquivo`. Testes do formato e `AppTest` do botão; RF20, `visao-geral.md` e os READMEs.
- [x] 12. Acrescentar ao RF20 o critério de aceite da exportação em JSON (só o dono exporta; o arquivo leva as mensagens e as fontes clicáveis, sem o pseudônimo, o `consulta_id` nem os votos), em `docs/requisitos/funcionais.md` e em `references/requisitos.md` da skill. Decisão da revisão acadêmica.

## Verificação

**Data:** 2026-11-22. **Commit verificado:** `e625c61`, verificação incremental a pedido do humano: de `e1c4937` a `e625c61` não mudou nada em `src/` nem em `tests/` (`git diff --stat` vazio), então o pytest, o `lint-imports` e os três passos manuais da rodada anterior (`e1c4937`) valem e não foram repetidos. Rodou-se de novo só o que mudou: `tests/arquitetura` e a conferência do aceite da exportação no RF20 (critério 9). Ressalva: o arquivo não rastreado `.claude/commands/gerar-relatorio.md`, anterior à entrega e alheio a ela, estava na árvore, como na rodada anterior.

| # | Critério | Como | Resultado |
| --- | --- | --- | --- |
| 1 | Só o dono gera o link; um ativo por conversa; link aparece uma vez | `tests/aplicacao/chat/test_compartilhamento.py`, `tests/app/test_compartilhamento.py` | Passou |
| 2 | Vista só leitura com citações, mermaid e fontes, sem votos nem depurador; aviso na tela de entrada | `AppTest` da página `compartilhada`, teste da tela de entrada e passo manual no navegador (relato do humano) | Passou |
| 3 | A vista é a fotografia do momento | Teste do caso de uso e `AppTest` (a pergunta seguinte não aparece) | Passou |
| 4 | Mensagem em português, sem conteúdo, nos quatro casos de recusa | Testes dos casos de uso, conferência no núcleo | Passou |
| 5 | Revogar derruba a abertura seguinte | Testes do caso de uso e do adaptador | Passou |
| 6 | "Continuar numa conversa minha", sem a consulta de origem, com o histórico usado na pergunta seguinte | Teste do caso de uso e passo manual (relato do humano) | Passou |
| 7 | Nada liga quem recebe a quem compartilhou; token só como hash; nada em `consultas` | Testes do adaptador SQLite e dos casos de uso | Passou |
| 8 | Três pontos na barra lateral: compartilhar e "Exportar .json" sem pseudônimo, `consulta_id` nem votos | `tests/app/test_exportacao.py` e passo manual (relato do humano) | Passou |
| 9 | RF20, ADR-0034, `dados.md`, `visao-geral.md` e glossário | Conferência dos documentos (`dados.md:180`, `funcionais.md`, glossário) e, nesta rodada, o aceite da exportação no RF20 (`funcionais.md` e `requisitos.md` da skill) | Passou |
| 10 | `lint-imports` e `tests/arquitetura` | Comandos abaixo | Passou |
| 11 | Testes passam | `uv run pytest` | Passou |

```
$ uv run pytest
========== 1586 passed, 4 deselected, 5 warnings in 92.59s (0:01:32) ==========
$ uv run lint-imports
Interface e CLIs sem portas (R4, SPEC-034) KEPT
Contracts: 16 kept, 0 broken.
$ uv run pytest tests/arquitetura -q   # rodada em e625c61
15 passed in 2.04s
(pytest 1586 passed e lint-imports 16 kept: rodada em e1c4937, código idêntico)
```


## Revisão acadêmica

**Data:** 2026-11-22. **Commit revisado:** `a5d7363`. Revisão incremental, a pedido do humano: a revisão completa foi feita em `c24ee8e`; de lá até `a5d7363` mudaram só o aceite da exportação no RF20 (tarefa 12, em `funcionais.md` e na referência da skill), a correção do `SKILL.md` e o registro da verificação, sem código. O aceite confere com o comportamento testado (só o dono exporta, sem pseudônimo, `consulta_id` nem votos) e nenhum ponto novo pediu decisão.

**CBBs e objetivo:** instrumenta o KM B5 (Compartilhamento), pelo RF20; toca o KM B3 na permissão por projeto (ADR-0016). Serve à instanciação do artefato, na etapa de demonstração da DSR. Não muda o `responder`, o índice, a taxonomia nem a avaliação (RF19).

**Passaram sem ressalva:** rastreio do compartilhamento ao RF20 e ao KM B5; RAG agêntico (nada tocado); taxonomia e A3; avaliação com o mesmo `responder`; reprodutibilidade e segredos (o histórico já está mascarado, RF18); escopo fechado; verbos de CBB ("instrumenta", sem "implementa").

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| A exportação em JSON contradiz o ADR-0034, que rejeita exportar porque tira o conteúdo do controle de acesso e da revogação | Aceitar como está | Aceito. Delimitação para o texto: só o dono exporta, o arquivo traz o que ele já lê, e o arquivo, uma vez baixado, escapa da revogação. O ADR-0034 não muda |
| A exportação não tem requisito próprio | Critério no RF20 | Tarefa 12 |
| A exportação está fora do caminho crítico (regra 10 da skill) | Aceitar como está | Aceito: pedido do humano, prioridade Could, esforço pequeno |
| Nenhuma métrica mede compartilhar nem exportar | Aceitar como está | Aceito: a rodada não exercita a interface. Entra no texto como mecanismo do KM B5; a contagem no painel fica como sugestão (insumo para o KM B6) |
| `SKILL.md` dizia "RF01–RF19" | Corrigido na revisão | `SKILL.md`, tabela "Onde está cada coisa" |

**Para o texto:** a descrição do mecanismo de compartilhamento no Cap. 4 (link interno com token em hash, um link ativo por conversa, fotografia pela última mensagem, permissão conferida no núcleo a cada abertura, nada que ligue quem recebe a quem compartilhou), como instrumento do KM B5 sem métrica própria. Perguntas que a banca pode fazer: por que o link exige login e permissão em vez de ser público; o que impede o vazamento de repositório privado; por que a exportação em JSON não passa pela revogação.

## Desvios e notas

- **Roadmap de 2026-11-22:** o humano escolheu, entre quatro opções, o link interno com continuação (opção A). Também antecipou a entrega para antes do fluxo de avaliação. A entrega é F2: não muda as respostas avaliadas.
- **KM B5 sem métrica própria:** o compartilhamento instrumenta o KM B5 (Compartilhamento), mas nenhuma métrica da avaliação o mede, porque a rodada não exercita a interface. No texto, entra como descrição do mecanismo. A contagem no painel fica como sugestão.
- **Base da URL do link:** decidida no `/plano`: `st.context.url`, sem configuração nova (ver "Decisões do plano").
- **Login e link (`/plano`, 2026-11-22):** conferido no código do Streamlit 1.66 que o callback do login redireciona para a raiz. O critério 2 passou a dizer que quem não estava logado recebe o aviso para abrir o link de novo, e isso entrou no "Fora do escopo".
- **`/implementar` (2026-11-22), ajustes dentro do plano:** `_projeto` de `aplicacao/chat/conversas.py` virou `projeto_por_id`, público, porque o novo módulo o usa e a guarda de arquitetura recusa importar nome privado (N4: o módulo foi dividido). O teste do chat que conferia "nenhum popover" passou a filtrar pelo rótulo "Comentar", já que a conversa agora tem o popover "Compartilhar". O `_servicos` de `tests/app/test_chat.py` repassa argumentos extras ao `servicos_falsos`. O botão de compartilhar ficou em `app/compartilhar.py`, ao lado de `copiar.py`, em vez de dentro do `chat.py`, que caiu de 325 para 284 linhas.
- **Três pontos na barra lateral (2026-11-22, tarefa 10, pedido do humano):** o `st.popover` do cabeçalho virou um botão `:material/more_vert:` ao lado de cada conversa, que abre o `st.dialog` "Compartilhar conversa". Diálogo, e não popover, porque o popover sempre mostra a seta (⋮⌄) e o conteúdo rodaria para cada conversa a cada rerun. O diálogo fica aberto pelo `session_state` e fecha no `on_dismiss`. Os avisos (revogado, erro) ficam dentro do diálogo: um `st.toast` no callback de um botão do diálogo, que reroda só o fragmento, deixou a página em branco. A linha é um `st.container(horizontal=True, wrap=False)`, porque o `st.columns` tem largura mínima de 128px e não cabe na barra. O ícone vai no rótulo do botão, que a guarda de rótulos não deixa vazio.
- **Exportação em JSON (2026-11-22, tarefa 11, pedido do humano):** saiu do "Fora do escopo", que só citava Markdown e PDF. Entrou no RF20 como parte do compartilhamento (KM B5) em vez de virar RF próprio; se o humano preferir um RF21, é só separar. Ficam de fora do arquivo o pseudônimo, o `consulta_id` e os votos, e o depurador do modo desenvolvedor, como na vista compartilhada.
- **Pendências que a entrega toca, sem travar:** "Retenção dos dados pessoais" (a tabela nova também guarda dados) e "Bolsistas e repositórios privados no endereço público".
