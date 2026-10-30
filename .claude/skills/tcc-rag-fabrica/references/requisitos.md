# Requisitos

Consolidado em 14/10/2026 a partir da especificação do artefato. São 19 requisitos funcionais (11 levantados por Gabriel e 8 acrescentados na análise) e 10 não funcionais. Cada critério de aceite vira o "pronto quando" da spec da entrega.

Prioridade (MoSCoW): **Must** = sem ele não há avaliação; **Should** = entra se os Must fecharem no prazo; **Could** = só com folga; **Won't** = fora do TCC.

## Sumário

- Visão geral
- Detalhe de RF01 a RF19
- Não funcionais

## Visão geral

| ID | Requisito | Origem | Prioridade | CBB |
|---|---|---|---|---|
| RF01 | O admin cria projetos e associa repositórios a eles | Gabriel | Must | B3, C1 |
| RF02 | O admin vê o estado dos repositórios e dispara sincronizar, reindexar, pausar e remover | Gabriel | Must | C1, C2 |
| RF03 | O sistema sincroniza por agenda e sob demanda, reprocessando só o que mudou | Gabriel, reformulado | Should | C1 |
| RF04 | O admin envia documentos técnicos e os vincula a projetos | Gabriel | Should | C1, C2 |
| RF05 | Base técnica externa, com livros em PDF | Gabriel | Won't | Nenhum |
| RF06 | O usuário conversa com histórico salvo, num escopo de projeto e repositórios | Gabriel | Must | B2 |
| RF07 | As respostas saem em markdown, com mermaid quando cabe | Gabriel | Could | B2 |
| RF08 | O sistema responde aos tipos de pergunta da taxonomia | Gabriel, a confirmar | Pendente | B2 |
| RF09 | O admin ajusta o modelo em perfis versionados; a chave fica no `.env` | Gabriel, reformulado | Should | Suporte |
| RF10 | O admin escreve a política de resposta; as regras fixas ficam no código | Gabriel, reformulado | Should | Suporte |
| RF11 | Login pelo Google e dois papéis, admin e usuário | Gabriel, reformulado | Must (decisão de 2026-10-20: o sistema terá mais de um usuário) | Suporte |
| RF12 | Toda resposta cita as fontes com link | Análise | Must | B2 |
| RF13 | A resposta mostra a autoria e o sistema responde "quem sabe sobre X" | Análise | Must | B4 |
| RF14 | Sem evidência, o sistema se abstém | Análise | Must | B2 |
| RF15 | Todo ativo é classificado na taxonomia | Análise | Must | C2 |
| RF16 | Toda consulta é registrada, com painel de uso | Análise | Must | C4 |
| RF17 | O usuário avalia cada resposta | Análise | Should | C4 |
| RF18 | Segredos são filtrados na ingestão | Análise | Must | Suporte |
| RF19 | A avaliação roda com índice e perfil congelados | Análise | Must | Avaliação |

Dez são Must, quase todos no caminho de ingestão, resposta e avaliação.

## Detalhe

### RF01 — Projetos com repositórios

- **Como:** página Admin › Projetos, com as tabelas `projetos` e `repositorios`. O admin escolhe os repositórios a partir do inventário da organização feito no levantamento. O projeto agrupa repositórios, o que é comum quando backend e frontend ficam separados.
- **Aceite:** um projeto com dois repositórios aparece no seletor de escopo do chat.

### RF02 — Gestão dos repositórios

- **Como:** página Admin › Repositórios com último SHA ingerido, data, contagem por classe e erros da última execução. Cada ação (sincronizar, reindexar do zero, pausar, remover) grava um pedido em `jobs`, e o worker executa. É a face visível do C1.
- **Aceite:** "reindexar" termina com o job concluído e a contagem por classe atualizada, sem travar a interface.

### RF03 — Sincronização incremental

- **Como:** o worker compara os chunks montados com os da collection (id e texto), embedda só o que mudou e busca issues e PRs por `updated_at`. Arquivo removido ou renomeado apaga seus chunks. Durante a avaliação, a sincronização fica pausada (RF19). Ingestão por webhook a cada commit é trabalho futuro: exigiria endpoint público.
- **Aceite:** um commit que altera um arquivo reindexa só os chunks desse arquivo.
- **Para a tese:** a captura automatizada tende a pesar a favor do C1 nos níveis mais altos de maturidade; confira na descrição dos níveis da revisão do IT-CMF adotada antes de afirmar isso no texto.

### RF04 — Documentação técnica dos projetos

- **Como:** `st.file_uploader` na página do projeto, aceitando PDF com camada de texto, DOCX e Markdown (PDF escaneado fica fora). O original vai para o disco e o texto vira ativo A2, guardado uma vez e vinculado a vários projetos. Na busca, a collection de documentos é filtrada pelos vinculados ao projeto da conversa.
- **Aceite:** uma pergunta no escopo do projeto cita o documento enviado.
- **Pendente:** aceitar só documentação deliberada (A2) ou também atas e planos (A4). A recomendação é só A2.

### RF05 — Base técnica externa

- **Fora do escopo.** Livro de terceiros não é memória organizacional e não cabe na taxonomia nem em CBB; o conhecimento geral o LLM já tem. Os livros competiriam com issues e PRs na recuperação, borrando a ablação do A3, e servir trechos de livros levanta questão de direito autoral. Se um dia entrar: collection separada, desligada por padrão e fora de todas as configurações de avaliação.

### RF06 — Chat conversacional

- **Como:** `st.chat_message` e `st.chat_input`, com as conversas do usuário na barra lateral. Cada conversa tem escopo fixo (um projeto, um ou mais de seus repositórios e os documentos do projeto); trocar o escopo abre conversa nova, e projetos diferentes nunca entram juntos. A busca junta as collections do escopo com limite por repositório. Cada mensagem fica ligada à consulta registrada no log.
- **Aceite:** uma pergunta de acompanhamento, como "e no frontend?", é respondida com o contexto da anterior.

### RF07 — Markdown com mermaid

- **Como:** o modelo decide quando um diagrama ajuda, por uma regra fixa nas `INSTRUCOES`, sem gatilho por termos (a SPEC-038 removeu o `pede_diagrama` e o `TERMOS_DIAGRAMA` da SPEC-019). O mapa do repositório (A1, ramo padrão) vai para o contexto e situa a estrutura; com um ramo nomeado que não é o padrão, o mapa sai, para o diagrama não misturar ramos (SPEC-044). O domínio confere o diagrama (`dominio/diagramas.py`): o válido aparece com `st.mermaid_chart`, e o inválido como código, porque o Streamlit 1.66 mostra só "Mermaid diagram error". Um `[n]` dentro do diagrama não é citação (RF12) (SPEC-019).
- **Aceite:** uma pergunta sobre um fluxo exibe o diagrama renderizado.

### RF08 — Tipos de pergunta

- **Como:** requisito de qualidade, sem tela própria. As categorias do golden cobrem onde está (A1), como fazer (A2), por que foi assim (A3) e quem trabalhou (A5).
- **Aceite:** o relatório de avaliação traz as métricas por categoria.
- **Pendente:** Gabriel confirmar essa leitura.

### RF09 — Configuração do modelo

- **Como:** página Admin › Configuração com modelo gerador, temperatura, top-k por collection e limiar de abstenção (e o peso entre busca léxica e vetorial, se a busca híbrida entrar). "Pesos do modelo" não se ajustam por API; ajuste fino está fora do escopo. Cada alteração cria uma versão nova do perfil. A chave fica no `.env`, e a tela só mostra se ela existe. O juiz do RAGAS não aparece nessa tela: ele é congelado na avaliação.
- **Aceite:** mudar a temperatura cria a versão seguinte do perfil, e as consultas depois disso registram essa versão.

### RF10 — Guardrails

- **Como:** um campo de texto no perfil do RF09, anexado às instruções do sistema (tom, escopo, o que não responder), versionado junto. Ficam fixos no código: citar fontes, abster-se sem evidência, não exibir segredos e tratar o contexto recuperado como dado, não como instrução. Esta última reduz, mas não elimina, instrução maliciosa escondida num README ou numa issue; isso vai para as limitações.
- **Aceite:** uma política que proíbe um tema faz o sistema recusar perguntas sobre ele.

### RF11 — Usuários e papéis

- **Como:** `st.login` com Google e a tabela `usuarios` (e-mail, papel, ativo), editada pelo admin. O `st.navigation` mostra as páginas por papel, e o núcleo confere o papel em cada caso de uso de admin. Sem senha própria, convite ou permissão por projeto. O log de uso guarda id pseudônimo, nunca o e-mail.
- **Aceite:** quem não é admin não vê nem executa as páginas de admin.
- **Status:** entra independentemente da avaliação com bolsistas (decisão do Gabriel, 2026-10-20; SPEC-014). O CEP só define a avaliação com bolsistas e o texto do termo de consentimento.

### RF12 — Citação com link

- **Como:** link permanente do GitHub no SHA ingerido, com intervalo de linhas; link da issue ou do PR; nome e página do documento.
- **Aceite:** toda resposta que não é abstenção traz ao menos uma fonte clicável.

### RF13 — Autoria

- **Como:** autores por arquivo derivados do `git log`, exibidos pelo handle do GitHub, nunca pelo e-mail. Perguntas de autoria são respondidas a partir desse registro. É o único ponto do sistema que toca conhecimento tácito: em vez de capturá-lo, aponta quem o detém.
- **Aceite:** as respostas às perguntas de autoria do golden batem com o histórico do git.

### RF14 — Abstenção

- **Como:** abaixo do limiar do perfil, a resposta diz que não encontrou e sugere quem trabalhou na área, quando houver (RF13).
- **Aceite:** as perguntas sobre projeto inexistente recebem abstenção.

### RF15 — Classificação na taxonomia

- **Como:** regra por origem e caminho: código é A1; README, docs e ADR são A2; issue, PR, comentário de revisão e mensagem de commit são A3; autoria é A5. No upload, o admin escolhe a classe. A classe vem do `Enum` único do domínio.
- **Aceite:** uma amostra conferida à mão tem a acurácia reportada.

### RF16 — Log e painel de uso

- **Como:** tabela `consultas` desde o primeiro dia, com pergunta, escopo, ativos e classes recuperados, versão do perfil, latência e tokens. A página Admin › Painel (parte Should do requisito) usa os gráficos nativos do Streamlit e lista as perguntas sem resposta, que são lacunas de documentação da Fábrica e alimentam o objetivo específico 6.
- **Aceite:** toda resposta gera uma linha em `consultas` com esses campos.

### RF17 — Feedback

- **Como:** `st.feedback` em cada resposta, com comentário opcional. Se a avaliação com bolsistas entrar, vira dado de utilidade percebida.
- **Aceite:** o voto fica gravado e ligado à consulta.

### RF18 — Filtro de segredos

- **Como:** varredura por padrões conhecidos de credencial na camada prata, com o trecho mascarado antes do embedding. É comum repositório de aluno ter `.env`, chave ou senha commitados, e o RAG os exibiria numa resposta.
- **Aceite:** um token de teste plantado num repositório não aparece no índice.

### RF19 — Modo avaliação

- **Como:** a rodada congela o índice no SHA de cada repositório, fixa uma versão do perfil e pausa a sincronização. O relatório registra os SHAs e a versão.
- **Aceite:** o relatório lista os SHAs e a versão, e repetir a rodada reproduz as métricas dentro da dispersão.

## Não funcionais

| ID | Requisito | Como verificar |
|---|---|---|
| RNF01 | Interface e CLIs só chamam casos de uso; SDK externo só nos adaptadores | O import-linter falha o build se a regra quebrar |
| RNF02 | Nenhuma falha silenciosa na ingestão | Toda execução registra status, contagens e erros em `jobs` |
| RNF03 | Reprodutibilidade | Cada consulta e cada rodada registram modelo, versão do perfil e SHAs |
| RNF04 | Privacidade (LGPD) | Log com id pseudônimo, autoria por handle e consentimento se houver bolsistas |
| RNF05 | Credenciais protegidas | Token do GitHub somente leitura; chaves só no `.env` |
| RNF06 | Respostas em português, mesmo com código e issues em inglês | Regra no prompt, conferida nas respostas do golden |
| RNF07 | Roda localmente via Docker Compose | Sobe numa máquina limpa com um comando |
| RNF08 | Python 3.13 e Streamlit 1.59 ou superior, fixados no lock | Na primeira entrega, todas as bibliotecas críticas importam |
| RNF09 | Latência medida por consulta | Meta definida depois da fatia vertical, medida em `consultas` |
| RNF10 | Com bolsistas, hospedagem com HTTPS | O login com Google funciona no endereço público |
