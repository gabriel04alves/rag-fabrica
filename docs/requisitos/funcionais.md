# Requisitos funcionais

São 19 requisitos: 11 levantados pelo autor e 8 acrescentados na análise. Cada um traz como fazer no Streamlit e um critério de aceite, que vira o "pronto quando" das specs do SDD.

Fonte: [especificação de 2026-10-04](../contexto/2026-10-04-especificacao-artefato-rag.md). Mudar um requisito exige ADR ou decisão registrada em `memoria/pendencias.md`.

## Resumo

| ID | Requisito | Origem | Prioridade | CBB (KM) |
| --- | --- | --- | --- | --- |
| RF01 | O admin cria projetos e associa repositórios a eles | Autor | Must | B2, B3 |
| RF02 | O admin vê o estado dos repositórios e dispara sincronizar, reindexar, pausar e remover | Autor | Must | B2, B3 |
| RF03 | O sistema sincroniza por agenda e sob demanda, reprocessando só o que mudou | Autor, reformulado | Should | B2 |
| RF04 | O admin envia documentos técnicos e os vincula a projetos | Autor | Should | B2, B3 |
| RF05 | Base técnica externa, com livros em PDF | Autor | Won't | Nenhum |
| RF06 | O usuário conversa com histórico salvo, num escopo de projeto e repositórios | Autor | Must | B5 |
| RF07 | As respostas saem em markdown, com mermaid quando cabe | Autor | Could | B5 |
| RF08 | O sistema responde aos tipos de pergunta da taxonomia | Autor, a confirmar | Pendente | B5 |
| RF09 | O admin ajusta o modelo em perfis versionados; a chave fica no `.env` | Autor, reformulado | Should | A4 |
| RF10 | O admin escreve a política de resposta; as regras fixas ficam no código | Autor, reformulado | Should | A4 |
| RF11 | Login pelo Google e dois papéis, admin e usuário | Autor, reformulado | Must | A4; a permissão por projeto também B3 (a conferir) |
| RF12 | Toda resposta cita as fontes com link | Análise | Must | B5 |
| RF13 | A resposta mostra a autoria e o sistema responde "quem sabe sobre X" | Análise | Must | A2 |
| RF14 | Sem evidência, o sistema se abstém | Análise | Must | B5 |
| RF15 | Todo ativo é classificado na taxonomia | Análise | Must | B3 |
| RF16 | Toda consulta é registrada, com painel de uso | Análise | Must | B4 |
| RF17 | O usuário avalia cada resposta | Análise | Should | B4 |
| RF18 | Segredos são filtrados na ingestão | Análise | Must | A4 |
| RF19 | A avaliação roda com índice e perfil congelados | Análise | Must | Avaliação |
| RF20 | O usuário compartilha uma conversa por link interno, só leitura e revogável, e quem recebe pode continuá-la; o dono também a exporta em JSON | Usuários | Could | B5 |

A coluna CBB traz o código do KM do IT-CMF desde 2026-10-31 ([ADR-0030](../adr/0030-km-no-lugar-da-kam.md)); as specs finalizadas usam o da KAM, com a tradução em `.claude/skills/tcc-rag-fabrica/references/kam-e-km.md`, seção 3. "Avaliação" marca o requisito do método, sem CBB.

RF08 fica sem prioridade até a resposta pendente. O RF11 virou Must em 2026-10-20: o login entra mesmo sem a avaliação com bolsistas, porque o sistema terá mais de um usuário (decisão do humano, SPEC-014).

## Detalhe

### RF01 — Projetos com repositórios

- **Como:** página Admin › Projetos, com as tabelas `projetos` e `repositorios`. O admin escolhe entre os repositórios já ingeridos, que o chat consulta; o inventário da organização, feito no levantamento, alimenta a ingestão em Admin › Repositórios (SPEC-055).
- **Aceite:** um projeto com dois repositórios aparece no seletor de escopo do chat.

### RF02 — Gestão dos repositórios

- **Como:** página Admin › Repositórios com último SHA, data, contagem por classe e erros. Cada ação grava um pedido em `jobs`, e o worker executa.
- **Aceite:** "reindexar" termina com o job concluído e a contagem por classe atualizada, sem travar a interface.

### RF03 — Sincronização incremental

- **Como:** o worker compara o SHA remoto com o último ingerido e busca issues e PRs por `updated_at`. Arquivo removido ou renomeado apaga seus chunks. Webhook fica como trabalho futuro.
- **Aceite:** um commit que altera um arquivo reindexa só os chunks desse arquivo.

### RF04 — Documentação técnica

- **Como:** `st.file_uploader` em Admin › Projetos, aceitando PDF com camada de texto, DOCX e Markdown, até 20 MB; o núcleo recusa os demais com mensagem em português. O app grava o original na camada bruta (`bruto/documentos/<hash>`) e enfileira um job `documento`; o worker extrai o texto (página do PDF, seção do DOCX e do Markdown), mascara os segredos e indexa na collection de documentos. O admin escolhe a classe: A2 (documentação) ou A4 (atas e planos, [ADR-0022](../adr/0022-classe-a4-pelo-upload.md)). O documento é guardado uma vez, pelo hash, e vinculado a vários projetos; a busca filtra pelos documentos do projeto da conversa. O envio aceita vários arquivos e uma descrição opcional, que vai no cabeçalho dos chunks. Em Admin › Documentos, o admin edita a descrição, envia versão nova (os vínculos ficam, e as versões anteriores ficam registradas) e remove o documento por um job do worker (SPEC-016).
- **Aceite:** uma pergunta no escopo do projeto cita o documento enviado.

### RF05 — Base técnica externa

- Fora do escopo; o motivo está em [Fora do escopo](#fora-do-escopo).

### RF06 — Chat conversacional

- **Como:** `st.chat_message` e `st.chat_input`, com as conversas na barra lateral. A conversa tem escopo fixo, e trocar o escopo abre conversa nova. A busca junta as collections do escopo com limite por repositório.
- **Aceite:** uma pergunta de acompanhamento, como "e no frontend?", é respondida com o contexto da anterior.
- **Ramo nomeado (SPEC-044):** se a pergunta, ou a reescrita com o histórico ("e na dev?"), nomeia um ramo do escopo, a busca de código e documentação fica nesse ramo, nos dois modos, e as citações levam o ramo quando ele não é o padrão. O reconhecimento fica no núcleo, não no orquestrador.
- **Modo multiagente (SPEC-039, ADR-0025):** com `MODO_MULTIAGENTE=on`, um orquestrador planeja que especialistas acionar (código, documentação, porquê, autoria), cada um busca só na sua classe, com as próprias k vagas, um compositor junta as partes e um verificador confere antes da entrega, com teto de 9 chamadas ao LLM. O escopo continua o da conversa.

### RF07 — Markdown com mermaid

- **Como:** o modelo decide quando um diagrama ajuda a explicar, por uma regra fixa nas `INSTRUCOES`, sem gatilho por termos (SPEC-038, que removeu o `pede_diagrama` da SPEC-019). A regra pede uma explicação didática das partes que os trechos mostram, com citação no texto, e um só bloco `mermaid` (`flowchart` ou `sequenceDiagram`), até 15 nós, rótulos entre aspas, só com elementos dos trechos e sem citação dentro do diagrama. Se os trechos mostram só parte da estrutura, o modelo desenha essa parte e diz o que falta, em vez de se abster. O domínio confere o diagrama (tipo conhecido, pares e aspas fechados, sem `click` nem `%%{init}%%`, até 60 linhas); o válido aparece com `st.mermaid_chart`, e o inválido como código, com uma legenda. Um `[n]` dentro do diagrama não é citação (RF12) (SPEC-019). Para perguntas sobre o projeto inteiro, a ingestão gera por repositório um ativo mapa (A1), com a árvore de pastas do ramo padrão até 3 níveis, os arquivos-chave e as extensões, que vai para o contexto de toda resposta com evidência, depois dos trechos recuperados, e a resposta cita com link para a árvore no SHA ingerido. O mapa não é evidência: sem trecho abaixo do limiar, o sistema se abstém (RF14), e o registro da consulta guarda só os trechos recuperados (SPEC-038).
- **Aceite:** uma pergunta sobre um fluxo exibe o diagrama renderizado.

### RF08 — Tipos de pergunta

- **Como:** é requisito de qualidade, sem tela própria. As categorias do golden cobrem onde está (A1), como fazer (A2), por que foi assim (A3) e quem trabalhou (A5).
- **Aceite:** o relatório de avaliação traz métricas por categoria.

### RF09 — Configuração do modelo

- **Como:** página Admin › Configuração com modelo gerador, temperatura, top-k e limiar de abstenção. Cada alteração cria uma versão do perfil, e a tela só mostra se a chave existe no `.env`.
- **Aceite:** mudar a temperatura cria a versão seguinte, e as consultas depois disso registram essa versão.

### RF10 — Guardrails

- **Como:** um campo de texto no perfil do RF09, anexado às instruções do sistema. Citar fontes, abster-se, não exibir segredos e tratar o contexto como dado ficam fixos no código.
- **Aceite:** uma política que proíbe um tema faz o sistema recusar perguntas sobre ele.

### RF11 — Usuários e papéis

- **Como:** `st.login` com Google e a tabela `usuarios` (e-mail, papel, ativo, consentimento), editada pelo admin em Admin › Usuários. O `st.navigation` mostra as páginas por papel, e o núcleo confere o papel em cada caso de uso de admin. A entrada também é conferida no núcleo a cada interação (`Entrar`): e-mail verificado pelo Google, conta liberada e ativa e o termo de consentimento aceito; desativar uma conta vale na próxima ação dela. O sistema nunca fica sem admin ativo. O segredo do OAuth fica só no `.env` e chega ao Streamlit em memória, pelo lançador `app/servidor.py` (SPEC-014). Cada projeto é aberto ou restrito, e o admin liga usuários aos projetos restritos; o núcleo confere a permissão ao montar o escopo ([ADR-0016](../adr/0016-permissao-por-projeto.md)).
- **Aceite:** quem não é admin não vê nem executa as páginas de admin.

### RF12 — Citação com link

- **Como:** link permanente do GitHub no SHA ingerido, com intervalo de linhas; link da issue ou do PR, com a data no rótulo da issue, do PR e do commit; link da linha do tempo para a página de commits do período, no SHA do ramo padrão (SPEC-025); nome e página (PDF) ou seção (DOCX e Markdown) do documento enviado, com link para a página do app que mostra o texto mascarado da parte (SPEC-016).
- **Aceite:** toda resposta que não é abstenção traz ao menos uma fonte clicável.
- **Modo multiagente (ADR-0026):** cada afirmação marca a origem. `[n]` é o material da Fábrica, obrigatório em afirmação sobre o projeto, e vira link renumerado contra os trechos que os agentes recuperaram; número fora desse conjunto não vira link. `[geral]` é o conhecimento do modelo, aparece como o selo "conhecimento geral" e nunca vira fonte; `consultas.marcas_gerais` conta as marcas.

### RF13 — Autoria

- **Como:** autores por arquivo derivados do `git log`, exibidos pelo handle do GitHub, nunca pelo e-mail.
- **Aceite:** as respostas às perguntas de autoria do golden batem com o histórico do git.

### RF14 — Abstenção

- **Como:** duas vias, e `consultas.origem_abstencao` registra qual delas agiu. Pelo limiar: nenhum trecho fica abaixo do limiar de distância do perfil, e o LLM da resposta não é chamado. Pelo modelo: há trechos, mas não respondem, e o modelo abre a resposta com um marcador fixo pedido no prompt, na mesma chamada, sem chamada extra. A distância sozinha não separa a pergunta fora do escopo das legítimas (verificação da SPEC-007). Nas duas, a resposta diz que não encontrou, sem fontes, e sugere quem trabalhou na área, quando houver (SPEC-008).
- **Aceite:** as perguntas sobre projeto inexistente recebem abstenção.
- **Ramo nomeado (SPEC-044):** se o ramo pedido não tem evidência, a abstenção diz em que ramo o conteúdo aparece, ou que o ramo existe e não o tem, sem chamar o LLM. O ramo que nenhum repositório do escopo tem recebe um aviso no início, com os ramos de cada repositório, e a busca segue sem o filtro. `consultas.ramo` e `ramo_situacao` registram o caso.
- **Modo multiagente (ADR-0026):** sem evidência abaixo do limiar em nenhuma classe (origem `limiar`) ou com todos os especialistas sem evidência (origem `modelo`), a resposta abre com "Não encontrei isso nos repositórios do escopo.", pode ensinar o conceito geral só com `[geral]`, sem fontes, e sugere quem trabalhou na área. `abstencao` e a origem ficam no registro como no modo simples.

### RF15 — Classificação na taxonomia

- **Como:** regra por origem e caminho: código e o mapa do repositório são A1; README, docs e ADR são A2; issue, PR, mensagem de commit e a linha do tempo do repositório são A3; autoria é A5. No upload, o admin escolhe a classe, entre A2 e A4 (ADR-0022).
- **Aceite:** uma amostra conferida à mão tem a acurácia reportada.

### RF16 — Log e painel de uso

- **Como:** tabela `consultas` desde o primeiro dia. A página Admin › Painel usa os gráficos nativos do Streamlit e lista as consultas sem resposta por data, projeto, escopo, classes recuperadas e via, sem o texto da pergunta (decisão do humano na SPEC-013).
- **Aceite:** toda resposta gera uma linha em `consultas`, com ativos, classes, versão do perfil, latência e tokens.

### RF17 — Feedback

- **Como:** `st.feedback` de polegar (voto 0 ou 1) em cada resposta, inclusive na abstenção, com comentário opcional depois do voto. Votar de novo troca o voto; desmarcar o retira, com o comentário. Só quem fez a pergunta avalia, conferido no núcleo, e o comentário tem os segredos mascarados (RF18). As respostas de antes da SPEC-018 ficam sem voto.
- **Leitura:** Admin › Painel mostra, no período, as respostas avaliadas, a taxa de votos positivos e quantas têm comentário, sem o texto do comentário nem quem votou (revisão acadêmica da SPEC-018).
- **Aceite:** o voto fica gravado na tabela `feedback`, ligado à linha de `consultas`, com o id pseudônimo (RNF04).

### RF18 — Filtro de segredos

- **Como:** varredura por padrões de credencial na camada prata, com o trecho mascarado antes do embedding.
- **Aceite:** um token de teste plantado num repositório não aparece no índice.

### RF19 — Modo avaliação

- **Como:** a rodada congela o índice no SHA de cada repositório, fixa uma versão do perfil e pausa a sincronização.
- **Aceite:** o relatório lista os SHAs e a versão, e repetir a rodada reproduz as métricas dentro da dispersão.

### RF20 — Conversa compartilhada

- **Origem:** feedback dos usuários, que pediram para compartilhar conversas entre si; escolhido pelo humano no roadmap de 2026-11-22 (SPEC-056, [ADR-0034](../adr/0034-conversa-compartilhada-por-link-interno.md)).
- **Como:** o dono gera um link interno, com token aleatório guardado só como hash; cada conversa tem no máximo um link ativo. Quem abre precisa estar logado e ter permissão no projeto, conferida no núcleo, e vê a conversa só para leitura, até a mensagem do momento do compartilhamento, com as citações e sem os votos. "Continuar numa conversa minha" copia o histórico para uma conversa nova de quem recebeu. O dono revoga o link. Nada liga quem recebe a quem compartilhou (RNF04). Pelos três pontos da conversa, o dono também a exporta em `.json`, com as mensagens e as fontes clicáveis, sem o id pseudônimo nem os votos.
- **Aceite:** quem tem permissão abre o link e continua a conversa, e a pergunta seguinte usa o histórico copiado; depois da revogação, o link mostra só a mensagem de link revogado. O dono baixa a conversa em `.json`, com o título, o projeto, os repositórios, as mensagens com data e as fontes com link clicável e autoria pelo handle, e sem o id pseudônimo, o `consulta_id` nem os votos; quem não é o dono não exporta.

## Fora do escopo

O que fica fora tem motivo registrado, para virar delimitação no texto e não omissão.

- **Livros e base técnica externa (RF05):** não são memória organizacional, competem com issues e PRs na recuperação e levantam questão de direito autoral.
- **Ingestão por webhook a cada commit:** exige endpoint público; a sincronização agendada cobre o pedido (RF03).
- **Comparação de embeddings e de estratégias de chunking:** responde outra pergunta de pesquisa e dobraria a indexação.
- **tept e infraestrutura AWS:** removidos; a entrega é local, via Docker Compose.

## Trabalho futuro

Eram bônus; saíram do prazo do TCC e ficam como trabalho futuro (roadmap de 2026-10-30, segundo).

- **Busca híbrida (BM25 com vetorial):** usaria o FTS5 no mesmo SQLite, sem refazer os embeddings ([SPEC-020](../specs/abandonadas/020-busca-hibrida.md), abandonada).
- **Exposição via MCP:** viraria só mais uma entrada do núcleo ([SPEC-021](../specs/abandonadas/021-mcp.md), abandonada).
