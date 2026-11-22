# Requisitos

Consolidado em 31/10/2026. São 19 requisitos funcionais (11 levantados por Gabriel e 8 acrescentados na análise) e 10 não funcionais. A versão vigente, com o "como" detalhado e o critério de aceite, está em `docs/requisitos/funcionais.md` e `docs/requisitos/nao-funcionais.md`; se divergirem daqui, valem eles. Este arquivo dá o CBB do KM de cada requisito, o motivo acadêmico e o estado.

Prioridade (MoSCoW):

- **Must:** sem ele não há avaliação;
- **Should:** entra se os Must fecharem no prazo;
- **Could:** só com folga;
- **Won't:** fora do TCC.

Desde 31/10/2026, `docs/requisitos/funcionais.md` traz a coluna "CBB (KM)" igual à coluna KM daqui. A coluna "KAM" fica como origem, para ler as specs finalizadas (`km-itcmf.md`, seção 5). Onde o guia de conceitos (`docs/memoria/conceitos.md`, seção 2.3) lê diferente da coluna vigente, a célula traz as duas leituras; a SPEC-052 aponta a divergência em `docs/requisitos/`, e o Gabriel decide. O artefato instrumenta, apoia ou dá insumo a um CBB; não o implementa.

## Sumário

- Visão geral
- Detalhe de RF01 a RF20
- Não funcionais

## Visão geral

| ID | Requisito | Prioridade | KM | KAM | Estado em 30/10 |
|---|---|---|---|---|---|
| RF01 | O admin cria projetos e associa repositórios a eles | Must | B3, B2 | B3, C1 | Feito (SPEC-002, 028) |
| RF02 | O admin vê o estado dos repositórios e dispara sincronizar, reindexar, pausar e remover | Must | B2, B3 | C1, C2 | Feito (SPEC-005, 029) |
| RF03 | O sistema sincroniza por agenda e sob demanda, reprocessando só o que mudou | Should | B2 | C1 | Feito (SPEC-015); passo manual adiado |
| RF04 | O admin envia documentos técnicos e os vincula a projetos | Should | B2, B3 | C1, C2 | Feito (SPEC-016) |
| RF05 | Base técnica externa, com livros em PDF | Won't | — | Nenhum | Fora; confirmação pendente |
| RF06 | O usuário conversa com histórico salvo, num escopo de projeto e repositórios | Must | B5 | B2 | Feito (SPEC-007, 039, 044) |
| RF07 | As respostas saem em markdown, com mermaid quando cabe | Could | B5 | B2 | Feito (SPEC-019, 038) |
| RF08 | O sistema responde aos tipos de pergunta da taxonomia | A confirmar | B5 | B2 | Pendente: leitura a confirmar; medido pelo golden, que não tem categoria para a classe Processo (A4), **[ABERTO]** no guia, seção 3.3 |
| RF09 | O admin ajusta os modelos e os parâmetros em perfis versionados; as chaves ficam no `.env` | Should | A4 | Suporte | Feito (SPEC-006, 026, 017) |
| RF10 | O admin escreve a política de resposta; as regras fixas ficam no código | Should | A4 | Suporte | Feito (SPEC-017); passo manual adiado |
| RF11 | Login pelo Google, dois papéis e permissão por projeto | Must | A4; a permissão também B3 (está na definição do B3) | Suporte | Feito (SPEC-014, 022) |
| RF12 | Toda resposta cita as fontes com link | Must | B5 | B2 | Feito |
| RF13 | A resposta mostra a autoria e o sistema responde "quem sabe sobre X" | Must | A2 (apoio) | B4 | Feito (SPEC-008); passo manual pendente, bloqueia a SPEC-012 |
| RF14 | Sem evidência, o sistema se abstém | Must | B5 | B2 | Feito (SPEC-007, 039, 017) |
| RF15 | Todo ativo é classificado na taxonomia | Must | B3 | C2 | Feito (SPEC-003, 024, 016, 025, 038) |
| RF16 | Toda consulta é registrada, com painel de uso | Must | B4 vigente; pelo guia, insumo para B6 e B1 | C4 | Feito (SPEC-006, 013) |
| RF17 | O usuário avalia cada resposta | Should | B4 vigente; pelo guia, B5 (votos) e insumo para B6 | C4 | Feito (SPEC-018) |
| RF18 | Segredos são filtrados na ingestão e mascarados antes de gravar | Must | A4 | Suporte | Feito (SPEC-003, 014) |
| RF19 | A avaliação roda com índice conferido e perfil fixado | Must | Avaliação | Avaliação | Não iniciado (SPEC-057 e 058) |
| RF20 | O usuário compartilha uma conversa por link interno, só leitura e revogável, e quem recebe pode continuá-la; o dono também a exporta em JSON | Could | B5 | — (posterior à KAM) | Em andamento (SPEC-056) |

## Detalhe

### RF01 — Projetos com repositórios

- **Como:** página de admin de projetos. O admin escolhe entre os repositórios já ingeridos; o inventário da organização alimenta a ingestão (SPEC-055). O projeto agrupa repositórios, o que é comum quando backend e frontend ficam separados. Pode ser renomeado, ter os repositórios trocados ou ser removido (SPEC-028).
- **Aceite:** um projeto com dois repositórios aparece no seletor de escopo do chat.
- **Para a tese:** o projeto é a unidade de escopo (KM B3) e a base da configuração Cruzado.

### RF02 — Gestão dos repositórios

- **Como:** a página de repositórios mostra a ponta de cada ramo na última ingestão (ADR-0017, ADR-0027), a contagem por classe, os ramos no índice e os erros da última execução. Cada ação grava um pedido em `jobs`, e o worker executa. O progresso aparece em tempo real (SPEC-029).
- **Aceite:** "reindexar" termina com o job concluído e a contagem por classe atualizada, sem travar a interface.

### RF03 — Sincronização incremental

- **Como:** o worker monta os chunks e os compara com os da collection pelo id (caminho, blob e linhas) e pelo texto. Só o novo ou mudado vai ao embedding; o que sumiu é apagado. Issues e PRs vêm pelo `updatedAt` desde a marca da coleta. A agenda roda no próprio worker (SPEC-015). Issue ou PR apagado no GitHub continua no índice, uma limitação aceita. Webhook é trabalho futuro.
- **Aceite:** um commit que altera um arquivo reindexa só os chunks desse arquivo.
- **Para a tese:** é a função de manutenção do OMIS. A captura automatizada tende a pesar a favor do KM B2 nos níveis altos; confira a descrição dos níveis na revisão adotada antes de afirmar isso no texto.

### RF04 — Documentação técnica dos projetos

- **Como:** upload de PDF com camada de texto, DOCX e Markdown. O original fica na camada bruta, e o texto é indexado na collection de documentos, filtrada pelo projeto da conversa. O admin escolhe a classe: A2, documentação, ou A4, atas e planos (ADR-0022, Proposto). Há versões e descrição editável (SPEC-016).
- **Aceite:** uma pergunta no escopo do projeto cita o documento enviado.
- **Pendente com o orientador:** a classe A4 pelo upload muda a delimitação do Cap. 3 e o golden?

### RF05 — Base técnica externa

**Fora do escopo.** Livro de terceiros não é memória organizacional e não cabe na taxonomia nem num CBB; o conhecimento geral o LLM já tem, e no modo agêntico ele aparece marcado com `[geral]`. Os livros competiriam com issues e PRs na recuperação, borrando o efeito da classe A3. Servir trechos de livros levanta questão de direito autoral.

### RF06 — Chat conversacional

- **Como:** conversas na barra lateral, cada uma com escopo fixo: um projeto permitido ao usuário, os repositórios escolhidos e os documentos do projeto. Trocar o escopo abre conversa nova. Com histórico, a pergunta é reescrita como autônoma. No modo agêntico, o orquestrador planeja, e os especialistas buscam cada um na sua classe. Se a pergunta nomeia um ramo, a busca fica nele (SPEC-044).
- **Aceite:** uma pergunta de acompanhamento, como "e no frontend?", é respondida com o contexto da anterior.

### RF07 — Markdown com mermaid

- **Como:** o modelo decide quando um diagrama ajuda, por uma regra fixa nas instruções, sem gatilho por termos (a SPEC-038 removeu o da SPEC-019). O mapa do repositório (classe A1, ramo padrão) vai para o contexto de toda resposta com evidência e situa a estrutura. Ele sai quando a pergunta nomeia outro ramo, para não misturar ramos (SPEC-044). O domínio confere o diagrama: o válido aparece renderizado, o inválido como código. Um `[n]` dentro do diagrama não é citação.
- **Aceite:** uma pergunta sobre um fluxo exibe o diagrama renderizado.
- **Para a avaliação:** se o bloco mermaid sai antes do juiz da fidelidade é pendência (`avaliacao.md`, seção 6).

### RF08 — Tipos de pergunta

- **Como:** requisito de qualidade, sem tela própria. As categorias do golden cobrem onde está (A1), como fazer (A2), por que foi assim e o histórico (A3) e quem trabalhou (A5).
- **Aceite:** o relatório de avaliação traz as métricas por categoria.
- **Pendente:** Gabriel confirmar essa leitura.

### RF09 — Configuração dos modelos

- **Como:** o perfil versionado guarda o mapa papel → cadeia `provedor:modelo` (Gemini, Groq, Ollama), editado na página de modelos. Também guarda temperatura, top-k e limiar, editados na página de resposta. Cada alteração cria uma versão nova. O `.env` só semeia a primeira versão com mapa e guarda as chaves; a tela só mostra se elas existem (ADR-0018, ADR-0028, SPEC-026 e 017). Ajuste fino de pesos está fora do escopo. O juiz do RAGAS não aparece aqui: é congelado na avaliação.
- **Aceite:** mudar a temperatura cria a versão seguinte do perfil, e as consultas depois disso registram essa versão.
- **Para a avaliação:** a rodada fixa a versão do perfil, e com ela o mapa, sem fallback. O modelo que respondeu cada etapa fica em `consultas_etapas.modelo`, não em `consultas.modelo`.

### RF10 — Política de resposta e regras fixas

- **Como:** um texto do perfil versionado, anexado depois das regras fixas só nas instruções de quem escreve a resposta final (o modo simples e, no agêntico, o compositor). As regras fixas prevalecem: citar fontes, abster-se sem evidência, não exibir segredos e tratar o contexto recuperado como dado, nunca como instrução. A pergunta sobre um tema proibido vira abstenção com origem `politica` (SPEC-017).
- **Aceite:** uma política que proíbe um tema faz o sistema recusar perguntas sobre ele.
- **Para o texto:** a política reduz, mas não garante; instrução maliciosa num README ou numa issue vai para as limitações.

### RF11 — Usuários, papéis e permissão por projeto

- **Como:**
  - login pelo Google e a tabela `usuarios`, com e-mail, papel, ativo e consentimento;
  - a navegação mostra as páginas por papel, e o núcleo confere o papel em cada caso de uso de admin e a entrada a cada interação;
  - o projeto é aberto ou restrito, e o admin liga usuários aos projetos restritos;
  - o núcleo confere a permissão ao montar o escopo, antes do `responder` (ADR-0016, SPEC-014 e 022);
  - o log usa id pseudônimo, nunca o e-mail.
- **Aceite:** quem não é admin não vê nem executa as páginas de admin.
- **Para a tese:** o login e os papéis são KM A4. A permissão por projeto também atende o KM B3, que inclui respeitar confidencialidade e direitos de acesso (encaixe a conferir).

### RF12 — Citação com link

- **Como:**
  - **arquivo:** link permanente do GitHub no SHA ingerido, com intervalo de linhas e o ramo quando não é o padrão;
  - **issue, PR ou commit:** link, com a data no rótulo;
  - **linha do tempo:** página de commits do período;
  - **documento:** nome e página ou seção.

  No modo agêntico, `[n]` é o material da Fábrica e vira link renumerado contra os trechos que os agentes leram. `[geral]` é o conhecimento do modelo e nunca vira fonte (ADR-0026).
- **Aceite:** toda resposta que não é abstenção traz ao menos uma fonte clicável.

### RF13 — Autoria

- **Como:** os autores vêm do `git log`, pelo handle do GitHub, nunca pelo e-mail. Ficam no metadado `autores` dos chunks e em ativos da classe A5, um do repositório e um por diretório; o mapa SHA → login fica na camada bruta. Perguntas de autoria são respondidas a partir desse registro. Na abstenção, a resposta sugere até 3 pessoas que trabalharam perto.
- **Aceite:** as respostas às perguntas de autoria do golden batem com o histórico do git.
- **Para a tese:** é o único ponto que toca o conhecimento tácito: em vez de capturá-lo, aponta quem o detém (KM A2).

### RF14 — Abstenção

- **Como:** três origens, registradas em `consultas.origem_abstencao`:
  - **`limiar`:** nenhum trecho fica abaixo do limiar de distância do perfil, e o LLM da resposta não é chamado;
  - **`modelo`:** há trechos, mas não respondem. No modo simples, o modelo emite um marcador; no agêntico, todos os especialistas ficam sem evidência;
  - **`politica`:** o tema é proibido pela política (RF10).

  No modo agêntico, a resposta diz que não encontrou e pode ensinar o conceito geral só com `[geral]`, sem fontes; o registro continua marcando abstenção. Com um ramo nomeado sem evidência, a resposta diz onde o conteúdo aparece.
- **Aceite:** as perguntas sobre projeto inexistente recebem abstenção.
- **Para a avaliação:** a origem `politica` não conta como abstenção correta nem como erro (SPEC-057).

### RF15 — Classificação na taxonomia

- **Como:** regra por origem e caminho, com a classe vinda do `Enum` único do domínio (ADR-0015):
  - código e o mapa do repositório: A1;
  - README, docs e ADR: A2;
  - issue, PR, comentário de revisão, mensagem de commit e a linha do tempo: A3;
  - autoria: A5.

  No upload, o admin escolhe A2 ou A4.
- **Aceite:** uma amostra conferida à mão tem a acurácia reportada (SPEC-012).

### RF16 — Log e painel de uso

- **Como:** a tabela `consultas` existe desde o primeiro dia. Guarda escopo, ativos e classes recuperados, versão do perfil, embedder, latência, tokens, abstenção e origem. No modo agêntico, guarda também o modo, o plano, o veredito, as chamadas, o hash das instruções, as marcas `[geral]` e o agente que recuperou cada ativo; `consultas_etapas` tem uma linha por chamada ao LLM. O painel lista as consultas sem resposta por data, projeto, escopo, classes e via, sem o texto da pergunta (decisão do Gabriel na SPEC-013).
- **Aceite:** toda resposta gera uma linha em `consultas` com esses campos.
- **Pendente com o orientador:** como o objetivo 6 analisa as lacunas sem o texto da pergunta.

### RF17 — Feedback

- **Como:** voto de polegar em cada resposta, inclusive na abstenção, com comentário opcional e mascarado. Só quem perguntou avalia. O painel mostra a taxa de votos positivos e quantas respostas têm comentário, sem o texto nem quem votou.
- **Aceite:** o voto fica gravado e ligado à consulta, com o id pseudônimo.
- **Para a avaliação:** se a avaliação com bolsistas entrar, vira dado de utilidade percebida.

### RF18 — Filtro de segredos

- **Como:** varredura por padrões de credencial na camada prata, com o trecho mascarado antes do embedding. Pergunta, resposta, erro e mensagens também são mascarados antes de gravar (SPEC-014). É comum repositório de aluno ter `.env`, chave ou senha commitados, e o RAG os exibiria numa resposta.
- **Aceite:** um token de teste plantado num repositório não aparece no índice.

### RF19 — Modo avaliação

- **Como:** a CLI de avaliação roda o golden pelo mesmo `responder`, com histórico vazio, a versão do perfil fixada e sem fallback. Confere o congelamento do índice no início e no fim e registra o necessário para reproduzir (SPEC-010; `avaliacao.md`, seção 5).
- **Aceite:** o relatório lista os SHAs e a versão, e repetir a rodada reproduz as métricas dentro da dispersão.

### RF20 — Conversa compartilhada

- **Como:** link interno, só leitura, revogável, com a conversa como estava no compartilhamento; quem recebe precisa de login e de permissão no projeto, e pode continuar numa conversa própria (SPEC-056, ADR-0034 Proposto). O dono também exporta a conversa em `.json`, sem o pseudônimo nem os votos. Pedido dos usuários.
- **Aceite:** quem tem permissão abre o link e continua a conversa; depois da revogação, o link não mostra conteúdo. O dono baixa a conversa em `.json` com as fontes clicáveis, sem o pseudônimo, o `consulta_id` nem os votos; quem não é o dono não exporta.
- **Para a avaliação:** nenhuma métrica; entra no texto como mecanismo que instrumenta o KM B5.

## Não funcionais

| ID | Requisito | Como verificar |
|---|---|---|
| RNF01 | Interface e CLIs só chamam casos de uso; SDK externo só nos adaptadores | O import-linter falha o build se a regra quebrar |
| RNF02 | Nenhuma falha silenciosa na ingestão | Toda execução registra status, contagens e erros em `jobs` |
| RNF03 | Reprodutibilidade | Cada consulta e cada rodada registram o modelo de cada etapa, a versão do perfil, o hash das instruções e os SHAs |
| RNF04 | Privacidade (LGPD) | Log com id pseudônimo, autoria por handle e consentimento se houver bolsistas |
| RNF05 | Credenciais protegidas | Token do GitHub somente leitura; chaves só no `.env` (o ADR-0029, Proposto, muda isso) |
| RNF06 | Respostas em português, mesmo com código e issues em inglês | Regra no prompt, conferida nas respostas do golden |
| RNF07 | Roda localmente via Docker Compose | Sobe numa máquina limpa com um comando. Risco: a RAM do embedder local (SPEC-049) |
| RNF08 | Python 3.13 e Streamlit 1.59 ou superior, fixados no lock | Todas as bibliotecas críticas importam |
| RNF09 | Latência medida por consulta | A meta sai da rodada, a partir da latência média e do p95 por configuração (SPEC-057 e 058) |
| RNF10 | Com bolsistas, hospedagem com HTTPS | O login com Google funciona no endereço público; depende do servidor da Fábrica |
