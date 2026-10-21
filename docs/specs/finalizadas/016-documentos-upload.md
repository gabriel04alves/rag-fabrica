# SPEC-016: Documentos técnicos por upload

- **Status:** Concluída (2026-10-21)
- **Tipo:** feat
- **Requisitos:** RF04, RF12, RF15, RF18, RF02, RF11
- **CBBs:** C1, C2
- **ADRs relacionados:** ADR-0003, ADR-0009, ADR-0015, ADR-0020, ADR-0022
- **Depende de:** SPEC-002, SPEC-007, `pendência: RF04` (fechada em 2026-10-21: A2 e A4, ADR-0022)
- **Marco:** Complementos
- **Branch:** `feat/016-documentos-upload`
- **PR:** [#25](https://github.com/gabriel04alves/rag-fabrica/pull/25)

## Objetivo

O admin envia documentos técnicos (PDF com texto, DOCX e Markdown) na página do projeto e escolhe a classe: documentação (A2) ou atas e planos (A4). O texto vira ativo, guardado uma vez e vinculado a vários projetos, e passa a ser citado nas respostas do escopo, com nome e página ou seção.

## Fora do escopo

- OCR de PDF escaneado: o PDF sem camada de texto é recusado.
- Coleta de atas, backlog e planos de outras ferramentas (Drive, Trello). A classe A4 só entra pelo upload (ADR-0022).
- Livros e base técnica externa (RF05).
- Trocar a classe depois do envio: para mudar a classe, remove-se o documento e envia-se de novo.
- Histórico de versões consultável na interface: a página mostra a versão atual; as anteriores ficam só no registro (`documentos_versoes`).
- Reindexar os documentos quando o embedder ou o chunking mudam (SPEC-023 e SPEC-027).
- Conversa só com documentos, sem repositório: a conversa continua exigindo ao menos um repositório.
- Visualizador de PDF embutido: a página do documento mostra o texto extraído e mascarado.
- Permissão por projeto (SPEC-022): até lá, todo usuário que entra no app abre a página de um documento vinculado a algum projeto, como já acontece com os projetos.

## Pronto quando

- [x] O upload aceita PDF com camada de texto, DOCX e Markdown, até 20 MB, e recusa os demais formatos, o arquivo vazio e o PDF sem texto com mensagem clara em português (teste).
- [x] O original vai para o disco (`bruto/documentos/`), e o texto, mascarado pelo filtro de segredos, vai para a collection de documentos pelo worker, num job (RF02, RF18, teste).
- [x] O admin escolhe a classe no upload, entre A2 e A4; outra classe é recusada no núcleo (RF15, ADR-0022, teste).
- [x] Um documento é guardado uma vez, pelo hash do conteúdo, e pode ser vinculado a vários projetos e desvinculado deles; a busca filtra pelos documentos do projeto da conversa (teste).
- [x] Enviar, vincular, desvincular e reenfileirar conferem o papel de admin no núcleo (RF11, teste).
- [x] A citação de documento mostra o nome e a página (PDF) ou a seção (DOCX e Markdown) e leva à página do documento no app, com o texto mascarado do trecho; só o admin baixa o original (RF12, RF18, teste).
- [x] Uma pergunta no escopo do projeto cita o documento enviado, com nome e página (RF04, RF12; passo manual).
- [x] `uv run lint-imports` passa, com a indexação de documentos fora do alcance da interface e o `pypdf` só nos adaptadores (RNF01, RF02).
- [x] Testes passam.

Critérios das mudanças pedidas pelo humano no `/implementar` de 2026-10-21 (tarefas 12 a 16):

- [x] O admin vincula e desvincula vários documentos de uma vez a um projeto, e envia vários arquivos num envio só (teste).
- [x] O documento pode ter uma descrição opcional, de até 500 caracteres, mascarada e embutida no cabeçalho de cada chunk para apoiar a recuperação; editar a descrição reindexa o documento (RF18, teste).
- [x] A página Admin › Documentos lista todos os documentos, com projetos, classe, versão, situação e erro, e remove um documento por um job do worker: os chunks saem da collection, a linha sai do catálogo, os vínculos se desfazem e os arquivos do disco são apagados (RF02, RF11, teste).
- [x] O admin envia uma versão nova de um documento: o id, o nome, a classe e os vínculos ficam, a versão sobe, o original novo vai para o disco e o worker troca os chunks; a versão vai no metadado dos chunks e no registro da consulta (RNF03, teste).
- [x] Passo manual: enviar dois arquivos de uma vez, enviar a versão nova de um deles e ver a resposta citar o texto novo, e remover o outro.

Mudanças em relação ao rascunho:

- A página só faz sentido no PDF. No DOCX e no Markdown, a citação usa a seção, o título mais próximo acima do trecho. O golden (SPEC-004) referencia o documento pelo nome e pela página ou seção.
- Classe A2 ou A4, pela decisão do humano na pendência do RF04 (ADR-0022).
- Critérios novos: limite de tamanho, desvincular, papel no núcleo, link clicável da citação (RF12 exige fonte clicável) e o original só para o admin (o original não é mascarado).

## Plano

Uma tabela nova de documentos e seus vínculos, uma collection a mais no Chroma, três portas novas e um job novo. A única dependência nova é o `pypdf`.

### Decisões do plano

| Decisão | Motivo |
| --- | --- |
| Uma collection `documentos__<embedder>__<chunking>`, com o `documento_id` no metadado e a busca filtrada pelos documentos do projeto | A skill já prevê a collection de documentos (ADR-0003 fala de repositórios). Ela é pequena, então o filtro por metadado não pesa. O mesmo documento em vários projetos fica uma vez no índice. |
| O app grava o original em `bruto/documentos/<hash>.<ext>`; o worker extrai, mascara, embedda e grava no Chroma | Os bytes do upload só existem no processo do app, e os parâmetros de `jobs` só levam nomes (RNF05). É o primeiro caso de o app escrever na camada bruta. O Chroma continua só com o worker. `visao-geral.md` passa a mostrar a seta. |
| Extração no worker, não no upload | Ler um PDF é trabalho de duração variável e lida com arquivo não confiável. O app só confere o formato pela extensão e pela assinatura (`%PDF-`, ZIP com `word/document.xml`, UTF-8). O PDF sem texto vira erro do job, com a mensagem na página. |
| `pypdf` para o PDF; DOCX com `zipfile` e `xml.etree` da biblioteca padrão | O `pypdf` é Python puro, licença BSD, sem dependência nativa, e lê o texto por página. O PyMuPDF é AGPL; o `pdfplumber` traz o `pdfminer`. O DOCX é ZIP com XML: ler parágrafos e títulos não justifica o `python-docx`. Não muda a arquitetura: fica num adaptador. |
| O `st.file_uploader` não restringe o `type`; o núcleo recusa | A recusa do Streamlit sai em inglês. A do núcleo sai em português e tem teste. A ajuda do campo lista os formatos aceitos. |
| Citação com link relativo `documento?id=N&parte=P` para uma página oculta do app | Documento enviado não tem URL no GitHub, e o RF12 pede fonte clicável. A página mostra o texto extraído e mascarado da parte (RF18). O original, sem máscara, só o admin baixa. |
| Os documentos contam como uma origem a mais no limite por repositório da junção (`ceil(k/2)`) | Mantém a regra de que nenhuma origem domina o top-k (SPEC-007), sem deixar vários documentos ocuparem o contexto inteiro. |

### Partes

| Parte | Módulo | Serve a |
| --- | --- | --- |
| Domínio: `FormatoDocumento` (pdf, docx, markdown), `Documento` (id, nome, formato, classe, hash, tamanho, enviado em, projetos, e a indexação: collection, partes, chunks, indexado em), `Parte` (número, rótulo, página ou título, texto), `CLASSES_DE_DOCUMENTO = (DOCUMENTACAO, REUNIOES)` e as recusas `FormatoRecusado` e `DocumentoSemTexto`. `TipoFonte.DOCUMENTO` e `TipoJob.DOCUMENTO`. `Chunk` e `Fonte` ganham `documento_id`, `documento` (nome), `parte` e `rotulo_parte`, com `repositorio` opcional, e a propriedade `origem` (nome do repositório ou "documentos"). `Fonte.rotulo()` dá "Manual.pdf, p. 5" ou "Guia.md, seção Instalação"; `permalink()` dá `documento?id=N&parte=P`. | `dominio/documentos.py`, `dominio/modelos.py`, `dominio/jobs.py` | RF04, RF12, RF15 |
| Portas: `Documentos` (registrar, obter, por hash, listar por projeto, vincular, desvincular, registrar a indexação), `ArmazemDocumentos` (guardar e ler o original, guardar e ler as partes mascaradas) e `Extrator` (partes de um formato). `IndiceVetorial.gravar_documento(colecao, documento_id, chunks, vetores)`, que troca só os chunks daquele documento, e `buscar(..., documentos=None)` com o filtro. `Fila.ultimos_por_documento()`. Fakes em `tests/fakes.py`. | `portas/__init__.py` | RF04, RF02 |
| SQLite: migração `013_documentos.sql` com `documentos` (hash único, classe com `CHECK` em `documentacao` e `reunioes`) e `documentos_projetos` (cascata ao remover projeto ou documento). `DocumentosSqlite`. `FilaSqlite.ultimos_por_documento`. `consultas.ativos` e as fontes de `mensagens` passam a gravar e ler fontes de documento; as linhas antigas continuam legíveis. | `adaptadores/sqlite/` | RF04, RF16, RNF03 |
| Extrator: PDF página a página com `pypdf`; DOCX por seção, com os títulos pelo estilo (`Heading`, `Título` ou nível de estrutura); Markdown por título ATX. Limite do XML descompactado do DOCX, contra ZIP bomba. Armazém em disco, com o original pelo hash e as partes num `<hash>.partes.json`. | `adaptadores/documentos.py` | RF04, RF18 |
| Chroma: `gravar_documento` (apaga por `documento_id` e acrescenta) e o filtro `{"documento_id": {"$in": [...]}}` na busca. O HNSW é o mesmo das outras collections. | `adaptadores/chroma.py` | RF04, B3 |
| Casos de uso do app: `EnviarDocumento` (admin; confere classe, tamanho e formato; calcula o hash; se o documento já existe, só vincula; senão guarda o original, registra, vincula e enfileira o job), `VincularDocumento`, `DesvincularDocumento`, `ListarDocumentos` (com o último job de cada um), `ReindexarDocumento` (admin; reenfileira depois de um erro), `AbrirDocumento` (quem entrou no app; o documento e as partes mascaradas) e `BaixarOriginal` (só admin). | `aplicacao/documentos.py` | RF04, RF11, RF15, RF18 |
| Caso de uso do worker: `IndexarDocumento` lê o original, extrai, recusa o documento sem texto, mascara cada parte e conta os segredos, grava as partes mascaradas, faz os chunks com a janela padrão e o cabeçalho "nome · página", embedda em lotes e grava na collection de documentos. O resultado vai para `jobs`: partes, chunks, segredos mascarados, collection, textos embeddados e o HNSW. `ExecutarProximoJob` ganha o tipo `documento`. | `aplicacao/indexacao_documentos.py`, `aplicacao/execucao.py` | RF02, RF04, RF18, RNF02 |
| `responder` e `Perguntar`: o `Perguntar` junta ao escopo os documentos indexados do projeto da conversa, lidos a cada pergunta. O `responder` recebe `documentos=()` (a avaliação passa os mesmos), confere o embedder da collection de documentos, busca nela com o filtro e junta os trechos por `origem`. O prompt mostra a origem "documento Manual.pdf · p. 5". As regras fixas do prompt não mudam. | `aplicacao/responder.py`, `aplicacao/conversas.py`, `aplicacao/prompt.py` | RF04, RF06, RF12, RF19 |
| Composição: liga o extrator, o armazém e `DocumentosSqlite` no app e no worker. | `composicao.py` | RNF01 |
| Interface: em Admin › Projetos, cada projeto ganha um expander "Documentos" com a lista (nome, classe, formato, partes, chunks, status e erro), o envio (arquivo e classe: "Documentação (A2)" ou "Atas e planos (A4)"), o vínculo de um documento já enviado, desvincular e "Tentar de novo". Página oculta `documento` (`st.Page(..., visibility="hidden")`): nome, classe e o texto da parte citada, com `st.text`, sem renderizar markdown do documento; o botão de baixar o original só para o admin. No chat, a fonte usa a `origem`. | `app/app_pages/projetos.py`, `app/app_pages/documento.py`, `app/app_pages/chat.py`, `app/main.py` | RF04, RF12 |
| Documentação: `visao-geral.md` (contêineres, tabelas, collection e fluxo da pergunta), RF04, RF12 e RF15 em `docs/requisitos/funcionais.md`, glossário (documento, parte) e o passo manual em `docs/testes-manuais/016-documentos-upload.md`. | docs | — |

**Contratos do import-linter:** `rag_fabrica.aplicacao.indexacao_documentos` entra na lista do contrato "A interface não executa trabalho do worker (RF02)". O `pypdf` entra nos módulos proibidos do núcleo e da interface. Os outros contratos não mudam.

**Métrica da avaliação:** o RF04 amplia a captura (C1) e a classificação (C2) a uma fonte fora do GitHub. Nas métricas descritivas da SPEC-012, os documentos entram na contagem de ativos por classe. No Recall@k e no MRR, a referência de documento é o nome e a página ou seção (`avaliacao.md` da skill). Nenhuma configuração da avaliação muda; se houver documentos vinculados aos projetos avaliados, eles entram no índice congelado, e o relatório declara as classes presentes (pendência "Classes presentes em cada configuração").

### Como cada critério será verificado

| Critério | Verificação |
| --- | --- |
| Formatos e recusas | Testes do `EnviarDocumento`: PDF, DOCX e Markdown aceitos; `.txt`, `.pdf` com outro conteúdo, vazio e acima de 20 MB recusados com a mensagem. Teste do extrator e do `IndexarDocumento`: PDF sem texto termina o job em erro com "PDF sem camada de texto". |
| Original no disco, texto mascarado pelo worker | Teste do `EnviarDocumento` (original no armazém falso, job na fila, nada no índice) e do `IndexarDocumento` com um segredo plantado: o texto embeddado, as partes gravadas e os chunks saem com `[segredo removido]`, e a contagem vai para o resultado. Teste de que só `indexacao_documentos` chama `gravar_documento`, além do `lint-imports`. |
| Classe A2 ou A4 | Teste do caso de uso (A1, A3 e A5 recusadas), teste do `CHECK` da migração e `AppTest` com as duas opções. |
| Guardado uma vez, vínculos e filtro | Teste do envio repetido (mesmo hash: um documento, dois vínculos, um job). Teste SQLite dos vínculos e da cascata. Teste do Chroma com dois documentos e o filtro. Teste do `Perguntar`: o documento de outro projeto não aparece nos trechos. |
| Papel no núcleo | Testes de cada caso de uso de admin com um usuário comum (`AcessoNegado`). |
| Citação | Testes do domínio (`rotulo` e `permalink` de documento), do `responder` (a fonte de documento sai renumerada e sem repositório) e `AppTest` da página do documento: texto mascarado da parte, sem botão de baixar para o usuário comum e com ele para o admin. |
| Passo manual | Enviar um PDF pequeno num projeto de teste, rodar `uv run rag-worker executar --uma-vez`, perguntar no chat algo que só o documento responde e conferir nome, página e o link. Registrado em `testes-manuais/016-documentos-upload.md`. |
| `lint-imports` e testes | `uv run lint-imports` e `uv run pytest`. |

### Riscos

- O `AppTest` não simula o `st.file_uploader`. O envio fica testado no caso de uso, a página testa o resto (lista, classes, vínculo, recusa mostrada), e o envio real fica no passo manual.
- A extração do `pypdf` perde layout: colunas, tabelas e hifenização saem como texto corrido. Página sem texto (imagem) fica vazia; o documento só é recusado se nenhuma página tem texto. A contagem de partes vazias entra no resultado do job.
- Arquivo não confiável: a extração roda só no worker, com o limite de 20 MB no núcleo e o limite do XML descompactado do DOCX. O `xml.etree` do Python 3.13 já recusa a expansão de entidades em massa.
- O `repositorio` opcional em `Chunk` e `Fonte` mexe no `responder`, no prompt, no SQLite e no chat. Cada ponto que usa `repositorio` passa a usar a `origem`, e os testes atuais cobrem o caminho dos repositórios.
- Mesmo conteúdo com outro nome: fica o nome do primeiro envio, e o segundo só vincula. A página avisa.
- O app passa a escrever na camada bruta. No Compose, o volume `dados` já é compartilhado pelo app e pelo worker; o diagrama de contêineres muda.
- A classe A4 muda uma delimitação já escrita (ADR-0022, Proposto). O texto do TCC e a skill precisam acompanhar.
- O passo manual gasta cota de embedding e de geração; um PDF de poucas páginas basta.

## Tarefas

Cada tarefa vira um commit, e cada tarefa de código tem teste.

1. [x] Domínio: `FormatoDocumento`, `Documento`, `Parte`, classes permitidas, recusas, `TipoFonte.DOCUMENTO`, `TipoJob.DOCUMENTO` e a origem de documento em `Chunk` e `Fonte` (rótulo e link), com testes.
2. [x] Portas `Documentos`, `ArmazemDocumentos` e `Extrator`, `IndiceVetorial.gravar_documento` e o filtro de `buscar`, `Fila.ultimos_por_documento` e os fakes.
3. [x] SQLite: migração 013, `DocumentosSqlite`, `ultimos_por_documento` e as fontes de documento em `consultas` e `mensagens`, com testes.
4. [x] Extrator (dependência `pypdf`; PDF por página, DOCX e Markdown por seção, recusas) e armazém em disco, com testes.
5. [x] Chroma: `gravar_documento` e a busca filtrada pelos documentos, com testes.
6. [x] Casos de uso do app: enviar, vincular, desvincular, listar, reenfileirar, abrir e baixar o original, com o papel conferido, com testes.
7. [x] Worker: `IndexarDocumento` e o job `documento` no `ExecutarProximoJob`, mais o contrato do import-linter e o `pypdf` nos proibidos, com testes (máscara antes do embedding, sem texto, só o worker grava).
8. [x] `responder` e `Perguntar`: documentos do projeto no escopo, junção por origem, prompt e citação, com testes.
9. [x] Composição: extrator, armazém e documentos no app e no worker, com teste.
10. [x] Interface: Documentos em Admin › Projetos, a página do documento e a fonte no chat, com `AppTest`.
11. [x] Documentação: `visao-geral.md`, requisitos, glossário e o passo manual em `testes-manuais/`.

Mudanças pedidas pelo humano no `/implementar` de 2026-10-21:

12. [x] Domínio, portas e SQLite: descrição e versão do documento, migração 014 com `documentos_versoes`, `Documentos.atualizar_descricao`, `registrar_versao`, `versoes` e `remover`, `ArmazemDocumentos.apagar`, `IndiceVetorial.remover_documento`, `TipoJob.REMOCAO_DOCUMENTO` e a versão no `Chunk`, com testes.
13. [x] Casos de uso: envio com descrição, vincular e desvincular vários, editar a descrição, enviar versão nova e pedir a remoção, com o papel conferido, com testes.
14. [x] Worker: descrição no cabeçalho e versão no metadado dos chunks, e o `RemoverDocumento` no job `remocao_documento`, com testes.
15. [x] Interface: envio de vários arquivos com descrição e vínculo múltiplo em Admin › Projetos; página Admin › Documentos (descrição, versão nova, projetos, remover com confirmação); versão e descrição na página do documento, com `AppTest`.
16. [x] Documentação: `visao-geral.md`, RF04, glossário e o passo manual.

## Verificação

**2026-10-21, commit `53ce5c7`** (segunda rodada, depois das tarefas 12 a 16). A primeira, em `dd05829`, passou nos nove critérios originais, que seguem cobertos pela suíte.

| Critério | Como | Resultado |
| --- | --- | --- |
| Critérios originais (formatos, original e máscara, classe A2/A4, guardado uma vez, papel no núcleo, citação, `lint-imports`, testes) | Suíte completa; os 11 critérios da primeira rodada continuam nos testes | Passou |
| Vincular e desvincular vários documentos e enviar vários arquivos | `test_vincular_e_desvincular_varios_de_uma_vez`, `test_vincular_recusa_documento_ou_projeto_inexistente` (nada entra com um id inválido), `AppTest` do multiselect e do `file_uploader` múltiplo | Passou |
| Descrição opcional, de até 500 caracteres, mascarada e no cabeçalho dos chunks; editar reindexa | `test_envio_com_descricao_mascarada`, `test_descricao_longa_demais_e_recusada`, `test_editar_descricao_reindexa`, `test_descricao_vai_no_cabecalho_e_a_versao_no_metadado` | Passou |
| Admin › Documentos lista e remove por job do worker (índice, catálogo, vínculos e disco) | `test_remover_tira_do_indice_do_catalogo_e_do_disco`, `test_worker_executa_a_remocao`, `test_remocao_vai_para_a_fila_e_recusa_com_job_ativo`, `AppTest` da gestão com confirmação | Passou |
| Versão nova mantém id, nome, classe e vínculos; versão no metadado e na consulta | `test_versao_nova_guarda_o_original_e_reindexa`, `test_versao_nova_mantem_id_nome_classe_e_vinculos`, `test_versao_nova_troca_os_chunks`, `test_versao_do_documento_vai_para_a_consulta` | Passou |
| Passo manual: dois arquivos de uma vez, versão nova citada no chat, remoção | Executado pelo humano ([`testes-manuais/016-documentos-upload.md`](../../testes-manuais/016-documentos-upload.md)) | Passou |
| `uv run lint-imports` | Comando | Passou: 6 contratos |
| Testes | `uv run pytest` | Passou: 711 testes |

```
$ uv run pytest
================ 711 passed, 1 deselected, 5 warnings in 27.56s ================
$ uv run pytest -q <arquivos da SPEC-016> -k "varios or vincular or descricao or gestao or remov or versao or apagar"
33 passed, 86 deselected in 3.03s
$ uv run lint-imports
Contracts: 6 kept, 0 broken.
```

## Revisão acadêmica

**2026-10-21, commit `688beeb`.**

- **CBBs:** C1 (captura de uma fonte fora do GitHub) e C2 (classe A2 ou A4 escolhida no upload, metadado em cada chunk). B2 (citação de documento, RF12) como apoio.
- **Objetivo e DSR:** avança o objetivo específico de captura e classificação de ativos (C1 e C2); etapa de demonstração do artefato, ainda antes da avaliação.
- **Sem ressalva:** rastreio (todo código serve a RF04, RF12, RF15, RF18 ou RF02), RAG e não agente (no máximo duas chamadas), taxonomia pelo `Enum` único com a ablação "RAG sem A3" intacta, e nenhum caminho de resposta paralelo.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| Documentos mutáveis fora do congelamento da avaliação (RF19, RNF03) | Registrar como pendência | `pendencias.md` ("Documentos fora do congelamento"), para a SPEC-010 |
| Classe A4 reabre a delimitação; referência de documento no golden por página ou seção | Levar ao orientador | `pendencias.md` ("Com o Fábio, classe A4 pelo upload"); ADR-0022 segue Proposto |
| Documentos ignoram a permissão por projeto até a SPEC-022 | Registrar como pendência | `pendencias.md` ("Permissão por projeto e documentos"), para a SPEC-022 |
| Escopo cresceu cinco tarefas (12 a 16), fora do caminho crítico; cota de embedding | Aceitar e seguir para o `/pr`, sem novas ampliações | `pendencias.md` ("Cota de embedding dos documentos") como risco operacional |

**Para o texto:**

- **Cap. 3 (delimitação):** a classe A4 entra só pelo upload deliberado do admin, sem coleta de outras ferramentas (depende da resposta do orientador e do ADR-0022).
- **Cap. 4:** a collection de documentos única, filtrada pelo projeto da conversa; a máscara de segredos antes do embedding e da página de citação; documento guardado uma vez, pelo hash, com versões registradas; o original só para o admin; e a remoção que apaga também a camada bruta (diferente do repositório).
- **Cap. 5:** os documentos entram na contagem de ativos por classe de C1 e C2, e o relatório da rodada declara os documentos e as versões do índice.
- **Pergunta da banca que abre:** "por que a classe A4 entra se foi excluída como delimitação?"; a resposta é a decisão do ADR-0022, que o orientador precisa validar.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- **Tarefa 5 junto com a 2:** o teste que confere que os adaptadores cumprem as portas falhava assim que a porta `IndiceVetorial` ganhou `gravar_documento` e o filtro. Os dois métodos do Chroma e o `FilaSqlite.ultimos_por_documento` entraram no commit da tarefa 2, para a suíte não ficar vermelha entre commits.
- **Limite por origem com um repositório (tarefa 8):** com um repositório e documentos no projeto, o escopo passa a ter duas origens, e o limite `ceil(k/2)` vale para cada uma. Sem documentos, nada muda.
- **Escopo registrado (tarefa 8):** `consultas.escopo` continua só com os repositórios, porque o painel o lê assim. Os documentos recuperados ficam em `consultas.ativos`, com o `documento_id`. Registrar os documentos do escopo, mesmo os não recuperados, fica para a SPEC-010, junto com o congelamento do índice.
- **Mudanças pedidas pelo humano depois da verificação (2026-10-21):** vincular mais de um documento, descrição opcional para apoiar a recuperação, gerenciar os documentos indexados com remoção e enviar versão nova. Viraram as tarefas 12 a 16 e critérios novos. Apagar um documento saiu de "Fora do escopo" a pedido do humano; trocar a classe continua fora.
- **Decisões nas mudanças (agente, para o `/revisar`):** a versão nova mantém id, nome, classe e vínculos, e o original anterior fica no disco enquanto o documento existir, para reproduzir consultas antigas (RNF03). A remoção apaga do disco o original de todas as versões e as partes, porque o pedido de remover costuma vir de conteúdo indevido; diferente do repositório, que mantém a camada bruta. A descrição vai em cada chunk, como o cabeçalho, porque o chunk sem ela não a recupera.
