# Glossário

| Termo | Significado |
| --- | --- |
| Abstenção | Resposta que diz não ter encontrado evidência: pelo limiar, quando nenhum trecho fica abaixo do limiar do perfil, ou pelo modelo, quando os trechos não respondem e ele emite o marcador (RF14) |
| Ativo | Unidade de conhecimento ingerida: arquivo de código, documento, issue, PR, mensagem de commit |
| A1 | Classe da taxonomia: código ("onde está"); no código, `CODIGO` (ADR-0015) |
| A2 | Classe da taxonomia: documentação deliberada — README, docs, ADR, documentos enviados ("como fazer"); no código, `DOCUMENTACAO` (ADR-0015) |
| A3 | Classe da taxonomia: issue, PR e mensagem de commit ("por que foi assim"); no código, `RACIOCINIO` (ADR-0015) |
| A4 | Classe da taxonomia: atas e planos, só pelo upload do admin (ADR-0022); no código, `REUNIOES` (ADR-0015) |
| A5 | Classe da taxonomia: autoria ("quem trabalhou"); no código, `AUTORIA` (ADR-0015) |
| Camada bruta | Dados como vieram do GitHub, em disco: clones e JSON de issues e PRs |
| Camada prata | Texto extraído e tratado pelo worker, com segredos mascarados, antes do embedding |
| CBB | Código da análise associado a cada requisito (B2, B3, B4, C1, C2, C4). Definição nos Docs de análise, ainda não trazida para cá |
| Collection | Coleção do ChromaDB; há uma por repositório e uma de documentos enviados, filtrada pelo projeto |
| Documento | Arquivo enviado pelo admin (PDF com texto, DOCX ou Markdown), guardado uma vez pelo hash e vinculado a projetos; classe A2 ou A4 (RF04, SPEC-016) |
| Conversa | Sequência de perguntas e respostas de um usuário, salva com escopo fixo; trocar o escopo abre outra (RF06) |
| Entrega | Unidade de trabalho do roadmap: uma spec, uma branch e um PR |
| Escopo | Projeto, repositórios e documentos de uma conversa; fixo durante a conversa |
| Fatia vertical | Primeira entrega que atravessa todas as camadas, de ingestão a resposta |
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
