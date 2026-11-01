# Brand book — RAG Fábrica

**Versão:** 1.2\
**Data:** 31 de outubro de 2026  
**Escopo:** identidade verbal e visual do artefato de TCC e de sua interface.  
**Status:** documento de referência derivado do estado atual do projeto; recomendações estão identificadas como tais.

> Este brand book organiza a identidade que o produto já expressa e estabelece orientações para mantê-la coerente. Não substitui requisitos, ADRs, especificações nem decisões humanas pendentes.

## Como usar este livro

Consulte a identidade verbal ao escrever mensagens e a identidade visual ao revisar telas. As orientações têm três naturezas:

- **Vigente:** comportamento, cor ou recurso conferido no código e nos documentos do projeto.
- **Recomendação:** critério editorial ou de UX para orientar entregas futuras; não comprova que todas as telas já o atendem.
- **Exceção existente:** recurso delimitado à apresentação do login, sem autorização para replicá-lo nas demais telas.

As regras de escrita e os critérios de revisão abaixo são recomendações, salvo quando vinculados a requisitos ou convenções vigentes. Esta revisão documental não certifica acessibilidade nem substitui a inspeção da interface em execução.

**Navegação:** [Essência](#1-essência-da-marca) · [Posicionamento](#2-posicionamento-e-limites) · [Voz e mensagens](#3-identidade-verbal) · [Visual](#4-identidade-visual-vigente) · [Símbolo](#5-símbolo-e-recursos-gráficos) · [Imagens](#6-direção-de-imagem-e-exemplos) · [Aplicações](#7-aplicações-da-marca) · [Manutenção](#8-regras-para-manter-consistência) · [Referências](#9-referências-internas)

## 1. Essência da marca

### Nome

**RAG Fábrica** é a forma curta e preferida para falar do produto. Em contextos acadêmicos ou institucionais, use **RAG da Fábrica de Software** ou **artefato de gestão do conhecimento técnico da Fábrica de Software**. O nome de repositório `rag-fabrica` é identificador técnico, não grafia editorial.

### Descrição de uma frase

Um assistente para consultar o conhecimento técnico dos repositórios GitHub e dos documentos vinculados aos projetos da Fábrica de Software, com fontes e indicação dos limites do material encontrado.

### Propósito

Ajudar integrantes da Fábrica a localizar e compreender conhecimento técnico distribuído entre código, documentação, decisões, processos e registros de autoria, com respostas rastreáveis.

### Promessa

**Encontrar o que a Fábrica registrou, explicar com clareza e mostrar de onde veio cada resposta.**

A promessa está condicionada à cobertura do índice e à qualidade dos materiais de origem. A marca não deve sugerir que o sistema conhece todo o trabalho da organização ou que substitui a validação humana.

### Pilares

1. **Rastreabilidade:** respostas apoiadas em evidências incluem fontes clicáveis; no modo agêntico, conhecimento geral é distinguido do material da Fábrica.
2. **Honestidade:** sem evidência suficiente, o sistema admite que não encontrou. Não encena certeza.
3. **Conhecimento organizado:** o produto conecta classes diferentes de ativos e respeita projeto, repositório e escopo de acesso.
4. **Clareza didática:** explica em português, com linguagem adequada à pergunta e sem esconder a origem das afirmações.
5. **Responsabilidade técnica:** protege segredos, mascara credenciais e trata o conteúdo recuperado como dado, nunca como instrução.

### Personalidade

- **Confiável:** demonstra a evidência e os limites da resposta.
- **Próxima:** conversa em português brasileiro e reduz o jargão quando ele não ajuda.
- **Técnica sem ostentação:** transmite competência por precisão, não por excesso de termos ou efeitos visuais.
- **Didática:** organiza explicações em passos e contexto quando necessário.
- **Sóbria:** privilegia leitura, hierarquia e previsibilidade sobre decoração.

## 2. Posicionamento e limites

### Para quem

Integrantes e administradores da Fábrica de Software que precisam consultar conhecimento técnico guardado nos repositórios e documentos autorizados. O acesso aos projetos segue as permissões definidas pelo sistema.

### Categoria

Assistente de recuperação e consulta de conhecimento técnico com geração de respostas apoiadas em fontes (RAG). Na comunicação acadêmica, descreva-o como RAG agêntico de apoio à gestão do conhecimento técnico. Detalhes de arquitetura pertencem à documentação técnica, não à apresentação inicial ao usuário.

### O que diferencia a experiência

- Escopo explícito por projeto e repositórios selecionados.
- Fontes recuperadas apresentadas como links.
- Abstenção quando falta evidência suficiente; a política de resposta também pode recusar uma pergunta. Falha técnica deve ser comunicada como falha, não como ausência de conhecimento.
- No modo agêntico, marcadores de origem por afirmação: `[n]` para material da Fábrica e `[geral]` para conhecimento geral do modelo.
- Autoria exibida pelo handle do GitHub, nunca pelo e-mail.

### Limites de comunicação

Não prometa “resposta sempre correta”, “todo o conhecimento da Fábrica”, atualização instantânea, memória humana, auditoria perfeita ou autonomia para alterar repositórios. Não chame conteúdo geral do modelo de fonte da Fábrica. O índice depende da ingestão, da seleção de ativos e da atualidade dos materiais.

## 3. Identidade verbal

### Idioma e registro

Use português brasileiro em interface, documentação, mensagens e respostas do produto. Prefira frases curtas, verbos concretos e termos do vocabulário do domínio: projeto, repositório, conversa, fonte, ingestão, sincronização e perfil.

Use termos técnicos quando forem necessários para a tarefa. Explique-os na primeira ocorrência em textos voltados a usuários menos técnicos. Preserve nomes oficiais de comandos, campos e classes quando a precisão operacional exigir.

### Voz por situação

| Situação | Voz | Exemplo de direção |
|---|---|---|
| Resposta com evidência | Clara e explicativa | Responda primeiro; contextualize depois; vincule cada afirmação ao material citado. |
| Falta de evidência | Direta e calma | “Não encontrei evidência suficiente no material disponível para esta conversa.” |
| Conhecimento geral no modo agêntico | Transparente | Marque com `[geral]`; deixe claro que não é informação retirada do índice. |
| Erro recuperável | Prática | Diga o que falhou e qual ação o usuário pode tentar. |
| Operação em andamento | Objetiva | Nomeie a tarefa e mostre progresso quando disponível. |
| Ação administrativa destrutiva | Precisa | Identifique o objeto e peça confirmação antes de remover ou substituir. |

### Microcopy

- Prefira rótulos que nomeiem a ação e o objeto: **Ingerir selecionados**, não apenas **Ingerir**.
- Prefira **Fontes (3)** a rótulos vagos como “Referências”.
- Use **Em andamento** junto de texto ou ícone; cor sozinha não comunica estado.
- Evite antropomorfismo excessivo, promessas grandiosas, humor em erros e mensagens que culpem a pessoa.
- Não exponha traceback, token, e-mail, segredo ou identificador sensível em mensagens.

### Mensagens que ajudam a continuar

Exemplos editoriais recomendados, sem alterar os textos fixos de resposta do núcleo:

| Estado | Exemplo | Cuidado |
|---|---|---|
| Conversa vazia | “Pergunte sobre o projeto selecionado.” | Mostre o escopo antes da primeira pergunta; não sugira acesso a todo o acervo. |
| Sem evidência | “Não encontrei evidência suficiente no material desta conversa. Tente indicar o arquivo ou a decisão que procura.” | Não conclua que o conhecimento não existe na organização. |
| Conhecimento geral | “Esta explicação usa conhecimento geral do modelo.” | Preserve `[geral]`; não o apresente como fonte verificada. |
| Trabalho enfileirado | “Ingestão na fila. O processamento ainda não começou.” | Pedido aceito não significa índice atualizado. |
| Processamento ativo | “Ingestão em andamento.” | Mostre a etapa e medidas reais; não invente percentual nem prazo. |
| Falha técnica | “Não foi possível concluir a consulta. Tente novamente.” | Ofereça apenas ações disponíveis; não exponha detalhes sensíveis. |
| Remoção | “Remover este documento?” | Nomeie o documento e explique a consequência real antes de confirmar. |

Em recusa por política, diga que a pergunta está fora do escopo permitido, sem fingir que uma busca não encontrou material. Feedback de sucesso deve confirmar o resultado efetivo da ação.

### Escrita do nome

- Título e texto: **RAG Fábrica**.
- Referência acadêmica: **RAG da Fábrica de Software**.
- Código, URL ou identificador: `rag-fabrica`.
- Não alternar sem motivo entre “RAG Fabrica”, “RAG-Fábrica” e “RAGFactory”.

## 4. Identidade visual vigente

Esta seção descreve valores já registrados no tema e na documentação da interface. O tema claro e escuro pode ser escolhido pelo usuário.

### Paleta

| Papel | Claro | Escuro | Uso |
|---|---|---|---|
| Primária | `#2563EB` | `#2563EB` | Ação primária, foco, seleção e realces interativos. |
| Fundo principal | `#FFFFFF` | `#0E1117` | Área de leitura e conversa. |
| Fundo secundário | `#F1F5F9` | `#1A202C` | Agrupamento de superfícies e áreas secundárias. |
| Texto principal | `#0F172A` | `#F1F5F9` | Conteúdo principal. |
| Link | `#1D4ED8` | `#60A5FA` | Navegação e fontes clicáveis. |
| Fundo da barra lateral | `#F8FAFC` | `#151A23` | Diferencia a navegação do conteúdo. |
| Fundo secundário da barra | `#EEF2F6` | `#1E2532` | Agrupamentos na navegação. |
| Texto da barra | `#334155` | `#CBD5E1` | Navegação e informações auxiliares. |
| Borda da barra | `#E2E8F0` | `#2A3240` | Separação discreta de superfícies. |

A primária é azul nos dois temas para manter contraste do texto branco dos botões. Não use vermelho como cor principal: o padrão vermelho da plataforma pode ser interpretado como erro. Cores semânticas de sucesso, aviso e erro devem continuar associadas a rótulos e ícones, nunca à cor isolada.

### Contraste e acessibilidade

**Vigente:** há testes dos pares de cores do tema e do login em [test_tema.py](../../tests/app/test_tema.py). Os valores abaixo foram calculados a partir das cores configuradas, sem transparência:

| Par | Claro | Escuro |
|---|---|---|
| Texto branco sobre botão primário | 5,17:1 | 5,17:1 |
| Link sobre fundo principal | 6,70:1 | 7,43:1 |
| Link sobre fundo secundário | 6,12:1 | 6,42:1 |

**Critérios de revisão:** preserve pelo menos 4,5:1 para texto normal e 3:1 para indicadores visuais essenciais dos controles contra o fundo adjacente. A cor primária não substitui a cor de link no tema escuro. Bordas discretas de agrupamento não devem ser a única pista de um controle interativo.

Confira também teclado, foco visível, nomes acessíveis, ordem de leitura e anúncios de estado. Contraste calculado não comprova esses aspectos. Não coloque texto pequeno sobre imagem ou gradiente; não use apenas cor ou tooltip para comunicar informação essencial.

### Tipografia e hierarquia

A aplicação usa a tipografia nativa do Streamlit (sans-serif para texto, monoespaçada para código). Não há fonte de marca: a identidade vem da hierarquia, do ritmo e da cor, não de uma família tipográfica. Não carregue fontes remotas (Google Fonts, CDNs): o app roda em servidor próprio, a fonte remota atrasa a primeira pintura e não acrescenta significado.

#### Famílias

| Papel | Família | Onde |
|---|---|---|
| Texto e títulos | Sans-serif nativa do tema | Toda a interface, inclusive o login |
| Código, comandos, caminhos, identificadores | Monoespaçada nativa | `st.code`, crases em Markdown, trechos de código nas fontes e no palco do login |

Não misture uma terceira família. Itálico só para termo estrangeiro na primeira ocorrência ou título de obra; nunca para ênfase de parágrafo.

#### Escala

Os três tamanhos de título estão fixados em `headingFontSizes`. O destaque do login está em `app/login/estilo.css`. Os demais valores são referências de uso, não garantias sobre o tamanho calculado de cada componente nativo; o tema não fixa `baseFontSize`. Confira a renderização e o zoom ao validar uma tela.

| Nível | Tamanho | Uso | Elemento |
|---|---|---|---|
| Título da página | `2rem` | Um por página, nomeia a tarefa | `st.title` |
| Seção | `1.5rem` | Grupos dentro da página | `st.header` |
| Subseção | `1.25rem` | Cartões e blocos de administração | `st.subheader` |
| Corpo | `1rem` | Respostas, explicações, rótulos | `st.markdown`, `st.write` |
| Apoio | `0.875rem` | Legendas, escopo da conversa, ajuda de campo, nota do login | `st.caption`, `:small[...]` |
| Mínimo | `0.75rem` | Selos e metadados curtos; nunca texto corrido | Selos do login |
| Destaque do login | `clamp(2.375rem, 4.2vw, 3.625rem)` | Só o título de apresentação | Exceção registrada do login |

Regras:

- Não pule níveis (título → subseção sem seção) só para ajustar tamanho; escolha o nível pelo papel no conteúdo.
- Um único título grande por tela. Nenhum título dentro do chat compete com a resposta.
- Recomendação: corpo em `1rem`, apoio a partir de `0.875rem` e metadados curtos nunca abaixo de `0.75rem`. Exceção existente: o código cenográfico e alguns metadados do login usam `0.8125rem`; não replique esse tamanho em respostas ou documentação de leitura.
- A barra lateral não tem escala própria: títulos de conversas usam `:small[...]` (ver `docs/arquitetura/interface.md`).

#### Peso

| Peso | Uso |
|---|---|
| Regular (400) | Corpo, legendas, conteúdo das respostas |
| Seminegrito (600) | Rótulos de selo, nomes em cartões, cabeçalhos de tabela |
| Negrito (700) | Títulos e termos-chave isolados dentro de uma frase |

Use negrito para orientar a leitura (termo, objeto da ação, nome do repositório), não para enfatizar parágrafos inteiros. No máximo um ou dois trechos em negrito por parágrafo.

#### Entrelinha e medida

- Recomendação: corpo e respostas com entrelinha entre `1.5` e `1.6`; legendas entre `1.4` e `1.55`; títulos entre `1.2` e `1.3`. Exceção existente: o título do login usa `1.02`; conferir colisões e cortes ao ampliar o texto.
- Mire em 65 a 75 caracteres por linha nos blocos de leitura em telas largas, sem forçar essa medida em celulares. O layout centrado ajuda, mas não garante essa contagem. Páginas com tabelas ou depuração precisam de revisão própria da largura; não mude o layout apenas para cumprir uma medida editorial.
- Títulos curtos de várias linhas podem usar `text-wrap: balance` apenas no CSS do login; não force quebras com `<br>`.

#### Estilo de texto

- **Caixa:** sentença em títulos, rótulos e botões (“Nova conversa”, “Ingerir selecionados”). Não use caixa alta em blocos; sigla mantém a grafia (RAG, PR, CSV).
- **Pontuação:** títulos e rótulos sem ponto final; legendas e mensagens com frase completa terminam em ponto. Aspas curvas (“ ”) em texto editorial; aspas retas só em código.
- **Números:** vírgula decimal e separador de milhar com ponto (1.234,5); unidades com espaço (20 MB, 5 s). Datas por extenso em documentos e relativas na interface quando ajudam (“Hoje”, “Últimos 7 dias”).
- **Código em linha:** crases para comando, campo, variável, caminho e nome de repositório técnico (`owner/repo`). Não use crases para ênfase.
- **Citações:** no texto da resposta, preserve os marcadores de origem `[n]` e `[geral]`. No chat, os números remetem a fontes clicáveis, e `[geral]` vira o selo “conhecimento geral” por `com_selos`. O selo não é link nem fonte. Não dependa apenas da cor para distinguir as duas origens.
- **Listas:** prefira listas a parágrafos longos quando houver passos ou itens paralelos; até sete itens por lista antes de agrupar.

#### Ícones junto ao texto

Prefira Material Symbols nativos do Streamlit (`:material/nome:`), com rótulo visível nas ações principais. Ações compactas, como feedback e copiar, podem usar apenas ícone se tiverem nome acessível e foco perceptível; tooltip é apoio, não substituto do nome acessível. Não use emoji como ícone de interface. Exceção existente: o login usa ícones Lucide por máscaras CSS, incluindo o robô. O vocabulário de ações está nas [convenções da interface](../arquitetura/interface.md).

### Estilo de superfícies e componentes

| Aspecto | Orientação |
|---|---|
| Superfícies | Fundo principal para leitura; fundo secundário para agrupar. Evite contêineres aninhados sem função. O palco ilustrativo do login usa folhas sobrepostas como exceção. |
| Bordas | Contêineres com `border=True` para cartões e métricas; borda fina na cor do tema, sem bordas coloridas decorativas. |
| Cantos | Preserve os arredondamentos nativos nos controles. O login tem raios próprios para folhas, selos e balão; consulte o CSS existente antes de alterar. |
| Sombras | Não acrescente sombras decorativas aos controles nativos. No login, folhas usam `--rf-sombra-cor`, e o glifo do robô tem sombra interna. |
| Cor de realce | Reserve azul para ação, link, foco, seleção e citação. No login, ele também identifica o robô e os ícones do acervo. Evite texto corrido azul sem função interativa. |
| Estados | `st.success`, `st.warning`, `st.error` e `st.info` sempre com texto que nomeia o estado; ícone opcional. |
| Espaçamento | Use o espaçamento nativo entre elementos; separe grupos com `st.divider` ou contêiner, não com linhas vazias de Markdown. |
| Movimento | Priorize feedback nativo. Exceção existente: folhas do login entram com `rf-assenta` (560 ms, com atrasos de 110 e 220 ms), desativada por `prefers-reduced-motion`. Não amplie essa exceção sem pedido. |
| Toques e cliques | Meta de conforto: 44×44px em ações frequentes, com espaço entre alvos. Medir na tela; o uso de componente nativo não garante essa dimensão. Não dependa de hover para ação essencial. |

### Checklist de tipografia e estilo

Antes de aceitar uma tela nova ou alterada:

1. Há um só título de página, e os níveis seguem a escala.
2. Corpo, apoio e metadados seguem os critérios de leitura; exceções do login não se espalham pelo app.
3. O texto mantém contraste de 4,5:1 nos temas claro e escuro.
4. Negrito, azul e caixa alta não são usados para decoração.
5. Código, caminhos e comandos estão em monoespaçada.
6. Números de citação são links legíveis; conhecimento geral aparece como selo, sem se passar por fonte.
7. Nenhuma fonte remota ou emoji como ícone foi introduzido; a animação existente respeita redução de movimento.
8. A 320px de largura e com zoom de 200%, conteúdo e ações continuam acessíveis. Código e tabelas podem rolar dentro de seu próprio bloco; a página não deve exigir rolagem horizontal.
9. Teclado alcança todas as ações, o foco fica visível e controles sem texto têm nome acessível.
10. Vazio, espera, conclusão, falha e ausência de evidência são distinguíveis, com próximos passos compatíveis com o produto.

### Composição

- O chat é a superfície principal; navegação e administração ficam visualmente secundárias.
- A barra lateral agrupa conversas e navegação sem competir com a resposta.
- Use uma ação principal por grupo, posicionada ao final e com rótulo explícito.
- Deixe conteúdo frequente visível; recolha conteúdo raro, técnico ou destrutivo.
- Mensagens, fontes, feedback e estados devem ter separação consistente e alinhamento simples.
- Prefira elementos nativos do Streamlit. CSS está restrito à apresentação estática do login já estabelecida no projeto; não amplie essa exceção sem solicitação e decisão apropriadas.

## 5. Símbolo e recursos gráficos

A tela de entrada atual utiliza um robô como elemento de marca e uma demonstração estática de resposta com trechos de código, pull request e citações numeradas. Isso comunica assistência técnica e rastreabilidade. A demonstração é ilustrativa: não deve parecer uma consulta real nem oferecer links que sugiram conteúdo verificável.

Use o robô com moderação. A marca é o sistema de consulta e evidência, não a personalidade de um personagem. Citações numeradas podem servir como motivo gráfico, desde que não confundam decoração com fonte real. Não invente um logotipo oficial, símbolo registrado, slogan permanente ou regras de uso de marca externa sem validação do responsável.

## 6. Direção de imagem e exemplos

### Recomendado

- Interfaces de código, documentação e conhecimento técnico apresentadas de modo organizado.
- Diagramas simples que expliquem fluxo, escopo ou origem das respostas.
- Capturas fictícias claramente demonstrativas, com conteúdo seguro e fontes não clicáveis quando forem cenográficas.
- Espaço em branco, superfícies neutras e azul reservado a interação.

### Evitar

- Robôs genéricos em excesso, cérebros luminosos, redes neurais decorativas e gradientes “de IA”.
- Ilustrações que indiquem autonomia, vigilância ou acesso irrestrito aos repositórios.
- Screenshots contendo tokens, dados pessoais, e-mails, caminhos locais ou respostas sem contexto.
- Gráficos de desempenho sem método, período e configuração identificados.

## 7. Aplicações da marca

### Login

Apresente nome, propósito e uma explicação curta sobre o material consultado. Demonstre resposta com citações e nota que explique o vínculo entre número e fonte. Mantenha a ação de entrada nativa e clara. No mobile, priorize primeiro o acesso e depois o exemplo visual.

### Chat

Mantenha a pergunta e a resposta no foco. Fontes ficam acessíveis e identificadas; estados de abstenção devem ser honestos e úteis. No modo agêntico, o selo de conhecimento geral e os marcadores devem seguir distinguíveis no claro e no escuro.

### Administração

Use nomes de páginas orientados à tarefa e feedback após gravações. Indique quando uma operação enfileira trabalho para o worker e quando ela termina. Apresente estados com texto, ícone e, quando adequado, cor.

### Apresentações e documentos acadêmicos

Descreva o RAG como artefato de apoio à gestão do conhecimento técnico no contexto da Fábrica de Software. Distinga o que é implementado, diagnosticado e fora do escopo nos CBBs da capacidade KM. A taxonomia de ativos do projeto (classes A1–A5) é outra classificação; escreva “classe A3” para ativos e “KM B5”, por exemplo, para um CBB. Não confunda a origem histórica na KAM com os códigos atuais do KM; use o prefixo do sistema quando mencionar CBBs.

## 8. Regras para manter consistência

1. A fonte de verdade visual é `src/rag_fabrica/app/.streamlit/config.toml`; as convenções estão em `docs/arquitetura/interface.md`.
2. Regras de comportamento vêm dos requisitos, ADRs e especificações aprovadas, não deste documento.
3. Não acrescente provedor ou modelo à comunicação da marca como se fosse identidade do produto; modelo e provedor são configuração técnica.
4. Não use uma fonte, citação ou autoria sem vínculo verificável com o índice.
5. Não represente a marca com cores que contrariem o tema ou reduzam contraste.
6. Mudanças de identidade visual devem manter leitura nos temas claro e escuro, teclado, estados de foco e responsividade.
7. Recomendações deste documento não autorizam mudança de interface. Mudanças de produto seguem o fluxo de spec do repositório.

## 9. Referências internas

- [README](../../README.md) — visão do projeto.
- [Convenções da interface](../arquitetura/interface.md) — tema, navegação e padrões de interação.
- [Tema](../../src/rag_fabrica/app/.streamlit/config.toml) — cores e títulos configurados.
- [CSS do login](../../src/rag_fabrica/app/login/estilo.css) — tokens e exceções da apresentação.
- [Testes do tema](../../tests/app/test_tema.py) — pares de cores cobertos pela verificação automatizada.
- [Requisitos funcionais](../requisitos/funcionais.md) — fontes, abstenção e permissões.
- [ADR-0030](../adr/0030-km-no-lugar-da-kam.md) — transição de KAM para KM; conferir o estado vigente da decisão.
- [Estado](../memoria/estado.md) e [pendências](../memoria/pendencias.md) — trabalho em andamento e decisões abertas.

## 10. Registro da revisão

**Versão 1.2 — 31 de outubro de 2026.** Revisão documental orientada por `impeccable`, `ui-ux-pro-max` e pelo contexto acadêmico do projeto:

- Separação entre implementação vigente, recomendação e exceção do login.
- Correção do escopo do acervo, incluindo documentos vinculados aos projetos.
- Correção das descrições de movimento, ícones, tipografia, cantos e sombras contra o código; distinção entre marcador `[geral]` e selo exibido no chat.
- Exemplos de mensagens por estado e critérios de teclado, zoom e leitura em telas estreitas.
- Distinção entre classes de ativos e CBBs do KM. O ADR-0030 e o AGENTS.md prevalecem sobre os trechos desatualizados da skill que ainda dizem que os documentos vivos usam KAM.

A conferência foi documental e por cálculo de cores; os 44 testes existentes de `tests/app/test_tema.py` passaram. O detector da skill retornou lista vazia sem confirmar cobertura de Markdown, portanto não foi usado como evidência de qualidade visual. A revisão visual em navegador, incluindo foco, leitor de tela, zoom e dimensões dos alvos, continua necessária para declarar conformidade das telas.

### Identidade em uma frase

**RAG Fábrica** ajuda a encontrar e entender o conhecimento técnico que a Fábrica registrou. Sua identidade deve parecer clara, confiável, técnica e sóbria. Azul destaca ações; superfícies neutras protegem a leitura. A voz responde em português, mostra evidências e admite limites. Toda apresentação deve preservar a diferença entre material recuperado e conhecimento geral do modelo.
