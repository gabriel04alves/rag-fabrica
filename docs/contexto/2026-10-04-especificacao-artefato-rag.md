# Especificação do artefato RAG — tecnologias, arquitetura e requisitos

Oct 4, 2026 · @Gabriel Alves

O artefato será um app Streamlit sobre um núcleo de portas e adaptadores, com um worker de ingestão e uma CLI de avaliação, sobre ChromaDB e SQLite locais. A análise que levou a isso está no Doc e no Doc.

## Tecnologias escolhidas

Quatorze escolhas compõem a stack: seis decididas, seis assumidas por padrão e duas pendentes.

| Camada | Escolha | Status | Motivo |
| --- | --- | --- | --- |
| Interface | Streamlit 1.59 ou superior | Decidido | Menor esforço; chat, mermaid e `st.login` nativos ([notas da 1.59](https://github.com/streamlit/docs/pull/1498)) |
| Linguagem | Python 3.13, fixado com uv | Assumido, confirmar | A 3.15 só sai em 9/10 ([python.org](https://www.python.org/downloads/release/python-3150rc3/)) e a 3.14 quebra o import do ChromaDB ([issue](https://github.com/chroma-core/chroma/issues/5996)) |
| Login e papéis | `st.login` com Google; papéis checados no núcleo | Decidido | Sem senha própria, e a autorização fica testável no núcleo |
| Índice vetorial | ChromaDB local, uma collection por repositório | Decidido | Resolveu a RAM e é a estrutura do B3 |
| Catálogo, conversas e log | SQLite em modo WAL | Assumido, confirmar | Arquivo único, sem servidor, aguenta o app e o worker juntos |
| Camada bruta | Disco: clones e JSON de issues e PRs | Assumido, confirmar | O GitHub é consultado uma vez; reprocessar não gasta API |
| Embeddings | `gemini-embedding-001` a 768 dimensões | Assumido, confirmar | O 2 só existe como preview na Gemini API ([modelo](https://ai.google.dev/gemini-api/docs/models/gemini-embedding-2-preview)); chunks limitados a 2.048 tokens |
| Geração | Gemini Flash, versão a escolher e congelar | Pendente | A POC usa o 2.5 Flash, e a API já anuncia o 3.8 Flash |
| Juiz do RAGAS | Outro modelo, diferente do gerador | Pendente | Evita o gerador avaliar a si mesmo |
| Avaliação | RAGAS, versão fixada no lock | Decidido | As métricas mudam entre versões |
| Coleta | API do GitHub com token somente leitura, mais git | Assumido, confirmar | Você tem acesso de membro à organização |
| Arquitetura | Portas e adaptadores; fronteiras checadas pelo import-linter | Decidido | Atende o seu pedido de separar interface e núcleo |
| Entrega | Docker Compose | Assumido, confirmar | Sobe numa máquina da Fábrica sem nuvem própria |
| Desenvolvimento | Claude Code e Codex guiados por pacote SDD | Decidido | Uma spec com critério de aceite por entrega |

Ficaram de fora: tept e AWS, removidos; Gradio, Django, DRF, Vue e Astro, avaliados no guia de stack.

## Arquitetura com Streamlit puro

&#91;embedded content: contêineres · Streamlit puro\]

Os três processos usam o núcleo como biblioteca. Só o worker escreve no índice; o app e a CLI só leem.

## Módulos e dependências

&#91;embedded content: módulos · portas e adaptadores\]

O núcleo não importa Streamlit, Chroma nem o SDK do Gemini; trocar qualquer um deles é trocar um adaptador.

## Fluxo de uma pergunta e regras

Cada pergunta passa por duas chamadas ao LLM e uma busca no escopo da conversa, e termina registrada no log.

### Fluxo de uma pergunta

1. O app recebe a pergunta e o escopo da conversa: um projeto, os repositórios escolhidos e os documentos do projeto.
2. Primeira chamada ao LLM: reescreve a pergunta como autônoma, usando o histórico da conversa.
3. O núcleo gera o embedding da pergunta e busca o top-k em cada collection do escopo.
4. Os resultados são juntados com um limite por repositório. Se nenhum passa do limiar do perfil, o sistema se abstém e sugere quem trabalhou na área (RF14, RF13).
5. Segunda chamada ao LLM: gera a resposta a partir do contexto, citando as fontes (RF12).
6. O núcleo anexa a autoria dos arquivos citados e registra a consulta com ativos, classes, versão do perfil, latência e tokens (RF13, RF16).
7. O app renderiza o markdown, com mermaid quando houver (RF07).

### Regras de arquitetura

- A interface e as CLIs só chamam casos de uso; SDK externo só aparece nos adaptadores (RNF01).
- Só o worker escreve no Chroma; o app e a CLI de avaliação só leem.
- A interface enfileira pedidos na tabela `jobs`, e o worker executa (RF02).
- A CLI de avaliação chama o mesmo `responder`, com histórico vazio e índice congelado (RF19).
- Um módulo de composição lê o `.env` e liga cada adaptador à sua porta; os segredos não saem dali (RNF05).

## Requisitos funcionais

São 19 requisitos: 11 levantados por você e 8 acrescentados na análise. Dez são Must, quase todos no caminho de ingestão, resposta e avaliação.

| ID | Requisito | Origem | Prioridade | CBB |
| --- | --- | --- | --- | --- |
| RF01 | O admin cria projetos e associa repositórios a eles | Você | Must | B3, C1 |
| RF02 | O admin vê o estado dos repositórios e dispara sincronizar, reindexar, pausar e remover | Você | Must | C1, C2 |
| RF03 | O sistema sincroniza por agenda e sob demanda, reprocessando só o que mudou | Você, reformulado | Should | C1 |
| RF04 | O admin envia documentos técnicos e os vincula a projetos | Você | Should | C1, C2 |
| RF05 | Base técnica externa, com livros em PDF | Você | Won't | Nenhum |
| RF06 | O usuário conversa com histórico salvo, num escopo de projeto e repositórios | Você | Must | B2 |
| RF07 | As respostas saem em markdown, com mermaid quando cabe | Você | Could | B2 |
| RF08 | O sistema responde aos tipos de pergunta da taxonomia | Você, a confirmar |  | B2 |
| RF09 | O admin ajusta o modelo em perfis versionados; a chave fica no `.env` | Você, reformulado | Should | Suporte |
| RF10 | O admin escreve a política de resposta; as regras fixas ficam no código | Você, reformulado | Should | Suporte |
| RF11 | Login pelo Google e dois papéis, admin e usuário | Você, reformulado |  | Suporte |
| RF12 | Toda resposta cita as fontes com link | Análise | Must | B2 |
| RF13 | A resposta mostra a autoria e o sistema responde "quem sabe sobre X" | Análise | Must | B4 |
| RF14 | Sem evidência, o sistema se abstém | Análise | Must | B2 |
| RF15 | Todo ativo é classificado na taxonomia | Análise | Must | C2 |
| RF16 | Toda consulta é registrada, com painel de uso | Análise | Must | C4 |
| RF17 | O usuário avalia cada resposta | Análise | Should | C4 |
| RF18 | Segredos são filtrados na ingestão | Análise | Must | Suporte |
| RF19 | A avaliação roda com índice e perfil congelados | Análise | Must | Avaliação |

RF08 e RF11 ficam sem prioridade até as respostas pendentes; o RF11 vira Must se os bolsistas usarem o sistema.

## Requisitos em detalhe

Cada requisito traz como fazer no Streamlit e um critério de aceite, que vira o "pronto quando" das specs do SDD.

### RF01 — Projetos com repositórios

- **Como:** página Admin › Projetos, com as tabelas `projetos` e `repositorios`. O admin escolhe os repositórios a partir do inventário da organização feito no levantamento.
- **Aceite:** um projeto com dois repositórios aparece no seletor de escopo do chat.

### RF02 — Gestão dos repositórios

- **Como:** página Admin › Repositórios com último SHA, data, contagem por classe e erros. Cada ação grava um pedido em `jobs`, e o worker executa.
- **Aceite:** "reindexar" termina com o job concluído e a contagem por classe atualizada, sem travar a interface.

### RF03 — Sincronização incremental

- **Como:** o worker compara o SHA remoto com o último ingerido e busca issues e PRs por `updated_at`. Arquivo removido ou renomeado apaga seus chunks. Webhook fica como trabalho futuro.
- **Aceite:** um commit que altera um arquivo reindexa só os chunks desse arquivo.

### RF04 — Documentação técnica

- **Como:** `st.file_uploader` na página do projeto, aceitando PDF com texto, DOCX e Markdown. O original vai para o disco, e o texto vira ativo A2, guardado uma vez e vinculado a vários projetos.
- **Aceite:** uma pergunta no escopo do projeto cita o documento enviado.

### RF05 — Base técnica externa

- Fora do escopo; o motivo está na seção Fora do escopo.

### RF06 — Chat conversacional

- **Como:** `st.chat_message` e `st.chat_input`, com as conversas na barra lateral. A conversa tem escopo fixo, e trocar o escopo abre conversa nova. A busca junta as collections do escopo com limite por repositório.
- **Aceite:** uma pergunta de acompanhamento, como "e no frontend?", é respondida com o contexto da anterior.

### RF07 — Markdown com mermaid

- **Como:** o `st.markdown` renderiza mermaid desde a 1.59. Se o diagrama vier com erro, o app mostra o código. O prompt só pede diagrama quando a pergunta é sobre estrutura ou fluxo.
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

- **Como:** `st.login` com Google e a tabela `usuarios` (e-mail, papel, ativo), editada pelo admin. O `st.navigation` mostra as páginas por papel, e o núcleo confere o papel em cada caso de uso de admin.
- **Aceite:** quem não é admin não vê nem executa as páginas de admin.

### RF12 — Citação com link

- **Como:** link permanente do GitHub no SHA ingerido, com intervalo de linhas; link da issue ou do PR; nome e página do documento.
- **Aceite:** toda resposta que não é abstenção traz ao menos uma fonte clicável.

### RF13 — Autoria

- **Como:** autores por arquivo derivados do `git log`, exibidos pelo handle do GitHub, nunca pelo e-mail.
- **Aceite:** as respostas às perguntas de autoria do golden batem com o histórico do git.

### RF14 — Abstenção

- **Como:** abaixo do limiar do perfil, a resposta diz que não encontrou e sugere quem trabalhou na área, quando houver.
- **Aceite:** as perguntas sobre projeto inexistente recebem abstenção.

### RF15 — Classificação na taxonomia

- **Como:** regra por origem e caminho: código é A1; README, docs e ADR são A2; issue, PR e mensagem de commit são A3; autoria é A5. No upload, o admin escolhe a classe.
- **Aceite:** uma amostra conferida à mão tem a acurácia reportada.

### RF16 — Log e painel de uso

- **Como:** tabela `consultas` desde o primeiro dia. A página Admin › Painel usa os gráficos nativos do Streamlit e lista as perguntas sem resposta.
- **Aceite:** toda resposta gera uma linha em `consultas`, com ativos, classes, versão do perfil, latência e tokens.

### RF17 — Feedback

- **Como:** `st.feedback` em cada resposta, com comentário opcional.
- **Aceite:** o voto fica gravado e ligado à consulta.

### RF18 — Filtro de segredos

- **Como:** varredura por padrões de credencial na camada prata, com o trecho mascarado antes do embedding.
- **Aceite:** um token de teste plantado num repositório não aparece no índice.

### RF19 — Modo avaliação

- **Como:** a rodada congela o índice no SHA de cada repositório, fixa uma versão do perfil e pausa a sincronização.
- **Aceite:** o relatório lista os SHAs e a versão, e repetir a rodada reproduz as métricas dentro da dispersão.

## Requisitos não funcionais

São dez, cada um com um jeito objetivo de verificar.

| ID | Requisito | Como verificar |
| --- | --- | --- |
| RNF01 | Interface e CLIs só chamam casos de uso; SDK externo só nos adaptadores | O import-linter falha o build se a regra quebrar |
| RNF02 | Nenhuma falha silenciosa na ingestão | Toda execução registra status, contagens e erros em `jobs` |
| RNF03 | Reprodutibilidade | Cada consulta e cada rodada registram modelo, versão do perfil e SHAs |
| RNF04 | Privacidade (LGPD) | Log com id pseudônimo, autoria por handle e consentimento se houver bolsistas |
| RNF05 | Credenciais protegidas | Token do GitHub somente leitura; chaves só no `.env` |
| RNF06 | Respostas em português, mesmo com código e issues em inglês | Regra no prompt, conferida nas respostas do golden |
| RNF07 | Roda localmente via Docker Compose | Sobe numa máquina limpa com um comando |
| RNF08 | Python 3.13 e Streamlit 1.59 ou superior, fixados no lock | Na primeira entrega, todas as bibliotecas críticas importam |
| RNF09 | Latência medida por consulta | Meta definida depois da fatia vertical, medida em `consultas` |
| RNF10 | Com bolsistas, hospedagem com HTTPS | O login com Google funciona no endereço público, que exige HTTPS |

## Fora do escopo e bônus

O que fica fora tem motivo registrado, para virar delimitação no texto e não omissão.

- **Livros e base técnica externa (RF05):** não são memória organizacional, competem com issues e PRs na recuperação e levantam questão de direito autoral.
- **Ingestão por webhook a cada commit:** exige endpoint público; a sincronização agendada cobre o pedido (RF03).
- **Comparação de embeddings e de estratégias de chunking:** responde outra pergunta de pesquisa e dobraria a indexação.
- **tept e infraestrutura AWS:** removidos; a entrega é local, via Docker Compose.

Bônus, só se o núcleo fechar no prazo:

- **Busca híbrida (BM25 com vetorial):** entra se o núcleo fechar até 25/10; usa o FTS5 no mesmo SQLite, sem refazer os embeddings.
- **Exposição via MCP:** cenário futuro opcional, que vira só mais uma entrada do núcleo.

## Decisões pendentes

Dez decisões seguem abertas: nove são suas e uma depende do Fábio.

- [ ] **Escolhas assumidas:** confirmar as seis marcadas como "Assumido, confirmar" na tabela de tecnologias.
- [ ] **Gerador:** escolher a versão do Gemini Flash e congelá-la.
- [ ] **Juiz do RAGAS:** escolher o modelo, diferente do gerador.
- [ ] **RF08:** confirmar a leitura "tipos de pergunta da taxonomia".
- [ ] **RF05:** confirmar que os livros saem do escopo.
- [ ] **RF04:** upload só de documentação deliberada (A2) ou também de atas e planos (A4)? A recomendação é só A2.
- [ ] **Repositórios privados:** ingerir só o que todos os membros já veem, em vez de construir permissão por projeto.
- [ ] **Nome das classes da taxonomia:** A1–A5 colide com os CBBs A1–A3; decidir antes da primeira indexação.
- [ ] **Golden:** trocar "50 perguntas em 3 repositórios" por "50 perguntas em 3 projetos".
- [ ] **Com o Fábio:** a avaliação com bolsistas entra e é dispensada de CEP? Isso define o RF11 e o RNF10.

## Fontes

- [Streamlit 1.59: notas da versão, com mermaid no markdown e `st.mermaid_chart`](https://github.com/streamlit/docs/pull/1498)
- [Python 3.15.0rc3: versão final remarcada para 9 de outubro de 2026](https://www.python.org/downloads/release/python-3150rc3/)
- [ChromaDB: falha de import no Python 3.14 (issue 5996)](https://github.com/chroma-core/chroma/issues/5996)
- [Gemini Embedding 2: ainda em preview na Gemini API](https://ai.google.dev/gemini-api/docs/models/gemini-embedding-2-preview)
- [Alistair Cockburn: artigo original da arquitetura hexagonal, 2005](https://alistaircockburn.com/Articles/Hexagonal-Architecture)
- [arc42: padrão Hexagonal Architecture](https://patterns.arc42.org/patterns/hexagonal/)
- [Modelo C4: site oficial de Simon Brown](https://c4model.com/)
