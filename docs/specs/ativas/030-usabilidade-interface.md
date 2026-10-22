# SPEC-030: Revisão de estilo e usabilidade da interface

- **Status:** Em andamento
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
- Funcionalidade nova. O feedback (SPEC-018), o mermaid (SPEC-019), o login (SPEC-014) e a permissão por projeto (SPEC-022) já existem e entram na revisão só pela apresentação, sem mudar o comportamento. A página de configuração (SPEC-017), os modelos (SPEC-026), sugestões de pergunta no chat e resposta em streaming ficam de fora.
- Mudança no núcleo, nos casos de uso, no `responder` ou no prompt. Uma melhoria que pedir dado novo do núcleo vira sugestão nesta spec.
- Teste de usabilidade com bolsistas (pendência "Com o Fábio").
- Páginas que ainda não existem: elas seguem as convenções que esta spec registra.
- Confirmação por `st.dialog`: o `AppTest` não alcança o botão dentro do diálogo depois do rerun (teste feito no `/plano`), e o critério de confirmação precisa de teste. A confirmação segue com caixa de seleção e botão.

## Pronto quando

- [ ] A auditoria das doze telas, com as skills `developing-with-streamlit` e `ui-ux-pro-max` (referências e buscas listadas no Plano), fica registrada nesta spec; cada achado está marcado como corrigido, sugestão ou fora do escopo (passo descrito na Verificação).
- [ ] As convenções de interface ficam em `docs/arquitetura/interface.md`: a disposição por tipo de tela (ordem dos elementos, largura, agrupamento, onde fica a ação principal e onde fica a destrutiva), títulos, ícones por ação, vocabulário, estados vazios e mensagens. As doze telas as seguem, conferido na auditoria de depois.
- [ ] O tema fica em `src/rag_fabrica/app/.streamlit/config.toml`, ao lado do script principal, para valer no `uv run` e no contêiner; o texto principal e o texto dos botões primários têm contraste de ao menos 4,5:1 sobre o fundo (WCAG AA), nos modos claro e escuro, com um teste que calcula a razão a partir do arquivo.
- [ ] As páginas de tabela larga (Inventário, Repositórios, Documentos e Painel) usam o layout largo; o chat e as páginas de leitura ficam no centrado (teste `AppTest`).
- [ ] Cada tela sem dados (sem projetos, sem repositórios, sem documentos, sem consultas, chat sem escopo, documento sem índice) diz o que fazer a seguir e onde (teste `AppTest`).
- [ ] As ações que esperam o worker ou o LLM mostram retorno de carregamento, o chat não aceita uma segunda pergunta enquanto responde, e os erros aparecem em português, sem traceback, sem o texto cru nem o nome da exceção (teste `AppTest`; RF18, RNF06).
- [ ] Todo widget das doze telas tem rótulo não vazio, e as ações destrutivas (remover projeto, repositório e documento) ficam no fim do cartão, separadas das ações de rotina, e pedem confirmação (teste `AppTest`).
- [ ] No chat, cada fonte mostra rótulo clicável, classe e autores pelo handle, e a abstenção fica visualmente distinta de uma resposta (teste `AppTest`; RF12, RF13, RF14).
- [ ] Capturas das telas, antes e depois, ficam registradas para o Cap. 4 (passo manual descrito na Verificação).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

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
| Capturas dependem do ambiente com dados reais | Passo manual em `docs/testes-manuais/030-usabilidade-interface.md` |

ADR novo: nenhum. Dependência nova: nenhuma.

## Tarefas

Cada tarefa é um commit; as de código têm teste.

- [ ] 1. Auditoria das doze telas com as duas skills e capturas de antes; tabela de achados nesta spec e o passo manual em `docs/testes-manuais/030-usabilidade-interface.md`.
- [ ] 2. Convenções em `docs/arquitetura/interface.md` (disposição por tipo de tela, títulos, ícones, vocabulário, estados vazios, mensagens e confirmação) e o apontador em `visao-geral.md`.
- [ ] 3. Tema em `src/rag_fabrica/app/.streamlit/config.toml` e `tests/app/test_tema.py` (contraste nos dois modos).
- [ ] 4. `app/interface.py` com as peças das convenções e os testes delas.
- [ ] 5. Chat: classe na fonte, abstenção, `submit_mode`, mensagem de falha sem a exceção, título e disposição do escopo; testes.
- [ ] 6. Projetos, Repositórios e Documentos: layout, estados vazios, rótulos com objeto, ícones e remoção no fim do cartão com confirmação; testes.
- [ ] 7. Inventário, Painel e Usuários: layout, cartões de métricas iguais, estado vazio antes das métricas e mensagens; testes.
- [ ] 8. Telas de entrada, Minha conta e Documento: títulos, mensagens e estado vazio; testes.
- [ ] 9. Teste transversal de rótulos nas doze telas, auditoria de depois e capturas de depois.

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- Sugestão: pílulas com perguntas de exemplo no chat vazio (`chat-ui.md`, "Suggestion chips"). É funcionalidade nova e pede saber que perguntas o índice responde bem; fica para depois do golden (SPEC-004).
