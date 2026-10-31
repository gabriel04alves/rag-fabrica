# Glossário

| Termo | Significado |
| --- | --- |
| Abstenção | Resposta que diz não ter encontrado evidência: pelo limiar, quando nenhum trecho fica abaixo do limiar do perfil, ou pelo modelo, quando os trechos não respondem e ele emite o marcador, ou pela política, quando a pergunta é sobre um tema que a política proíbe (RF14, SPEC-017) |
| Ativo | Unidade de conhecimento ingerida: arquivo de código, documento, issue, PR, mensagem de commit |
| A1 | Classe da taxonomia: código ("onde está"); no código, `CODIGO` (ADR-0015) |
| A2 | Classe da taxonomia: documentação deliberada — README, docs, ADR, documentos enviados ("como fazer"); no código, `DOCUMENTACAO` (ADR-0015) |
| A3 | Classe da taxonomia: issue, PR e mensagem de commit ("por que foi assim"); no código, `RACIOCINIO` (ADR-0015) |
| A4 | Classe da taxonomia: atas e planos, só pelo upload do admin (ADR-0022); no código, `REUNIOES` (ADR-0015) |
| A5 | Classe da taxonomia: autoria ("quem trabalhou"); no código, `AUTORIA` (ADR-0015) |
| Camada bruta | Dados como vieram do GitHub, em disco: clones e JSON de issues e PRs |
| Camada prata | Texto extraído e tratado pelo worker, com segredos mascarados, antes do embedding |
| CBB | *Capability building block*, bloco de construção de uma capacidade crítica do IT-CMF; cada requisito cita o CBB do KM que atende. Desde 2026-10-31, os documentos vivos e o código usam os códigos do KM; os registros históricos (specs finalizadas e abandonadas, `contexto/`, ADRs anteriores ao [ADR-0030](../adr/0030-km-no-lugar-da-kam.md), migrações aplicadas) usam os da KAM. Que arquivo fala qual: `.claude/skills/tcc-rag-fabrica/references/km-itcmf.md`, seção 5; a tradução e o reflexo da troca: `references/kam-e-km.md` da mesma skill |
| CBB, códigos da KAM | Os do histórico do repositório, até 2026-10-31: B2 métodos habilitadores (chat, citação, abstenção), B3 repositório de ativos, B4 registro de especialistas (autoria), C1 identificação e captura, C2 perfilamento e classificação, C4 analytics de uso (log, painel, votos), todos implementados; A1 estratégia, A2 papéis e competências, A3 medição de impacto de valor, diagnosticados; B1 cultura e C3 gestão do armazenamento, fora. "Suporte" marca requisito da plataforma, sem CBB |
| CBB, códigos do KM | O referencial do TCC e do repositório (ADR-0030, Proposto; adotado nos documentos em 2026-10-31): A1 cultura (fora), A2 relacionamentos (era B4), A3 desenvolvimento de habilidades (era A2, diagnóstico), A4 ferramentas e tecnologias (era C3 e Suporte), B1 estratégia (era A1, diagnóstico), B2 descoberta e captura (era C1), B3 organização, classificação e acesso (era B3 e C2), B4 análise do conhecimento (era C4), B5 compartilhamento (era B2), B6 governança (era A3, diagnóstico). Escreva sempre o sistema junto do código, "KM B5", ou o cabeçalho "CBB (KM)" na tabela; o histórico se cita como "KAM C4 (KM B4)". Um A1–A5 sozinho é classe da taxonomia |
| IT-CMF | IT Capability Maturity Framework, do Innovation Value Institute: capacidades críticas de TI, cada uma com CBBs e níveis de maturidade de 1 a 5 |
| KAM | Knowledge Asset Management, a capacidade do IT-CMF (livro de 2016) usada no enquadramento de agosto de 2026; substituída pelo KM na revisão 18.04 |
| KM | Knowledge Management, a capacidade do IT-CMF que substituiu a KAM na revisão 18.04 (2018): identificar, capturar, classificar, analisar, compartilhar e explorar conhecimento. É o referencial do TCC desde outubro de 2026 |
| RAG agêntico | O modo multiagente como núcleo do artefato e configuração avaliada (roadmap de 2026-10-30, segundo); o modo simples fica só como queda |
| Collection | Coleção do ChromaDB; há uma por repositório e uma de documentos enviados, filtrada pelo projeto |
| Documento | Arquivo enviado pelo admin (PDF com texto, DOCX ou Markdown), guardado uma vez pelo hash e vinculado a projetos; classe A2 ou A4 (RF04, SPEC-016) |
| Conversa | Sequência de perguntas e respostas de um usuário, salva com escopo fixo; trocar o escopo abre outra (RF06) |
| Entrega | Unidade de trabalho do roadmap: uma spec, uma branch e um PR |
| Escopo | Projeto, repositórios e documentos de uma conversa; fixo durante a conversa |
| Fatia vertical | Primeira entrega que atravessa todas as camadas, de ingestão a resposta |
| Modo desenvolvedor | Interruptor do admin em Configurações, para a sessão: o chat ganha à direita o depurador, que mostra cada passo da pergunta (buscas, agentes, entradas e saídas brutas, veredito) enquanto ela é respondida; o rastro fica só na sessão (SPEC-039) |
| Modo local | `RAG_LOGIN=local`: o app sobe sem login, e todo acesso entra como o admin local (`admin-local`); só para a própria máquina, com aviso na tela (SPEC-014) |
| Versão do documento | Cada arquivo enviado para o mesmo documento; a atual é a indexada, e as anteriores ficam em `documentos_versoes` para reproduzir consultas antigas (SPEC-016) |
| Parte | Pedaço do documento enviado que a citação mostra: a página do PDF ou a seção (título mais próximo) do DOCX e do Markdown (SPEC-016) |
| Pergunta reescrita | A pergunta de acompanhamento reescrita como autônoma pelo LLM, com o histórico, para a busca (RF06) |
| Feedback | Voto de polegar (0 ou 1) e comentário opcional do usuário numa resposta do chat, um por consulta, na tabela `feedback` (RF17, SPEC-018) |
| Golden | Conjunto de perguntas com resposta esperada usado na avaliação |
| Handle | Login do GitHub com arroba, como `@ana`: a única forma em que a autoria aparece. Quem fez commit com e-mail sem conta aparece como "autor sem conta no GitHub" (RF13, RNF04) |
| Job | Pedido gravado na tabela `jobs` pela interface e executado pelo worker |
| Linha do tempo | Ativo A3 gerado por regras na ingestão: por mês com atividade, a contagem de commits, os PRs integrados e as issues abertas e fechadas de um repositório, em períodos que cabem num chunk; serve às perguntas de histórico (SPEC-025) |
| Marco | Data do cronograma que agrupa entregas do roadmap e costuma fechar com uma release (por exemplo, o núcleo em 2026-10-25) |
| Perfil | Configuração versionada do modelo: gerador, temperatura, top-k, limiar e política (RF09, RF10) |
| POC | Prova de conceito anterior a este artefato |
| Release | PR da `dev` para a `main` que gera uma versão com tag `vX.Y.Z` |
| Revisão acadêmica | Etapa do `/revisar`: confere a entrega contra a tese (CBB → requisito → funcionalidade → métrica) com o humano |
| Roadmap | Lista ordenada das entregas, na tabela de `docs/specs/README.md` |
| SDD | Desenvolvimento guiado por specs (spec-driven development) |
| Modo multiagente | Estratégia do `responder` ligada por `MODO_MULTIAGENTE=on`: orquestrador, especialistas por classe, compositor e verificador, com teto de 9 chamadas ao LLM; é o núcleo do artefato (ver RAG agêntico), e o modo simples, de uma busca e uma chamada, é a queda (SPEC-039, ADR-0025) |
| Orquestrador | Papel do modo multiagente que lê a pergunta como dado e devolve o plano em JSON: agentes, subperguntas, `mapa`, `historico` e `risco`, sem repositório (SPEC-039) |
| Agente especializado | Especialista do modo multiagente que busca só numa classe (código e mapa, documentação, porquê com a linha do tempo, autoria) e devolve a sua parte com citação (SPEC-039) |
| Compositor | Papel do modo multiagente que junta as partes numa resposta didática, com a origem de cada afirmação marcada (SPEC-039, ADR-0026) |
| Verificador | Papel do modo multiagente que confere a resposta contra os trechos citados e pode acionar, uma vez, o especialista de uma classe para revalidar (SPEC-039) |
| Esforço | Nível leve, médio ou forte de cada papel do modo multiagente; a composição o liga a `provedor:modelo` por `RAG_MODELO_LEVE`, `MEDIO` e `FORTE` (ADR-0025) |
| Ferramenta de leitura | Leitura determinística do índice escolhida no plano e executada uma vez pelo núcleo: busca por classe, mapa e linha do tempo; o modelo não chama ferramenta (ADR-0025) |
| Atribuição de origem | Regra do modo multiagente: cada afirmação diz de onde veio, `[n]` do material da Fábrica e `[geral]` do conhecimento do modelo (ADR-0026) |
| Conhecimento geral | O que vem do treinamento do modelo, fora dos repositórios; marcado com `[geral]`, aparece como selo e nunca vale para afirmação sobre o projeto (ADR-0026) |
| Etapa | Uma chamada ao LLM numa pergunta, registrada em `consultas_etapas` com papel, esforço, modelo, situação, tokens e latência (SPEC-039) |
| Política de resposta | Texto do admin, versionado com o perfil e anexado às instruções de quem escreve a resposta final, depois das regras fixas, que prevalecem sobre ele; a pergunta sobre um tema proibido recebe o marcador `FORA_DA_POLITICA` e vira abstenção com origem `politica` (RF10, SPEC-017) |
| Diferença do índice | O que a sincronização faz na collection: compara os chunks montados com os gravados pelo `Chunk.id` (caminho, blob e linhas) e pelo texto; só o id novo e o texto mudado vão ao embedding, o metadado mudado é regravado e o id que sumiu é apagado. O `sha` do chunk não conta como mudança, mas é regravado sem embedding (RF03, SPEC-015) |
| Marca da coleta | O maior `updatedAt` das issues e dos PRs no bruto, de onde a coleta incremental pede só o que mudou desde então (SPEC-015) |
