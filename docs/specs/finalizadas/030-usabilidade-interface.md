# SPEC-030: Revisão de estilo e usabilidade da interface

- **Status:** Concluída (2026-10-22)
- **Tipo:** feat
- **Requisitos:** RF06, RF12, RF13, RF14, RF02, RF16, RF17, RF04, RNF06
- **CBBs:** B2, Suporte
- **ADRs relacionados:** ADR-0001, ADR-0005
- **Depende de:** SPEC-007, SPEC-008, SPEC-013, SPEC-029
- **Marco:** Complementos
- **Branch:** `feat/030-usabilidade-interface`
- **PR:** [#32](https://github.com/gabriel04alves/rag-fabrica/pull/32)

## Objetivo

As páginas do app passam por uma revisão de estilo, de disposição e de usabilidade: tema único, uma ordem e uma largura de página por tipo de tela, estados vazios que dizem o que fazer, retorno de carregamento e de erro, rótulos acessíveis, confirmação nas ações destrutivas e vocabulário consistente. A revisão parte de uma auditoria guiada pelas skills `developing-with-streamlit` e `ui-ux-pro-max`, que dizem qual a melhor disposição e orientação dos elementos em cada página. Serve a quem usa o chat e a quem administra, às capturas do Cap. 4 e à utilidade percebida do objetivo 5. Pedido do humano no roadmap de 2026-10-20, com o uso das skills pedido no `/plano` de 2026-10-21.

As telas cobertas são doze: as três de entrada (Entrar, Sem acesso e Termo de consentimento, em `sessao.py`), Chat, Minha conta, Documento (a citação) e as seis de admin (Inventário, Projetos, Repositórios, Documentos, Painel e Usuários).

## Fora do escopo

- CSS ou HTML customizado, fontes externas e animações; o `unsafe_allow_html` segue desligado. O estilo vem do tema em `config.toml` e dos elementos nativos. A paleta da `ui-ux-pro-max` entra como ponto de partida; as fontes que ela sugere (Outfit, Work Sans) não entram.
- Funcionalidade nova, salvo a busca nas conversas, pedida pelo humano na revisão de 2026-10-22: é um filtro de título na interface, sobre a lista que o núcleo já devolve (RF06). O feedback (SPEC-018), o mermaid (SPEC-019), o login (SPEC-014) e a permissão por projeto (SPEC-022) já existem e entram na revisão só pela apresentação, sem mudar o comportamento. A página de configuração (SPEC-017), os modelos (SPEC-026), sugestões de pergunta no chat e resposta em streaming ficam de fora.
- Mudança no núcleo, nos casos de uso, no `responder` ou no prompt. Uma melhoria que pedir dado novo do núcleo vira sugestão nesta spec.
- Teste de usabilidade com bolsistas (pendência "Com o Fábio").
- Páginas que ainda não existem: elas seguem as convenções que esta spec registra.
- Confirmação por `st.dialog`: o `AppTest` não alcança o botão dentro do diálogo depois do rerun (teste feito no `/plano`), e o critério de confirmação precisa de teste. A confirmação segue com caixa de seleção e botão.

## Pronto quando

- [x] A auditoria das doze telas, com as skills `developing-with-streamlit` e `ui-ux-pro-max` (referências e buscas listadas no Plano), fica registrada nesta spec; cada achado está marcado como corrigido, sugestão ou fora do escopo (passo descrito na Verificação).
- [x] As convenções de interface ficam em `docs/arquitetura/interface.md`: a disposição por tipo de tela (ordem dos elementos, largura, agrupamento, onde fica a ação principal e onde fica a destrutiva), títulos, ícones por ação, vocabulário, estados vazios e mensagens. As doze telas as seguem, conferido na auditoria de depois.
- [x] O tema fica em `src/rag_fabrica/app/.streamlit/config.toml`, ao lado do script principal, para valer no `uv run` e no contêiner; o texto principal e o texto dos botões primários têm contraste de ao menos 4,5:1 sobre o fundo (WCAG AA), nos modos claro e escuro, com um teste que calcula a razão a partir do arquivo.
- [x] As páginas de tabela larga (Inventário, Repositórios, Documentos e Painel) usam o layout largo; o chat e as páginas de leitura ficam no centrado (teste `AppTest`).
- [x] Cada tela sem dados (sem projetos, sem repositórios, sem documentos, sem consultas, chat sem escopo, documento sem índice) diz o que fazer a seguir e onde (teste `AppTest`).
- [x] As ações que esperam o worker ou o LLM mostram retorno de carregamento, o chat não aceita uma segunda pergunta enquanto responde, e os erros aparecem em português, sem traceback, sem o texto cru nem o nome da exceção (teste `AppTest`; RF18, RNF06).
- [x] Todo widget das doze telas tem rótulo não vazio, e as ações destrutivas (remover projeto, repositório e documento) ficam no fim do cartão, separadas das ações de rotina, e pedem confirmação (teste `AppTest`).
- [x] No chat, cada fonte mostra rótulo clicável, classe e autores pelo handle, e a abstenção fica visualmente distinta de uma resposta (teste `AppTest`; RF12, RF13, RF14).
- [x] Capturas das telas, antes e depois, ficam registradas para o Cap. 4 (passo manual descrito na Verificação).
- [x] No chat, a barra lateral traz "Nova conversa", a busca por título e a lista de conversas da mais recente para a mais antiga, uma linha por conversa; as fontes da resposta ficam num expander recolhido, com os links clicáveis (teste `AppTest`; RF06, RF12).
- [x] Inventário e Repositórios são uma página só, com uma tabela de todos os repositórios da organização e a situação no índice; ingerir e reingerir ficam em destaque, no topo e como ação principal do cartão (teste `AppTest`; RF02, RF16).
- [x] Os campos de edição (nome e composição do projeto, acesso, projetos do documento, papel e ativação da conta) gravam ao mudar, sem botão "Salvar"; criar, enviar e remover seguem com botão, e a remoção com confirmação (teste `AppTest`).
- [x] Todo campo das telas tem um ícone no rótulo que diz do que ele trata (teste `AppTest` transversal).
- [x] A navegação fica na barra lateral: no topo, "Configurações" com as páginas de admin à vista (só para admin; fora do chat, abaixo de "Voltar ao chat"), e no fim o menu da conta com Perfil e Sair; Sair só aparece com login Google (teste `AppTest`).
- [x] `uv run lint-imports` passa (RNF01).
- [x] Testes passam.

### O que mudou no `/plano`

- **Doze telas, não cinco.** Desde o rascunho entraram Minha conta, Usuários e as telas de entrada (SPEC-014), Documentos e Documento (SPEC-016), o feedback (SPEC-018), o mermaid (SPEC-019) e o acesso por projeto (SPEC-022). Os requisitos ganham RF17 (feedback) e RF04 (documentos), só pela apresentação.
- **Disposição explícita.** A pedido do humano, a auditoria usa as skills para decidir a ordem, a largura e o agrupamento dos elementos; viraram dois critérios (convenções de disposição e layout por página).
- **Lugar do tema.** O Streamlit lê o `.streamlit/config.toml` ao lado do script principal antes do da pasta de trabalho. Na raiz do repositório o tema não entraria na imagem, que só copia `src/` (`docker/Dockerfile`).
- **Contraste testado** a partir do arquivo de tema, nos dois modos, em vez de um cálculo à mão.
- **Confirmação por diálogo** foi descartada (Fora do escopo), e a remoção de documento entrou no critério.

## Plano

### Como as skills entram

A auditoria é a primeira tarefa e decide o resto. Para cada tela, o agente confere o código e a tela rodando contra:

| Skill | O que dá | Referências e buscas |
| --- | --- | --- |
| `developing-with-streamlit` | Disposição e orientação dos elementos no Streamlit: o que vai na barra lateral, quando usar contêiner horizontal, colunas, expander ou formulário, alinhamento de linhas que misturam campos e botões, cartões de altura igual, layout largo ou centrado, ícones Material, `st.caption` contra `st.info`, rótulos, `alt=` em tabelas e gráficos, tema por `config.toml` | `references/layouts.md`, `design.md`, `theme.md`, `chat-ui.md`, `dashboards.md`, `selection-widgets.md`, `data-display.md`, `testing.md` e a lista de boas práticas do `SKILL.md` |
| `ui-ux-pro-max` | Usabilidade e acessibilidade independentes da biblioteca: contraste, hierarquia, estados vazios, retorno de carregamento, clareza do erro, confirmação de ação destrutiva, rótulo visível, ação principal única | Prioridades 1, 2, 5, 8 e 9 de `references/quick-reference.md`; buscas `--domain ux` por estado vazio, confirmação destrutiva, carregamento, mensagem de erro e hierarquia; `--design-system` só para a paleta |

As buscas da `ui-ux-pro-max` já feitas no `/plano` deram: estado vazio com mensagem e ação; confirmação antes de remover e aviso breve de sucesso; carregamento proporcional à espera, sem tela congelada; erro anunciado e perto do campo; títulos em ordem. O `--design-system` sugeriu estilo minimalista para ferramenta interna, primária `#2563EB` e texto `#0F172A` sobre branco; as fontes e o padrão "hero + CTA" são de página de marketing e não se aplicam.

Achados prévios, da leitura do código, que a auditoria confirma ou descarta:

| Tela | Achado | Referência |
| --- | --- | --- |
| Todas | Sem tema: não há `config.toml`. Layout único centrado, mesmo nas tabelas de 9 e 19 colunas. | `theme.md`, `design.md` (layout) |
| Chat | A fonte não mostra a classe (A1 a A5); o erro inesperado mostra o nome da exceção; o `st.chat_input` aceita outra pergunta durante a resposta; o título "RAG da Fábrica" não bate com o menu "Chat". | RF12, `chat-ui.md` (`submit_mode`) |
| Repositórios | "Confirmo a remoção" e "Remover" ficam na mesma linha de Sincronizar, Reindexar e Pausar: ação destrutiva junto da rotina. | `layouts.md`, confirmação destrutiva |
| Projetos | Botões "Salvar" e "Remover" sem objeto no rótulo nem ícone; cartão longo com cinco seções. | `design.md` (ícones), rótulo claro |
| Painel | Linhas de métricas em contêiner horizontal, com larguras desiguais; as métricas vazias aparecem antes do aviso de "sem dados". | `dashboards.md`, `layouts.md` (cartões iguais) |
| Admin | Estados vazios com textos e títulos em formatos diferentes; avisos de sucesso e erro com ícones diferentes por página. | estado vazio, consistência |

### Módulos tocados

| Onde | O que muda | Serve a |
| --- | --- | --- |
| `src/rag_fabrica/app/.streamlit/config.toml` (novo) | Tema com `[theme.light]` e `[theme.dark]`: primária, fundo, texto, raio e borda dos widgets; sem fontes externas | Todas as telas; RNF06 pela legibilidade |
| `src/rag_fabrica/app/interface.py` (novo) | Peças pequenas das convenções, sem regra de negócio: `estado_vazio(titulo, texto)`, `mensagem_de_falha()`, `confirmar_remocao(nome, chave)`, o mapa de ícones por ação e o rótulo da classe | Repete-se nas doze telas; um lugar só para o vocabulário |
| `src/rag_fabrica/app/app_pages/*.py`, `sessao.py`, `main.py` | Disposição, layout por página (`st.set_page_config(layout=...)`, que é aditivo por página no Streamlit 1.66), estados vazios, mensagens, rótulos, ícones e confirmação, conforme a auditoria | RF06, RF12–RF14, RF02, RF16, RF17, RF04 |
| `src/rag_fabrica/app/tabelas.py` | Rótulos de coluna e vocabulário da situação, se a auditoria pedir | RF02, RF16 |
| `docs/arquitetura/interface.md` (novo) e `visao-geral.md` | Convenções; a visão geral aponta para elas e cita o `interface.py` | Páginas futuras |
| `tests/app/` | Testes `AppTest` por critério e `test_tema.py`, que lê o TOML com `tomllib` e calcula a razão de contraste da WCAG | Verificação |

Sem porta, adaptador, tabela, migração ou dependência nova. O `interface.py` fica em `app/`, sob os contratos atuais do import-linter: não importa núcleo além de `dominio`, nem o `responder`, nem os casos de uso do worker. Nenhum contrato novo.

### Rastreio

- **RF e CBB:** chat e fontes servem B2 (RF06, RF12, RF13, RF14) e a autoria B4 pela exibição (RF13); as páginas de admin servem Suporte (RF02, RF04, RF16).
- **Métrica da avaliação:** nenhuma muda. A CLI de avaliação não passa pela interface, e o `responder` fica igual (RF19). A entrega serve o objetivo 5 (utilidade percebida) e as capturas do Cap. 4; a taxa de votos positivos do painel (RF17) é o indicador indireto.

### Como cada critério será verificado

| Critério | Verificação |
| --- | --- |
| Auditoria | Tabela de achados nesta spec, com o estado de cada um; passo manual de abrir as doze telas com o app rodando |
| Convenções | Revisão do `interface.md` com o humano e a auditoria de depois |
| Tema e contraste | `tests/app/test_tema.py`: razão ≥ 4,5:1 para texto sobre fundo e texto do botão sobre a primária, nos dois modos |
| Layout por página | `AppTest` confere o `layout` pedido em cada página |
| Estados vazios | `AppTest` com serviços falsos vazios, uma asserção por tela |
| Carregamento e erros | `AppTest` com gerador que falha: mensagem em português, sem nome nem texto da exceção; `submit_mode="disable"` no chat |
| Rótulos e confirmação | `AppTest` percorre as telas e confere rótulo não vazio em todo widget; remover fica desabilitado sem a confirmação |
| Fontes e abstenção | `AppTest` no chat: link, classe e handle; abstenção em `st.info` sem fontes |
| Capturas | Passo manual: antes, na primeira tarefa; depois, na última |

### Riscos

| Risco | Mitigação |
| --- | --- |
| O tema ao lado do script não ser lido pelo `st.App` do `servidor.py` | Conferir na tarefa 3, com o app rodando; se falhar, um `config.toml` na raiz e um `COPY` no Dockerfile |
| Escopo crescer com a auditoria | Achado que pede funcionalidade ou dado novo do núcleo vira sugestão |
| Prazo: a SPEC-030 cede a vez se a avaliação não puder começar até 2026-10-27 | Tarefas pequenas; a auditoria e o tema já entregam valor sozinhos |
| `AppTest` lento em `/mnt/c` (pendência "Suíte lenta") | Rodar a suíte num disco Linux, como na SPEC-029 |
| Capturas dependem do ambiente com dados reais | O agente as faz com a extensão do Chrome, em modo local, sobre uma cópia de `dados/` |

ADR novo: nenhum. Dependência nova: nenhuma.

### Auditoria das telas (tarefa 1, 2026-10-21)

Feita com o código e com o app rodando no Chrome (extensão Claude in Chrome), em modo local, sobre uma cópia de `dados/` (1 projeto, 2 repositórios no índice, 46 no inventário, 16 conversas). As capturas de antes estão em [`docs/capturas/030/antes/`](../../capturas/030/antes/). A tela Entrar foi vista numa segunda instância com `RAG_LOGIN=google`, sem fazer login. A tela Sem acesso e a página Documento sem dados ficaram só na leitura do código.

Referências: **S** = `developing-with-streamlit` (arquivo de `references/`), **U** = `ui-ux-pro-max` (regra de `quick-reference.md` ou busca `--domain ux`).

**Estrutura: onde cada funcionalidade fica**

| # | Achado | Referência | Decisão |
| --- | --- | --- | --- |
| E1 | O menu Admin segue a ordem em que as páginas foram criadas (Inventário, Projetos, Repositórios, Documentos, Painel, Usuários), não o caminho do admin. Para o primeiro uso, o caminho é levantar e ingerir, acompanhar o índice, agrupar em projetos, anexar documentos e liberar as pessoas; o painel é o acompanhamento. | U `nav-hierarchy`, `navigation-consistency` | Corrigir (t. 8): Inventário, Repositórios, Projetos, Documentos, Usuários, Painel |
| E2 | O envio de documentos fica dentro do cartão de cada projeto. A página Documentos, onde o admin procura documentos, só manda voltar a Projetos. Vincular e desvincular existem nas duas páginas, com controles diferentes. | U `empty-nav-state`, `redundant-entry`; S `layouts.md` | Corrigir (t. 6): o envio vai para Documentos, com o projeto escolhido no formulário. No projeto, os documentos viram uma escolha igual à dos repositórios (multiselect e "Salvar documentos") |
| E3 | Projetos empilha um cartão por projeto, cada um com nome, repositórios e três expanders. Repositórios, Documentos e Usuários seguem outro padrão: tabela no topo, seletor e cartão do item. Com mais projetos, a página vira uma rolagem longa. | U `navigation-consistency`, `progressive-disclosure` | Corrigir (t. 6): tabela-resumo, seletor e cartão do projeto escolhido; "Criar projeto" vira formulário de uma linha |
| E4 | O inventário não diz quais repositórios já estão no índice; o admin precisa abrir Repositórios para saber. | U `redundant-entry` | Corrigir (t. 7): coluna "No índice", juntando `listar_inventario` e `estado_dos_repositorios` na página, sem dado novo do núcleo |
| E5 | Em Repositórios, as ações (Sincronizar, Reindexar, Pausar) ficam abaixo de uma tabela de 56 ramos: o admin rola para agir. | S `layouts.md` (ordem), U `content-priority` | Corrigir (t. 6): no cartão, nome e situação no topo, ações logo abaixo, ramos num expander |

**Transversais**

| # | Achado | Referência | Decisão |
| --- | --- | --- | --- |
| T1 | Sem tema. A primária padrão `#FF4B4B` com texto branco tem 3,30:1 (abaixo de 4,5:1), e o vermelho em "Nova conversa", nos chips dos multiselects e em "Salvar" se lê como erro ou ação destrutiva. | U `color-contrast`, `color-semantic`; S `theme.md` | Corrigir (t. 3): primária azul, testada nos dois modos |
| T2 | O botão "Deploy" e o menu de desenvolvedor aparecem no topo, sem uso para quem consulta. | S `theme.md`, `cli.md` | Corrigir (t. 3): `client.toolbarMode = "minimal"` |
| T3 | Uma exceção não tratada mostra o traceback (`client.showErrorDetails` padrão `full`), o que pode expor caminho e dado (RF18). | U `error-clarity` | Corrigir (t. 3): `showErrorDetails = "none"`; os erros esperados seguem com mensagem própria |
| T4 | O título de página (2,75rem) pesa mais que o conteúdo, sobretudo em Minha conta e Documentos. | U `font-scale`, `visual-hierarchy` | Corrigir (t. 3): `headingFontSizes` menores no tema |
| T5 | Todas as páginas no layout centrado: o Inventário mostra 6 de 19 colunas, Repositórios 5 de 9, e o Painel corta a tabela de lacunas. | S `design.md` (page config) | Corrigir (t. 6 e 7): layout largo em Inventário, Repositórios, Documentos e Painel |
| T6 | Placeholder dos multiselects em inglês ("Choose options"). | RNF06 | Corrigir (t. 5 a 8): `placeholder` em português em todo `selectbox` e `multiselect` |
| T7 | O aviso do modo local é um `st.warning` amarelo no topo de toda página e disputa a atenção com o título. | S `design.md` ("caption over info") | Corrigir (t. 8): legenda com um selo laranja |
| T8 | Estados vazios com formatos diferentes. Dizem para onde ir, mas sem link. | U `empty-states`; S `design.md` | Corrigir (t. 4): `estado_vazio` com título, texto e, para o admin, o link da página certa |
| T9 | Botões sem objeto no rótulo ("Salvar", "Remover") e a mesma ação com ícones diferentes; "Remover" de Projetos sem ícone. | S `design.md` (ícones); U `icon-context` | Corrigir (t. 4 e 6): rótulo verbo + objeto e um mapa de ícones por ação |
| T10 | As classes aparecem como o valor cru do `Enum`, sem acento ("A2 documentacao", "A3 raciocinio"), no Painel; no envio, como "Documentação (A2)". | RNF06; ADR-0015 | Corrigir (t. 7): um rótulo por classe em `tabelas.py`, com o nome e o código da tese |
| T11 | A visibilidade do inventário vem como "publico", sem acento. | RNF06 | Corrigir (t. 7): rótulo na tabela |

**Chat**

| # | Achado | Referência | Decisão |
| --- | --- | --- | --- |
| C1 | A fonte não mostra a classe. | RF12 | Corrigir (t. 5) |
| C2 | A lista de fontes tem o mesmo peso da resposta: oito links de duas linhas dobram o tamanho da mensagem, e o nome da organização se repete em cada link. | U `visual-hierarchy`, `whitespace-balance` | Corrigir (t. 5): fontes em legenda (`st.caption`), com o repositório sem a organização, a classe e os autores; continuam visíveis e clicáveis |
| C3 | O erro inesperado mostra o nome da exceção (`ServerError`). | U `error-clarity`, `error-recovery`; RNF06 | Corrigir (t. 5): mensagem com causa provável e o que fazer |
| C4 | O `st.chat_input` aceita outra pergunta enquanto a resposta é gerada. | U `loading-buttons`; S `chat-ui.md` (`submit_mode`) | Corrigir (t. 5): `submit_mode="disable"` |
| C5 | O título "RAG da Fábrica" não bate com o menu "Chat" e não diz em que conversa se está. | U `nav-state-active` | Corrigir (t. 5): "Nova conversa" ou o título da conversa aberta |
| C6 | Na conversa nova, um vão vazio separa o escopo da caixa de pergunta, sem dizer o que perguntar nem que a resposta cita as fontes. | U `empty-states` | Corrigir (t. 5): orientação curta abaixo do escopo |
| C7 | Lista de conversas: títulos repetidos, centralizados e quebrando em duas linhas; projeto e data só no tooltip. | U `truncation-strategy`; S `layouts.md` (barra lateral) | Corrigir (t. 5): conversas agrupadas por projeto na barra lateral |
| C8 | O retorno de carregamento (`st.spinner`) e a abstenção em `st.info`, com ícone próprio, já atendem. | U `loading-indicators`; RF14 | Sem mudança |

**Admin**

| # | Achado | Referência | Decisão |
| --- | --- | --- | --- |
| A1 | Repositórios: "Confirmo a remoção" e "Remover" na mesma linha das ações de rotina. | U `destructive-emphasis`, `confirmation-dialogs` | Corrigir (t. 6): expander "Remover repositório" no fim do cartão |
| A2 | Repositórios: os botões ficam desabilitados durante um job ou com o repositório pausado, sem dizer por quê. | U `disabled-states`, `error-clarity` | Corrigir (t. 6): legenda com o motivo |
| A3 | Painel: as métricas ficam num contêiner horizontal com larguras desiguais, e os cartões de gráfico têm alturas diferentes. | S `dashboards.md`, `layouts.md` (cartões iguais) | Corrigir (t. 7): colunas com `height="stretch"` |
| A4 | Painel: as métricas vazias ("–") aparecem antes do aviso "Sem dados". | U `empty-states` | Corrigir (t. 7): o aviso vem antes |
| A5 | Usuários: atende; "Salvar" sem objeto. | T9 | Corrigir (t. 7) |

**Fora do escopo ou sugestão**

| # | Achado | Decisão |
| --- | --- | --- |
| F1 | Perguntas de exemplo em pílulas no chat vazio (S `chat-ui.md`) | Sugestão: depende do golden (SPEC-004) |
| F2 | Resposta em streaming (`st.write_stream`) | Fora do escopo: muda o `Gerador` e o `responder` |
| F3 | Escolher o repositório clicando na linha da tabela | Fora: o `AppTest` não simula a seleção de linhas (aprendizados de 2026-10-18) |
| F4 | Confirmação por `st.dialog` | Fora: o `AppTest` não alcança o botão do diálogo |
| F5 | Fonte própria (a `ui-ux-pro-max` sugeriu Outfit e Work Sans) | Fora: sem fontes externas |

### Revisão do humano (2026-10-22)

Depois da verificação de `28afdf5`, o humano pediu mudanças de disposição e de navegação. As decisões abaixo foram tomadas com ele; R1 a R9 são pedidos dele, R10 a R12 vieram da investigação que ele pediu ("ver se há mais algo que faz sentido alterar").

| # | Pedido ou achado | Decisão |
| --- | --- | --- |
| R1 | A barra lateral do chat está feia, confusa e mal formatada: títulos centralizados, quebrando em duas linhas e agrupados por projeto. | Lista plana, da mais recente para a mais antiga, com cabeçalhos de data (Hoje, Ontem, Últimos 7 dias, Mais antigas). Uma linha por conversa, com o projeto e a data na dica. Alinhada à esquerda com `st.page_link` e `?conversa=<id>`, que deixa a conversa com endereço próprio; se o link não reabrir a página, botão terciário com `wrap=False` (t. 11) |
| R2 | A conversa mais recente no topo. | Pela data de criação, que o núcleo já devolve em ordem (`ORDER BY criada_em DESC`). Ordenar pela última mensagem pede dado novo do núcleo: sugestão (t. 11) |
| R3 | ~~O escopo da conversa nova (as "configurações") vai para a barra lateral.~~ Corrigido pelo humano durante a tarefa 12: as "configurações" são a navegação (Minha conta, Admin e afins), não o escopo. | O escopo segue no corpo do chat; a barra lateral fica com a navegação, como no ChatGPT e no Claude: nova conversa, busca e conversas em cima, menus Admin e da conta no fim (t. 16) |
| R4 | Busca nas conversas. | Campo `type="search"` acima da lista, que filtra por título e projeto, sem acento e sem caixa. Busca no texto das mensagens pede caso de uso novo: sugestão (t. 11) |
| R5 | Fontes recolhidas na resposta. | Expander "Fontes (n)", fechado, dentro da mensagem; as marcas `[n]` seguem no texto e os links seguem clicáveis (RF12). Reverte a decisão das fontes em legenda (t. 11) |
| R6 | Menos páginas: Inventário e Repositórios numa só, com reingerir em evidência. | Página "Repositórios" com uma tabela só: toda a organização, com situação no índice, linguagem, linhas de código, último commit, ramos, ponta indexada, chunks por classe, último job e erro. As métricas do levantamento (issues, PRs, semestres e anos) ficam no CSV. No topo: "Atualizar inventário", os CSVs e "Ingerir selecionados" como ação principal. O cartão vale para qualquer repositório: fora do índice, "Ingerir"; no índice, "Reingerir" como ação principal (o antigo Sincronizar), "Reindexar", "Pausar", os ramos e a remoção. Os pedidos ao worker ficam no fim. O Admin fica com cinco páginas (t. 12) |
| R7 | Menos botões de confirmação nas telas de edição: o campo já grava com Enter. | Gravar ao mudar (`on_change`) no nome do projeto (Enter ou sair do campo), nos repositórios e documentos do projeto, na visibilidade e nos membros, nos projetos do documento e no papel e na ativação da conta. Cada gravação dá um aviso breve; o erro aparece abaixo do campo. Ficam com botão: criar projeto, adicionar conta, enviar documento, enviar versão nova, salvar a descrição (que reindexa o documento e gasta embedding) e a remoção, que mantém a confirmação (t. 13) |
| R8 | Ícones que digam do que se trata cada campo. | Um mapa de ícones por campo em `interface.py` (projeto, repositório, documento, nome, membros, visibilidade, e-mail, papel, ativo, classe, arquivos, descrição, período, busca), no rótulo de todo widget, com `:material/...:` (t. 14) |
| R9 | "Minha conta" abre um menu com Sair e o perfil. | Menu com o nome da pessoa no fim da barra lateral (`st.menu_button`), com "Perfil" e "Sair", que chama `st.logout()`. No modo local não há Sair (t. 10, refeita na t. 16) |
| R10 | Usuários mistura "Nova conta" com as contas existentes no mesmo seletor, e o mesmo botão cria e edita. | Como em Projetos: "Adicionar conta" num formulário de uma linha no topo; o seletor só lista as contas existentes, que gravam ao mudar (t. 13) |
| R11 | Células vazias aparecem como "None" nas tabelas (Documentos: Partes, Chunks, Indexado em). | Contorno em `tabelas.py`: texto "—" no lugar do nulo nas colunas de texto e número; nas de data, o vazio. Antes era sugestão (t. 14) |
| R12 | A lista de conversas não dá referência de tempo. | Os cabeçalhos de data de R1 resolvem (t. 11) |
| R13 | O perfil acima de "Nova conversa"; o menu Admin, chamado "Configurações", no fim (pedido durante a tarefa 13). Depois, na tarefa 15, o humano pediu para inverter: Configurações no topo e o perfil no fim. | Menu "Configurações" no topo da barra lateral e menu da conta no fim, cada um separado do chat por um divisor. Na tela, "Admin ›" vira "Configurações ›"; no código, as páginas seguem como de admin (t. 16) |
| R14 | Ajustar a visualização da barra lateral: tamanho e cor das fontes (pedido durante a tarefa 13). | Tema `[theme.light.sidebar]` e `[theme.dark.sidebar]`: fundo num tom próprio e texto slate, com o contraste testado; `paddingTop` menor; títulos das conversas em `:small[...]`. O tema não tem tamanho de fonte só para a barra lateral (t. 17) |
| R15 | As Configurações fora do menu recolhido, todas à vista; quando a barra lateral muda (fora do chat), a ordem acompanha: voltar no topo, Configurações em seguida (pedido no `/implementar` de 2026-10-22). | As cinco páginas viram `st.page_link` à vista sob a legenda "Configurações", e a atual fica destacada pelo próprio link. No chat: Configurações, divisor, "Nova conversa", a busca, as conversas e a conta. Nas outras páginas: "Voltar ao chat" no topo, divisor, Configurações (só admin) e a conta. Escolhido com o humano: os cinco links também no chat, para a barra mudar só no meio (t. 18) |

Riscos da revisão:

| Risco | Mitigação |
| --- | --- |
| Prazo: a SPEC-030 cede a vez se a avaliação não puder começar até 2026-10-27 | As tarefas 10 a 14 são independentes; a ordem é a do valor para quem usa (navegação e chat primeiro) |
| Gravar ao mudar grava por engano | Cada gravação avisa; a ação que custa (descrição, que reindexa) e a destrutiva seguem com botão |
| O `st.page_link` para a própria página não reabrir com o parâmetro | Conferir no Chrome na tarefa 11; o plano B é o botão com `wrap=False` |
| Testes `AppTest` atuais dependem dos botões e da página Inventário | Cada tarefa reescreve os testes da tela que muda |

ADR novo: nenhum. Dependência nova: nenhuma. Sem mudança no núcleo.

### Auditoria de depois da revisão (tarefa 15, 2026-10-22)

No Chrome, em modo local, sobre uma cópia de `dados/`, com as regras da `ui-ux-pro-max` (`references/quick-reference.md`, prioridades 1, 4, 6, 8 e 9) e buscas `--domain ux` por gravação automática, rótulo com ícone, navegação lateral e célula vazia. As capturas estão em [`docs/capturas/030/revisao/`](../../capturas/030/revisao/).

| # | Achado | Regra | Decisão |
| --- | --- | --- | --- |
| U1 | O título longo da conversa termina em reticências, e a dica só mostrava projeto e data. | `truncation-strategy` | Corrigido: o título inteiro na dica |
| U2 | Os avatares padrão do chat são vermelho e laranja, fora da paleta azul; o vermelho se lê como erro. | `color-semantic`, `consistency` | Corrigido: `:material/person:` e `:material/smart_toy:`, no tom do tema |
| U3 | Nas páginas de gestão, a barra lateral não dizia onde se está. | `nav-state-active` | Corrigido: "Configurações · Painel" no rótulo do menu |
| U4 | O eixo do gráfico por dia saía em inglês ("Wed 23", "October"). | RNF06 | Corrigido: `st.altair_chart` com o eixo em dd/mm |
| U5 | Repositórios tem duas ações principais ("Ingerir selecionados" e "Reingerir"). | `primary-action` | Mantido: pedido do humano (R6); uma fica na página e a outra no cartão |
| U6 | "Remover" não usa a cor de perigo. | `destructive-emphasis` | Fora do escopo: o Streamlit não tem botão vermelho sem CSS; a remoção segue recolhida no fim do cartão, com confirmação |
| U7 | O espaço entre as conversas na barra lateral é o do botão terciário. | `whitespace-balance` | Fora do escopo: pede CSS |
| U8 | Gravar ao mudar avisa cada gravação, e a recusa aparece abaixo do campo. | Forms: Submit Feedback, Error Placement | Sem mudança |
| U9 | Ícone e texto em todo rótulo; a busca tem a lupa no campo e o rótulo recolhido para leitor de tela. | `input-labels`, `icon-context` | Sem mudança |

## Tarefas

Cada tarefa é um commit; as de código têm teste.

- [x] 1. Auditoria das doze telas com as duas skills e capturas de antes; tabela de achados nesta spec, capturas em `docs/capturas/030/antes/`.
- [x] 2. Convenções em `docs/arquitetura/interface.md` (disposição por tipo de tela, títulos, ícones, vocabulário, estados vazios, mensagens e confirmação) e o apontador em `visao-geral.md`.
- [x] 3. Tema em `src/rag_fabrica/app/.streamlit/config.toml` e `tests/app/test_tema.py` (contraste nos dois modos).
- [x] 4. `app/interface.py` com as peças das convenções e os testes delas.
- [x] 5. Chat: classe na fonte, abstenção, `submit_mode`, mensagem de falha sem a exceção, título e disposição do escopo; testes.
- [x] 6. Projetos, Repositórios e Documentos: layout, tabela, seletor e cartão em Projetos, envio de documentos em Documentos, ações antes dos detalhes em Repositórios, rótulos com objeto, ícones e remoção no fim do cartão com confirmação (E2, E3, E5, T5, T9, A1, A2); testes.
- [x] 7. Inventário, Painel e Usuários: layout, coluna "No índice", rótulos das classes e da visibilidade, cartões de métricas iguais, estado vazio antes das métricas e mensagens (E4, T10, T11, A3 a A5); testes.
- [x] 8. Navegação, telas de entrada, Minha conta e Documento: ordem do menu Admin, aviso do modo local, títulos, mensagens e estado vazio (E1, T7); testes.
- [x] 9. Teste transversal de rótulos nas doze telas, auditoria de depois e capturas de depois.

Da revisão do humano (2026-10-22):

- [x] 10. Navegação: seção "Minha conta" com Perfil e Sair (Sair só com login Google), Admin sem Inventário; `interface.md` (Navegação) e testes (R9).
- [x] 11. Chat: escopo da conversa nova na barra lateral, busca por título e projeto, lista plana da mais recente com cabeçalhos de data e uma linha por conversa, fontes num expander recolhido; `interface.md` (Conversa) e testes (R1 a R5, R12).
- [x] 12. Repositórios com o inventário: tabela única, ingerir e reingerir em destaque, cartão para qualquer repositório, pedidos ao worker no fim; remover `inventario.py`, ajustar os links de estado vazio que levavam a ele; `interface.md` (Onde cada funcionalidade fica, Vocabulário) e testes (R6).
- [x] 13. Gravar ao mudar em Projetos, Documentos e Usuários; "Adicionar conta" separado da edição; `interface.md` (Princípios, Mensagens) e testes (R7, R10).
- [x] 14. Ícones por campo em todo rótulo e "—" nas células vazias; teste transversal de ícone no rótulo (R8, R11).
- [x] 16. Correção do humano durante a tarefa 12: o escopo da conversa nova volta para o corpo do chat, e a barra lateral passa a ter a navegação, como nas interfaces de chat conhecidas: conversas em cima, menus "Admin" e da conta (Perfil, Sair) no fim; testes (R3, R9).
- [x] 17. Barra lateral: tom próprio e texto slate no tema, com teste de contraste, `paddingTop` menor e títulos das conversas menores (R14).
- [x] 18. Barra lateral: Configurações à vista, sem o menu recolhido, e "Voltar ao chat" no topo fora do chat; `interface.md` (Navegação) e testes (R15).
- [x] 15. Auditoria de depois da revisão, com a `ui-ux-pro-max` na estética (pedido do humano durante a tarefa 13), no Chrome, e capturas em `docs/capturas/030/revisao/`.

## Verificação

2026-10-22, commit `91128af`. Suíte rodada no disco Linux (`/home`), com `uv sync`, `uv run pytest` e `uv run lint-imports`. Tarefas 1 a 18 marcadas; árvore limpa.

| Critério | Como | Resultado |
| --- | --- | --- |
| Auditoria, convenções, capturas | Verificados com o humano em `28afdf5` (tarefas 1 a 9); a revisão (R1 a R15) foi auditada na tarefa 15, com capturas em `docs/capturas/030/revisao/` | Passou |
| Tema e contraste | `test_tema.py`, nos modos claro e escuro, incluindo a barra lateral | Passou |
| Layout, estados vazios, carregamento e erros, rótulos e confirmação, fontes e abstenção | Testes `AppTest` de `tests/app/` (`test_disposicao.py`, `test_chat.py`, `test_admin.py`, `test_documentos.py`, `test_repositorios.py`, `test_interface.py`, `test_painel.py`), todos na suíte | Passou |
| Chat: Nova conversa, busca, lista da mais recente, fontes em expander recolhido | `test_chat.py::test_conversas_vem_da_mais_recente_e_a_busca_filtra`, `test_faixa_de_data_das_conversas`; expander fechado em `test_chat.py:80` | Passou |
| Repositórios com o inventário, ingerir e reingerir em destaque | `test_repositorios.py::test_tabela_une_o_inventario_e_o_indice`, `test_atualizar_inventario_e_csvs_ficam_no_topo`, `test_ingerir_selecionados_e_a_acao_principal`, `test_cartao_de_repositorio_fora_do_indice_oferece_ingerir`, `test_reingerir_e_reindexar_gravam_jobs` | Passou |
| Gravar ao mudar, sem "Salvar" | `test_admin.py::test_projetos_tem_tabela_seletor_e_cartao_de_um_so` e `test_restringir_projeto_e_escolher_os_membros`, `test_documentos.py` (sem "Salvar projetos"), `test_usuarios.py::test_admin_altera_conta_escolhida`; remoção com confirmação em `test_remover_projeto_pede_confirmacao` | Passou |
| Ícone no rótulo de todo campo | `test_disposicao.py::test_todo_campo_das_telas_tem_icone_no_rotulo` | Passou |
| Navegação na barra lateral | `test_sessao.py::test_navegacao_fica_na_barra_lateral_com_configuracoes_no_topo`, `test_fora_do_chat_voltar_fica_no_topo`, `test_modo_local_nao_tem_sair`, `test_usuario_comum_nao_tem_as_configuracoes` | Passou |
| `lint-imports` | `uv run lint-imports` | Passou |
| Testes | `uv run pytest` | Passou |

```text
$ uv run pytest
880 passed, 1 deselected, 5 warnings in 37.73s

$ uv run lint-imports
Contracts: 7 kept, 0 broken.
```

Os 5 avisos são o `DeprecationWarning` do ChromaDB sobre a configuração legada da função de embedding, já conhecido e sem relação com esta entrega.

## Revisão acadêmica

2026-10-22, commit `9bbe0dd`.

**CBBs e objetivo:** sem CBB nem RF novo. A entrega muda a apresentação de RF02, RF04, RF06, RF12–RF14, RF16 e RF17 e dá apoio ao B2 e ao C4. Avança o objetivo 5 (utilidade percebida) de forma indireta, na etapa de demonstração da DSR. O diff de `src` fica só em `app/`: o `responder`, os adaptadores, o índice e o perfil não mudaram (RF19, RNF03).

Passaram sem ressalva: RAG, não agente; taxonomia e A3 (rótulos vêm do `ClasseAtivo`); avaliação honesta; segredos e reprodutibilidade; escopo.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| Rastreio: a entrega não tem RF nem CBB próprio e só se liga ao objetivo 5 de forma indireta | Aceito como apoio ao B2 e ao C4, descrito como usabilidade; falta ligar a uma pergunta do questionário | Aceito; pendência em `pendencias.md` |
| Prazo: 18 tarefas, fora do caminho crítico, com a avaliação precisando começar até 2026-10-27 | Encerrar a entrega agora; ajuste novo de interface vai para o backlog | Aceito; próximo `/pr` |

**Para o texto**

- Cap. 4: a auditoria das doze telas, com as skills e as regras que a guiaram, e as capturas de antes, de depois e da revisão (`docs/capturas/030/`). Mostra a evolução do artefato, e `docs/arquitetura/interface.md` serve de base à descrição da interface.
- Cap. 4: decisões com motivo: tema com contraste WCAG AA testado, gravar ao mudar, confirmação de remoção sem `st.dialog` (o `AppTest` não o alcança) e fontes recolhidas sem perder o link (RF12).
- Pergunta provável da banca: como se sabe que a interface ficou mais usável? A resposta hoje é só a taxa de votos positivos (RF17), um indicador indireto; a pendência trata disso.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- Sugestão: pílulas com perguntas de exemplo no chat vazio (`chat-ui.md`, "Suggestion chips"). É funcionalidade nova e pede saber que perguntas o índice responde bem; fica para depois do golden (SPEC-004).
- **Tarefa 1 (2026-10-21):** a pedido do humano no `/implementar`, a auditoria também revisou a estrutura, ou seja, em que página cada funcionalidade fica (achados E1 a E5). Viraram tarefa três mudanças só da interface: o envio de documentos passa para Documentos, Projetos ganha tabela, seletor e cartão como as outras páginas de gestão, e o menu Admin segue o caminho do admin. Nenhuma pede caso de uso, porta ou dado novo do núcleo. As tarefas 6 a 8 foram detalhadas com os achados.
- **Tarefa 1:** as capturas foram feitas pelo agente, com a extensão do Chrome, e ficam em `docs/capturas/030/`, e não num passo manual em `testes-manuais/`. Foram feitas em modo local, sobre uma cópia de `dados/` no diretório temporário, para não gravar o aceite do termo nem conversas na base real. A pasta `capturas/` entrou no mapa de `docs/README.md`.
- **Tarefa 9 (2026-10-21):** auditoria de depois no Chrome, sobre a cópia de `dados/`, com um documento de exemplo enviado pela página Documentos. As capturas estão em `docs/capturas/030/depois/`. Ela achou e corrigiu, sem mudar o plano:
  - a coluna Erro com o texto cru do 429 da API, agora resumido em português (`resumo_do_erro`);
  - as datas em UTC com o fuso, agora em dd/mm/aaaa hh:mm no fuso da Fábrica (`colunas_de_data`);
  - o "200MB per file" do campo de envio, agora com o mesmo limite do núcleo (`server.maxUploadSize = 20`);
  - a legenda "indexando" de um documento que ainda está na fila.
- **Fontes no chat:** ficaram em legenda (`st.caption`), à vista e clicáveis, em vez de recolhidas num expander. Assim a citação continua visível (RF12) sem pesar mais que a resposta.
- Sugestão: as células vazias do `st.dataframe` aparecem como "None", em inglês. O Streamlit não oferece um texto próprio para nulo; fica para uma revisão futura. Superada pela tarefa 14 (R11): `interface.tabela` troca o vazio por "—"; a coluna de data ou de número com vazio vira texto formatado, porque nenhum tipo do Arrow nem o `column_config` mostra outro texto no nulo (conferido no Chrome).
- Sugestão: na barra lateral, os títulos das conversas ficam centralizados, como todo `st.button`. Alinhar à esquerda pediria CSS, que está fora do escopo. Superada pela revisão (R1): `st.page_link` alinha à esquerda sem CSS.
- **Revisão do humano (2026-10-22):** depois da verificação de `28afdf5`, o humano pediu as mudanças R1 a R9 e uma investigação de outros ajustes (R10 a R12). Viraram as tarefas 10 a 15 e cinco critérios novos. Três decisões anteriores mudam: as fontes saem da legenda para um expander (R5), Inventário e Repositórios viram uma página (R6, contra a tabela de "Onde cada funcionalidade fica") e a edição grava ao mudar (R7, contra o princípio "uma ação principal por grupo"). A busca nas conversas entra como exceção ao "Fora do escopo".
- **Tarefa 11:** as conversas ficaram em `st.button(width="content", wrap=False)`, o plano B de R1, e não em `st.page_link`: com a largura do conteúdo, o botão já se alinha à esquerda e termina o título longo em reticências (conferido no Chrome), sem mudar a navegação por estado. O endereço próprio da conversa (`?conversa=<id>`) fica como sugestão. Se a conversa aberta some (removida ou de outra pessoa), o chat avisa e volta à conversa nova, em vez de parar sem a barra lateral.
- **Tarefa 16 (2026-10-22):** durante a tarefa 12, o humano corrigiu R3: as "configurações" que iam para a barra lateral eram a navegação (Minha conta, Admin e afins), inspirada nas interfaces de chat conhecidas, e não o escopo. O escopo voltou ao corpo do chat. Depois, o humano pediu a conta no topo e o menu Admin com o nome "Configurações", no fim (R13). A navegação do topo (tarefa 10) virou `st.navigation(position="hidden")` com `st.menu_button` no fim da barra lateral, e a página `sair.py` saiu: o menu chama `st.logout()`. Os menus são desenhados antes de qualquer `st.stop()`, porque o que vem depois dele se perde, inclusive num `finally` (conferido com `AppTest`).
- **Tarefa 15 (2026-10-22):** durante a auditoria, o humano pediu um divisor entre o menu da conta e o chat e, depois, para inverter as posições: Configurações no topo e o perfil no fim (R13). A auditoria corrigiu U1 a U4 sem mudar o plano.
- Sugestão: ordenar as conversas pela última mensagem, e não pela criação (R2). Pede a data da última mensagem na listagem do núcleo.
- Sugestão: buscar no texto das mensagens, e não só no título (R4). Pede um caso de uso de busca nas conversas.
- **Tarefa 18 (2026-10-22):** no `/implementar`, o humano pediu as Configurações fora do menu recolhido e a ordem da barra acompanhando a página (R15). O menu `menu_de_configuracoes` virou `interface.configuracoes`, com `st.page_link`. Ao ver a barra, o humano notou que a conta saiu da tela: a lista de conversas do admin desceu de 420 para 280 px.
