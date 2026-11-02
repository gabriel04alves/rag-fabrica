# Convenções da interface

Como as telas do app se organizam (SPEC-030). Vale para as páginas que existem e para as que vierem. Saiu da auditoria das doze telas com as skills `developing-with-streamlit` e `ui-ux-pro-max`, registrada na [SPEC-030](../specs/ativas/030-usabilidade-interface.md).

As peças que se repetem ficam em `src/rag_fabrica/app/components/`, os rótulos e as linhas de tabela em `app/formatters/` (sem Streamlit), junto das funções de texto que só eles usam, como a duração e a faixa de data (SPEC-034). A interface só chama casos de uso (RNF01): nada aqui decide regra de negócio.

## Princípios

- Elementos nativos do Streamlit são o padrão. A apresentação estática do login usa `st.html` e CSS em `app/login/` por pedido do humano na SPEC-050. Os seletores têm prefixo `rf-login` ou `rf-ico`, as cores seguem o tema escolhido no menu por `light-dark()` (o Streamlit põe `color-scheme` no contêiner do app) e os ícones são máscaras CSS, porque o `st.html` descarta `svg`; os controles e as demais telas continuam nativos, e o `unsafe_allow_html` fica desligado.
- O visual vem do tema em `src/rag_fabrica/app/.streamlit/config.toml`, ao lado do script principal. Assim ele vale no `uv run` e no contêiner, que só copia `src/`.
- Uma ação principal por grupo, no fim do grupo e com o objeto no rótulo: "Ingerir selecionados", não "Ingerir".
- Campo de edição grava ao mudar (`on_change`), sem botão "Salvar": o texto grava com Enter ou ao sair do campo, e a escolha grava na hora. Cada gravação dá um toast; a recusa aparece logo abaixo do campo, que volta ao valor gravado (por isso esses campos se iniciam pelo `st.session_state`, sem `default=`). Ficam com botão o que cria (projeto, conta), o que envia arquivo, o que custa (a descrição do documento, que reindexa) e o que remove, com confirmação.
- O que é raro ou destrutivo fica recolhido; o que é frequente fica à vista.

## Tema

| Chave | Valor | Por quê |
| --- | --- | --- |
| `primaryColor` | `#2563EB` nos dois modos | O vermelho padrão se lê como erro, e o texto branco sobre ele tem 3,3:1. O Streamlit pinta o texto do botão primário de branco também no modo escuro, e um azul mais claro cairia abaixo de 4,5:1 |
| `headingFontSizes` | título de 2rem | O título padrão (2,75rem) pesa mais que o conteúdo |
| `client.toolbarMode` | `viewer` | Tira o botão Deploy e as opções de desenvolvedor; o menu ⋮ fica com a troca de tema (Sistema, Claro, Escuro), pedida na SPEC-050 |
| `light.sidebar`, `dark.sidebar` | fundo num tom próprio (`#F8FAFC`, `#151A23`), texto slate (`#334155`, `#CBD5E1`) | A barra lateral se distingue do conteúdo, e a navegação pesa menos que a conversa, sem cair abaixo de 4,5:1 |
| `sidebar.paddingTop` | `1.5rem` | O menu da conta fica no alto da barra lateral |
| `client.showErrorDetails` | `none` | Uma exceção não tratada não mostra o traceback (RF18). Para depurar: `STREAMLIT_CLIENT_SHOW_ERROR_DETAILS=full` |

O `tests/app/test_tema.py` calcula a razão de contraste da WCAG a partir do arquivo, nos modos claro e escuro. Texto sobre os dois fundos, link sobre o fundo e texto do botão sobre a primária ficam em ao menos 4,5:1. A primária como cor de componente (borda, seleção, foco) fica em ao menos 3:1 (WCAG 1.4.11): no escuro, ela dá 3,66:1 sobre o fundo. O texto da barra lateral passa no AA sobre os fundos dela e fica com menos contraste que o do conteúdo.

O tema não tem tamanho de fonte só para a barra lateral (`baseFontSize` vale para o app inteiro). Os títulos das conversas usam a diretiva `:small[...]` no rótulo.

## Navegação

| Menu | Páginas, nesta ordem |
| --- | --- |
| No chat | Legenda "Configurações" com as sete páginas à vista (Repositórios, Projetos, Documentos, Usuários, Modelos, Resposta, Painel) e o interruptor "Modo desenvolvedor", só para admin; divisor; "Nova conversa", a busca e as conversas; divisor; a conta |
| Nas outras páginas | "Voltar ao chat" no topo; divisor; Configurações, só para admin, com a página aberta destacada; divisor; a conta |

A navegação fica na barra lateral, como nas interfaces de chat conhecidas. Quando a barra muda, só o meio muda, e a ordem acompanha a página: no chat, as conversas; fora dele, "Voltar ao chat" vem primeiro. As Configurações ficam à vista, em `st.page_link`, sem menu recolhido: o link da página aberta já sai destacado, o que diz onde se está. Na tela, essas páginas se chamam "Configurações › Projetos"; no código e nos documentos, seguem como páginas de admin, pelo papel que as abre. O `st.navigation` usa `position="hidden"`; as Configurações vêm de `components.configuracoes` e a conta é um `st.menu_button` com o nome da pessoa (Perfil e, com login Google, Sair), em `components.menu_da_conta`. O chat desenha a barra, e o `main.py` a das outras páginas, sempre antes de qualquer `st.stop()`, que descartaria o que viesse depois. A lista de conversas tem altura fixa com rolagem, menor para o admin (280 px, contra 420 px), para a conta ficar à vista. No modo local não há Sair.

O menu Admin segue o caminho do admin: levantar a organização, pedir a ingestão e acompanhar o índice (tudo em Repositórios), agrupar os repositórios em projetos, anexar documentos e liberar as pessoas. O Painel, de acompanhamento, vem no fim. A página Documento, aberta pela citação, fica fora do menu.

O interruptor "Modo desenvolvedor" (SPEC-039) fica no fim das Configurações, em `depurador.interruptor`, com `persist_state="session"`: vale entre as páginas até o fim da sessão e não vai para o banco. Ligado, o chat fica largo e ganha uma coluna à direita (`st.columns([3, 2])`) com o depurador. A caixa de pergunta continua fora das colunas, presa ao pé da página.

No modo local, uma legenda com o selo laranja "Modo local" fica no topo de toda página, em vez de um aviso amarelo.

## Tipos de tela

| Tipo | Telas | Largura | Disposição, de cima para baixo |
| --- | --- | --- | --- |
| Conversa | Chat | centrada | Barra lateral: "Nova conversa", a busca por título e projeto, as conversas da mais recente, sob Hoje, Ontem, Últimos 7 dias e Mais antigas, uma linha por conversa (botão `width="content"`, `wrap=False`, rótulo em `:small[...]` e o título inteiro na dica), e a conta no fim. Corpo: título; na conversa nova, Projeto e Repositórios, a orientação ou o estado vazio; na aberta, a legenda do escopo fixo; as mensagens, com os avatares `person` e `smart_toy` no tom do tema (o padrão é vermelho e laranja), e as fontes num expander "Fontes (n)" recolhido; a caixa de pergunta no rodapé |
| Depurador | Coluna à direita do chat, com o modo desenvolvedor ligado | larga | Subtítulo "Depurador"; o seletor da pergunta (as 10 mais recentes da conversa nesta sessão); um `st.status` compacto com o resumo do fim e, dentro dele, a linha do tempo de passos (`type="step"`): buscas com os trechos e as distâncias, chamadas com o modelo, a situação, os tokens e a latência, e abas Saída, Entrada e Instruções com o texto bruto em `st.code`; o passo com falha fica com o estado de erro. Durante a pergunta, os passos aparecem conforme chegam, sob ":shimmer[Respondendo]" |
| Leitura | Perfil, Documento, Sem acesso, Termo | centrada | Título, legenda de contexto, conteúdo num cartão e a ação no fim |
| Entrada | Entrar | larga até 1120 px | À esquerda: marca com o robô, título com a citação 1, promessa, o que o assistente consulta, a ação Google nativa com largura contida e a nota de rodapé que resolve a citação (fontes e abstenção). À direita, um palco fictício e estático: trecho de código, pull request e a resposta citada, em folhas sobrepostas; num palco estreito (container query), as folhas empilham. Em largura estreita, as colunas empilham com a ação antes do exemplo. O exemplo não oferece links |
| Gestão | Repositórios, Projetos, Documentos, Usuários, Modelos, Resposta | larga quando a tabela tem mais colunas do que cabem na centrada (Repositórios, Documentos); centrada nas outras | Título, legenda de uma linha, ações da página, tabela-resumo, seletor do item e cartão do item |
| Acompanhamento | Painel | larga | Período, métricas em colunas iguais, gráficos lado a lado com a mesma altura e a tabela de detalhe. O gráfico por dia é um `st.altair_chart` com o eixo em dd/mm: o do `st.bar_chart` sai em inglês ("Wed 23") |

O cartão do item de gestão segue sempre a mesma ordem:

1. Nome do item como subtítulo, com selos de estado (restrito, pausado).
2. Por que alguma ação está bloqueada, numa legenda.
3. Ações de rotina numa linha (`st.container(horizontal=True, vertical_alignment="bottom")`).
4. Detalhes longos em expanders: ramos, documentos, acesso.
5. A remoção, num expander próprio, no fim.

A tabela fica em cima porque responde "o que existe e em que estado"; o cartão, embaixo, responde "o que faço com este". A escolha é por `selectbox`, porque o `AppTest` não simula a seleção de linha do `st.dataframe`.

## Onde cada funcionalidade fica

| Funcionalidade | Página | Observação |
| --- | --- | --- |
| Levantar a organização, ingerir, sincronizar, reindexar, pausar, remover, progresso e pedidos ao worker | Repositórios | No topo, o painel de ingestão ao vivo (a cada 5 s, SPEC-049): métricas com borda, cada uma com o limite na dica, um cartão por job em execução com barra, tempo e RAM, avisos de RAM e de fila perto do teto, o alerta "Sem sinal do worker"; as falhas recentes, com a mensagem inteira, ficam no fim da página (recolhidas se tiverem mais de 24 h). Quatro métricas: No índice, Em execução, Na fila e RAM do worker. Abaixo, as ações da página, o seletor "Repositório" com o cartão do escolhido, a tabela da organização (linhas em verde no índice, amarelo disponível para ingerir e cinza fora do índice, sempre com o texto na coluna Situação), os pedidos ao worker e, no fim, as falhas recentes. "Ingerir" e "Sincronizar" ficam no cartão do repositório escolhido; não há seleção múltipla. As métricas do levantamento por período ficam no CSV |
| Agenda da sincronização, "Sincronizar agora" e as últimas sincronizações | Sincronização | Interruptor e frequência gravam ao mudar; mostra a última e a próxima execução e, por sincronização, quantos chunks entraram, mudaram e saíram (SPEC-015) |
| Criar, renomear, compor (repositórios e documentos), acesso e remover projeto | Projetos | Documentos e repositórios se escolhem do mesmo jeito: multiselect que grava ao mudar |
| Enviar, editar, versão nova, reenfileirar e remover documento | Documentos | O envio pede o projeto; vínculos com outros projetos ficam no cartão do documento e no do projeto |
| Contas, papéis e ativação | Usuários | |
| Modelo e cadeia de fallback de cada papel, versão nova do perfil | Modelos | Um formulário com um campo por papel e o botão "Salvar como versão N"; a tabela dos provedores diz se cada chave existe, nunca o valor (SPEC-026) |
| Temperatura, top-k por collection, limiar de abstenção e política de resposta, versão nova do perfil | Resposta | Um formulário com `st.number_input` para os três números, `st.text_area` (até 2.000 caracteres) para a política e o botão "Salvar como versão N"; no topo, a tabela dos provedores (se a chave existe, nunca o valor) e o modelo do perfil só para leitura, com o link para Modelos. A legenda diz que as regras fixas prevalecem sobre a política. O nome "Resposta" evita a colisão com a legenda "Configurações" (SPEC-017) |
| Uso, avaliações e consultas sem resposta | Painel | |

## Títulos e textos

- `st.title` uma vez por página, igual ao nome no menu; no chat, "Nova conversa" ou o título da conversa.
- `st.subheader` para as seções e para o nome do item no cartão. Nada de `st.divider`.
- Frases em caixa de frase ("Pedidos ao worker", não "Pedidos Ao Worker").
- `st.caption` para contexto e metadados; `st.info` só para o estado vazio e a abstenção.
- Todo `selectbox` e `multiselect` tem `placeholder` em português.

## Vocabulário

| Termo | Uso na tela |
| --- | --- |
| ingerir | A primeira coleta e indexação de um repositório |
| sincronizar | Buscar o remoto e embeddar só o que mudou; antes da SPEC-015, "reingerir" refazia a ingestão inteira |
| reindexar | Refazer o índice só com o que já está em disco |
| remover | Tirar do índice ou desfazer o projeto; nunca "excluir" ou "apagar" |
| pedido | O job na fila: "Pedido gravado", "Pedidos ao worker" |
| situação | O estado de um repositório ou documento na tabela |
| índice | O que o chat consulta |
| fonte | O trecho citado na resposta, com link |
| sem resposta | A abstenção, no Painel |
| classe | O nome e o código da tese: "Raciocínio (A3)" no admin; só o nome no chat |

## Ícones por ação

Material Symbols, sempre com texto ao lado. O mapa fica em `components.ICONES`.

| Ação | Ícone | Ação | Ícone |
| --- | --- | --- | --- |
| criar | `add` | baixar | `download` |
| salvar | `save` | enviar arquivo | `upload_file` |
| renomear | `edit` | ingerir | `upload` |
| remover | `delete` | vincular | `link` |
| sincronizar | `sync` | acesso | `lock` |
| reindexar, tentar de novo | `refresh` | sucesso (toast) | `check` |
| pausar / retomar | `pause` / `play_arrow` | pedido na fila (toast) | `schedule` |
| erro | `error` | sem dados | `inbox` |

## Ícones por campo

Todo campo de entrada leva um ícone no começo do rótulo, que diz do que ele trata: `components.rotulo("projeto", "Projeto")`. O ícone acompanha o texto; nunca o substitui. A exceção é a busca das conversas, que já traz a lupa dentro do campo (`type="search"`) e tem o rótulo recolhido. O mapa fica em `components.CAMPOS`.

| Campo | Ícone | Campo | Ícone |
| --- | --- | --- | --- |
| projeto | `folder` | e-mail | `mail` |
| repositório | `database` | papel | `shield_person` |
| documento | `description` | ativo | `toggle_on` |
| parte | `bookmark` | conta | `account_circle` |
| nome | `badge` | classe | `category` |
| membros | `group` | arquivos | `attach_file` |
| visibilidade | `visibility` | descrição | `notes` |
| comentário | `chat` | período | `date_range` |
| confirmar remoção | `warning` | termo | `policy` |

## Tabelas

`st.dataframe(**components.tabela(linhas, *datas), alt=...)`: sem índice, com "—" na célula vazia, em vez do "None" do Streamlit, que não tem opção para outro texto. A data sem vazio segue tipada, em dd/mm/aaaa hh:mm no fuso da Fábrica e com a ordenação de data; a coluna de data com vazio vira texto já formatado. O número com vazio vira texto alinhado à direita.

## Estados vazios

`components.estado_vazio(titulo, texto, pagina)`: um `st.info` com título, o que falta e o que fazer. Quando o próximo passo é numa página de admin e quem vê é admin, vem também o `st.page_link` para ela. Quem não é admin lê "Peça a um admin..." e não recebe link.

| Tela | Título | Próximo passo |
| --- | --- | --- |
| Chat sem projeto | Sem projetos | Configurações › Projetos |
| Chat com projeto sem índice | Projeto sem índice | Configurações › Repositórios |
| Repositórios sem levantamento | Nada levantado | Atualizar inventário, com o worker rodando |
| Projetos vazio | Sem projetos | O formulário "Criar projeto", logo acima |
| Documentos vazio | Sem documentos | O formulário "Enviar documentos", logo acima |
| Painel sem consultas | Sem consultas no período | Outro período |
| Documento sem índice | Ainda não indexado | Esperar o worker |

## Mensagens

| Situação | Elemento | Exemplo |
| --- | --- | --- |
| Ação feita | `st.toast`, ícone `check` | "Repositórios de Portal salvos." |
| Pedido na fila | `st.toast`, ícone `schedule` | "Sincronização de portal na fila do worker." |
| Recusa esperada (pausado, ocupado) | `st.warning` com título "Pedido recusado" | A mensagem do núcleo |
| Erro de preenchimento | `st.error` logo abaixo do formulário | "Escolha ao menos um arquivo e a classe." |
| Acesso negado | `st.error` com título "Acesso negado" | A mensagem do núcleo |
| Falha inesperada | `st.error` com `components.FALHA` | Causa provável e o que fazer, sem o nome nem o texto da exceção |

As mensagens do núcleo (`ValueError`, `AcessoNegado`) já vêm em português e sem dado sensível; a interface as mostra como vieram. Qualquer outra exceção vira `components.FALHA`.

## Ações destrutivas

`components.confirmar_remocao(objeto, nome, chave)`, sempre no fim do cartão:

- um expander "Remover <objeto>", com o ícone `delete`;
- uma legenda com o efeito: o que sai e o que fica;
- a caixa "Confirmo a remoção de <nome>";
- o botão "Remover <objeto>", desabilitado até a confirmação.

A confirmação não usa `st.dialog`, porque o `AppTest` não alcança o botão dentro do diálogo.

## Acessibilidade

- Todo widget tem rótulo não vazio. Para escondê-lo, `label_visibility="collapsed"`.
- `alt=` em todo `st.dataframe` e gráfico.
- A cor nunca é o único sinal: selo e aviso trazem texto e ícone.
- Linhas que misturam campo com rótulo e botão usam `vertical_alignment="bottom"`.
