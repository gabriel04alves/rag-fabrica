# Glossário

| Termo | Significado |
| --- | --- |
| Abstenção | Resposta registrada sem evidência suficiente ou recusa pela política, com a origem gravada; não é falha técnica. Pelo limiar, quando nenhum trecho fica abaixo do limiar do perfil; pelo modelo, quando os trechos não respondem e ele emite o marcador; pela política, quando a pergunta é sobre um tema que a política proíbe (RF14, SPEC-017) |
| Ativo | Unidade de origem do conhecimento ingerido: arquivo, discussão (issue, PR), commit, autoria, parte de documento. Não é sinônimo de chunk; o recall da avaliação conta ativos |
| Chunk | Janela textual indexada no Chroma, recortada de um ativo. Não é sinônimo de ativo nem de arquivo |
| Classe de ativo | Categoria da taxonomia do TCC (o constructo da DSR), pelo tipo de pergunta que o ativo ajuda a responder; a regra operacional é a origem e o caminho. No texto do TCC, pelo nome (Código, Documentação, Decisão, Processo, Autoria); nos documentos técnicos, "classe A3 (Decisão)"; nunca chamar classe de CBB ([guia de conceitos](conceitos.md), seção 3) |
| A1 | Classe Código: código, artefatos executáveis e o mapa do repositório ("onde está, como funciona"); no código, `CODIGO` (ADR-0015) |
| A2 | Classe Documentação: README, docs, ADR, documentos enviados como documentação ("como fazer"); no código, `DOCUMENTACAO` (ADR-0015) |
| A3 | Classe Decisão: issues, PRs, mensagens de commit e a linha do tempo ("por que foi assim"); no código, `RACIOCINIO` (ADR-0015) |
| A4 | Classe Processo: atas e planos, só pelo upload do admin (ADR-0022); no código, `REUNIOES` (ADR-0015). O critério (canal e escolha do admin) difere das outras classes, e o golden não tem categoria para ela: decisão aberta ([guia](conceitos.md), seção 3.3) |
| A5 | Classe Autoria: proveniência humana pelo handle do GitHub ("quem trabalhou nisso"); no código, `AUTORIA` (ADR-0015). Não é conhecimento capturado: aponta para o conhecimento tácito, que continua com as pessoas |
| Camada bruta | Dados como vieram do GitHub, em disco: clones e JSON de issues e PRs |
| Camada prata | Texto extraído e tratado pelo worker, com segredos mascarados, antes do embedding |
| CBB | *Capability building block*, bloco de uma capacidade crítica do IT-CMF, avaliado por níveis de maturidade de 1 a 5; não é funcionalidade de software. O artefato instrumenta, apoia ou dá insumo a um CBB, nunca o implementa ([guia](conceitos.md), seção 2.3). Desde 2026-10-31, os documentos vivos e o código usam os códigos do KM; os registros históricos (specs finalizadas e abandonadas, `contexto/`, ADRs anteriores ao [ADR-0030](../adr/0030-km-no-lugar-da-kam.md), migrações aplicadas) usam os da KAM. Que arquivo fala qual: `.claude/skills/tcc-rag-fabrica/references/km-itcmf.md`, seção 5 |
| CBB, códigos da KAM | Os do histórico do repositório, até 2026-10-31 (rev. 16, 11 CBBs): A1 estratégia, A2 papéis e competências, A3 medição do impacto de valor; B1 cultura, B2 métodos habilitadores (ferramentas e técnicas), B3 repositório de ativos, B4 registro de especialistas; C1 identificação e captura, C2 perfilamento e classificação, C3 gestão do armazenamento, C4 analytics de uso. O recorte de agosto ("B2, B3, B4, C1, C2 e C4 implementados") é registro histórico; não o reproduza. "Suporte" marcava requisito da plataforma |
| CBB, códigos do KM | O referencial do TCC (rev. 18.x, 10 CBBs; ADR-0030, Proposto): A1 cultura (fora), A2 relacionamentos (apoia), A3 desenvolvimento de habilidades (diagnóstico), A4 ferramentas e tecnologias (instrumenta: o artefato é uma ferramenta de KM), B1 estratégia, revisão e metas (diagnóstico, recebe insumo), B2 descoberta e captura (instrumenta), B3 organização, classificação e acesso (instrumenta, inclusive a permissão por projeto), B4 análise do conhecimento (instrumenta, provisório), B5 compartilhamento (instrumenta), B6 governança (insumo, provisório). A correspondência com a KAM compara definições e não é 1:1 ([guia](conceitos.md), seção 2.2). Escreva sempre o sistema junto do código, "KM B5", ou o cabeçalho "CBB (KM)" na tabela; o histórico se cita como "KAM C2 (KM B3)". Um A1–A5 sozinho é classe da taxonomia |
| Capacidade crítica | Uma das capacidades do IT-CMF, como o KM; não é "módulo" nem "processo" |
| Instrumentar (um CBB) | O artefato oferece meio técnico para práticas descritas no CBB. Use no lugar de "implementar o CBB" |
| IT-CMF | IT Capability Maturity Framework, do Innovation Value Institute: capacidades críticas de TI, cada uma com CBBs e níveis de maturidade de 1 a 5 |
| KAM | Knowledge Asset Management, a capacidade do IT-CMF (rev. 16, livro de 2016) usada no enquadramento de agosto de 2026; descontinuada pelo IVI na revisão 18.04 e substituída pelo KM. Em texto novo, só ao explicar a troca |
| KM | Knowledge Management, a capacidade do IT-CMF que substituiu a KAM na revisão 18.04 (2018): identificar, capturar, classificar, analisar, compartilhar e explorar conhecimento. É o referencial do TCC desde outubro de 2026 |
| RAG agêntico | O artefato avaliado: o modo multiagente (`MODO_MULTIAGENTE=on`, padrão), um pipeline planejado com ferramentas de leitura executadas pelo núcleo. Não é agente autônomo, não escolhe escopo nem repositório e não modifica o acervo |
| Modo simples | Uma busca e uma chamada de resposta: a queda do RAG agêntico e configuração alternativa, nunca linha de base nem condição de avaliação |
| Base | Condição da avaliação: LLM sem recuperação. É piso de referência (o que um LLM genérico não sabe sobre a Fábrica), não o concorrente a superar |
| Agêntico sem A3 | Condição da avaliação: ablação da classe Decisão e do seu caminho (conteúdo, especialista do porquê, linha do tempo, revalidação); o resultado central, com os dois fatores confundidos |
| Cruzado | Condição da avaliação: o escopo de outro projeto. Controle negativo de segregação (KM B3) e abstenção, não prova de segurança |
| Collection | Coleção do ChromaDB; há uma por repositório e uma de documentos enviados, filtrada pelo projeto |
| Documento | Arquivo enviado pelo admin (PDF com texto, DOCX ou Markdown), guardado uma vez pelo hash e vinculado a projetos; classe A2 ou A4 (RF04, SPEC-016) |
| Conversa | Sequência de perguntas e respostas de um usuário, salva com escopo fixo; trocar o escopo abre outra (RF06) |
| Conversa compartilhada | Conversa aberta por link interno, só para leitura e como estava ao ser compartilhada; exige login e permissão no projeto, o dono revoga, e quem recebe pode continuá-la numa conversa própria (RF20, ADR-0034) |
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
