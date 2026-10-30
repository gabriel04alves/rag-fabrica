# Arquitetura do artefato

Consolidado em 14/10/2026, com a seção 9 revista em 20/10/2026 (SPEC-009), a partir da especificação do artefato. Nomes de pacote, tabela e collection são sugestões até existirem `ARQUITETURA.md` e as specs no repositório.

## Sumário

1. Stack
2. Processos
3. Módulos e dependências
4. Fluxo de uma pergunta
5. Ingestão em camadas
6. Catálogo (SQLite)
7. Índice vetorial e embeddings
8. Interface Streamlit e papéis
9. Entrega e testes

## 1. Stack

| Camada | Escolha | Status |
|---|---|---|
| Interface | Streamlit 1.59 ou superior | Decidido |
| Linguagem | Python 3.13, fixado com uv | Assumido |
| Login e papéis | `st.login` com Google; papéis checados no núcleo | Decidido |
| Índice vetorial | ChromaDB local, uma collection por repositório | Decidido |
| Catálogo, conversas e log | SQLite em modo WAL | Assumido |
| Camada bruta | Disco: clones e JSON de issues e PRs | Assumido |
| Embeddings | `gemini-embedding-2`, 768 dimensões | Fechado (ADR-0020) |
| Geração | Gemini Flash, versão a escolher e congelar | Pendente |
| Juiz do RAGAS | Modelo diferente do gerador | Pendente |
| Avaliação | RAGAS, versão fixada no lock | Decidido |
| Coleta | API do GitHub com token somente leitura, mais git | Assumido |
| Arquitetura | Portas e adaptadores; fronteiras checadas pelo import-linter | Decidido |
| Entrega | Docker Compose | Assumido |
| Desenvolvimento | Claude Code e Codex guiados por pacote SDD | Decidido |

Os porquês que mais geram dúvida:

- **Python 3.13:** a 3.14 quebra o import do ChromaDB (issue 5996 do chroma-core, por causa da camada de compatibilidade com Pydantic v1), e a 3.15 ainda estava em release candidate no início de outubro de 2026. A 3.13 tem correções de segurança até 2029, o que cobre a defesa.
- **`gemini-embedding-2`:** em 2026-10-18 o modelo saiu do preview e virou estável; substituiu o `gemini-embedding-001` quando a cota diária gratuita acabou (ADR-0020). Ele ignora o `task_type`: a tarefa vai num prefixo do texto.
- **Streamlit 1.59 ou superior:** é a versão que renderiza mermaid no próprio `st.markdown` e traz `st.mermaid_chart`.
- **Streamlit puro:** escolhido em outubro de 2026 depois de comparar Gradio, Streamlit + Django, Django com templates, DRF + Vue e DRF + Astro. É o que cabe na semana de interface e cobre os requisitos. Não reabrir.

## 2. Processos

Três processos Python usam o núcleo como biblioteca e compartilham o mesmo armazenamento local.

| Processo | Papel | Lê | Escreve | Fala com |
|---|---|---|---|---|
| App Streamlit | Chat e páginas de admin | Chroma, catálogo | Catálogo (conversas, mensagens, consultas, jobs, perfis, usuários, feedback) e arquivos enviados no disco | Google (login), Gemini (geração e embedding da pergunta) |
| Worker de ingestão | Consome a fila `jobs` e sincroniza por agenda | Catálogo, disco | Chroma, catálogo (ativos, autoria, jobs), disco (bronze) | GitHub (API e git), Gemini (embeddings) |
| CLI de avaliação | Roda as configurações do RAGAS e as ablações | Chroma, catálogo, golden | Catálogo (rodadas) e relatórios | Gemini, LLM juiz |

O app nunca escreve no Chroma: quem indexa é sempre o worker. Isso evita escrita concorrente no índice e facilita congelá-lo para a avaliação.

## 3. Módulos e dependências

```
src/<pacote>/
├── dominio/       Ativo, Chunk, Projeto, Conversa, Consulta, Perfil e a taxonomia (Enum)
├── aplicacao/     casos de uso: ingerir, sincronizar, responder, avaliar, administrar
├── portas/        VectorStore, Embedder, LLM, Catalogo, Coletor, ArmazemBruto
├── adaptadores/   chroma.py, gemini.py, sqlite/, github.py, git.py, disco.py
├── composicao.py  lê o .env e liga cada adaptador à sua porta
├── app/           Streamlit (entrada)
└── cli/           ingestao.py (worker) e avaliacao.py (entradas)
```

As dependências apontam para dentro. Transforme estas regras em contratos do import-linter, para que o build falhe se forem quebradas (RNF01):

- `dominio` não importa nenhum outro pacote do projeto;
- `aplicacao` importa `dominio` e `portas`, nunca `adaptadores`;
- `adaptadores` implementam `portas` e são o único lugar com SDK externo (chromadb, cliente do Gemini, sqlite3, cliente HTTP do GitHub);
- `streamlit` só aparece em `app`;
- `app` e `cli` chamam casos de uso e recebem as dependências prontas de `composicao.py`.

## 4. Fluxo de uma pergunta

1. O app recebe a pergunta e o escopo da conversa: um projeto, os repositórios escolhidos e os documentos do projeto.
2. Primeira chamada ao LLM: reescreve a pergunta como autônoma, usando o histórico.
3. O núcleo gera o embedding da pergunta e busca o top-k em cada collection do escopo.
4. Os resultados são juntados com um limite por repositório, para que um não domine. Se nenhum passa do limiar do perfil, o sistema se abstém e sugere quem trabalhou na área (RF14, RF13).
5. Segunda chamada ao LLM: gera a resposta a partir do contexto, citando as fontes (RF12).
6. O núcleo anexa a autoria dos arquivos citados e registra a consulta com ativos, classes, versão do perfil, latência e tokens (RF13, RF16).
7. O app renderiza o markdown; o diagrama mermaid que passa na conferência do domínio aparece com `st.mermaid_chart`, e o que não passa aparece como código (RF07).

No modo simples são no máximo duas chamadas ao LLM: a reescrita pode ser pulada quando não há histórico, e a abstenção pode ser uma resposta fixa, sem geração.

No modo multiagente (`MODO_MULTIAGENTE=on`, SPEC-039, ADR-0025), o teto é de 9 chamadas: reescrita, orquestrador, até quatro especialistas (código e mapa, documentação, porquê com a linha do tempo, autoria), compositor, verificador e uma revalidação. Cada especialista busca só na sua classe, com as próprias k vagas; o mapa e a linha do tempo são ferramentas de leitura, fora da evidência. Sem evidência, a resposta diz que não achou e pode ensinar o conceito geral marcado com `[geral]`, e o registro marca abstenção (ADR-0026). Cada papel usa um nível de esforço (leve, médio, forte) mapeado para `provedor:modelo` na composição (Gemini, Groq, Ollama). Não acrescente chamada, papel ou ferramenta além disso sem decisão registrada: muda custo, latência e o enquadramento.

O Chroma devolve distância, não similaridade. Com espaço cosseno, similaridade = 1 − distância; defina o limiar do perfil num dos dois e documente qual.

## 5. Ingestão em camadas

| Camada | Conteúdo | Onde | Refaz quando |
|---|---|---|---|
| Bronze | Clones git e dump JSON de issues, PRs e comentários | Disco | Nova sincronização, de forma incremental |
| Prata | Ativos normalizados, com classe, hash e proveniência, já filtrados | Catálogo SQLite | Muda o filtro ou a regra de classificação |
| Ouro | Chunks e embeddings de uma configuração | Chroma | Muda o chunking (refaz a partir da prata) ou o embedding (collection nova) |

- **GitHub consultado uma vez:** reprocessar nunca gasta API, só lê o bronze.
- **Filtro de ruído na prata:** `node_modules`, ambientes virtuais, `build` e `dist`, lockfiles, arquivos minificados, binários, migrations geradas e arquivos acima de um teto de tamanho.
- **Filtro de segredos na prata (RF18):** padrões de credencial mascarados antes do embedding. Conte as ocorrências por repositório; o número é um achado do diagnóstico.
- **Incremental (RF03, SPEC-015):** monta os chunks inteiros do clone e das discussões e compara com a collection pelo `Chunk.id` (caminho, blob e linhas) e pelo texto; só o texto novo ou mudado vai ao embedding, o metadado mudado é regravado e o id que sumiu (arquivo removido ou renomeado, ramo que saiu do conjunto) é apagado. O SHA anterior e as contagens ficam no resultado do job. Issues e PRs entram pelo `updatedAt` desde a marca do bruto. Issue ou PR apagado no GitHub continua no índice (limitação aceita).
- **Resiliência:** chamadas de embedding em lotes, com backoff e checkpoint, para retomar de onde parou. Cada execução grava status, contagens e erros em `jobs` (RNF02).
- **Nunca misture configurações:** embeddings ou chunkings diferentes na mesma collection contaminam a comparação.
- **Chunking:** a estratégia sai da spec da ingestão e se justifica pela literatura, sem experimento próprio. No estudo de 864 configurações (arXiv 2605.04763), janela deslizante e cAST (arXiv 2506.15655) ficam na fronteira de Pareto entre custo e qualidade, e o chunk por função isolada nunca fica. Respeite o limite de 2.048 tokens de entrada do `gemini-embedding-001`. Sugestão para issues e PRs: um ativo por thread, com título e número repetidos em cada chunk.

## 6. Catálogo (SQLite)

O esquema fica no núcleo, em SQL versionado (migrations simples). Ligue o modo WAL, porque app e worker escrevem ao mesmo tempo.

| Tabela sugerida | Guarda | Requisitos |
|---|---|---|
| `projetos` | Nome e descrição | RF01 |
| `repositorios` | Projeto, URL, último SHA ingerido, estado (ativo ou pausado) | RF01, RF02, RF03 |
| `ativos` | Origem, classe, caminho, hash e proveniência | RF15 |
| `documentos`, `documentos_projetos` | Documento enviado e seus vínculos com projetos | RF04 |
| `autoria` | Autores por arquivo, pelo handle do GitHub | RF13 |
| `jobs` | Pedido, tipo, estado, contagens, erros e datas | RF02, RNF02 |
| `perfis` | Versões do perfil: modelo, temperatura, top-k, limiar e política | RF09, RF10 |
| `usuarios` | E-mail, papel e se está ativo | RF11 |
| `conversas`, `mensagens` | Escopo fixo e histórico | RF06 |
| `consultas` | Pergunta, escopo, ativos e classes recuperados, versão do perfil, latência, tokens e id pseudônimo | RF16, RNF03, RNF04 |
| `feedback` | Voto e comentário ligados à consulta | RF17 |
| `rodadas_avaliacao` | Configuração, SHAs, versão do perfil e resultados | RF19 |

A tabela `consultas` existe desde o primeiro dia: sem ela não há C4 nem métricas de latência e tokens.

## 7. Índice vetorial e embeddings

- **Uma collection por repositório.** Resolveu o estouro de RAM do filtro por metadado num índice HNSW grande e é a estrutura do B3. Os documentos do RF04 ficam numa collection própria, filtrada pelo vínculo com o projeto; ela é pequena, então o filtro não pesa.
- **Nome com a configuração:** sugestão `repo-<slug>__<embedding>-<dim>__<chunking>`. Trocar embedding ou chunking cria collections novas e preserva as antigas.
- **Metadados de cada chunk:** projeto, repositório, classe, tipo de fonte (código, doc, issue, pr, commit), caminho e linhas ou número da issue ou PR, SHA, id e hash do ativo. Eles permitem a ablação sem A3 (filtrar a classe) e as referências do golden no nível do ativo.
- **Distância:** o padrão do Chroma é L2. Crie as collections com espaço cosseno explícito e normalize os vetores antes de gravar. Vetor truncado e não renormalizado muda o ranking sem nenhum erro visível.
- **Tipo de tarefa do embedding:** documento na indexação e consulta na pergunta; não troque no meio.
- **HNSW:** congele `M`, `ef_construction` e `ef_search` em todas as configurações e registre os valores. O recall do índice é medido à parte do recall da recuperação (ver `avaliacao.md`).

## 8. Interface Streamlit e papéis

| Página | Papel | Requisitos |
|---|---|---|
| Chat (conversas na barra lateral, seletor de escopo) | Usuário e admin | RF06, RF07, RF12, RF13, RF14, RF17 |
| Admin › Projetos | Admin | RF01 |
| Admin › Repositórios (estado e ações que enfileiram jobs) | Admin | RF02, RF03 |
| Admin › Documentos | Admin | RF04 |
| Admin › Configuração (perfis versionados e política) | Admin | RF09, RF10 |
| Admin › Usuários | Admin | RF11 |
| Admin › Painel de uso | Admin | RF16 |

- **Identidade e papel:** o `st.login` dá o e-mail; a tabela `usuarios` dá o papel; o `st.navigation` mostra as páginas por papel. O caso de uso confere o papel de novo, porque esconder a página não é controle de acesso.
- **Reexecução:** o Streamlit reexecuta o script a cada interação. Guarde estado em `st.session_state` e recursos pesados (composição, clientes) em `st.cache_resource`; nada de tarefa longa no processo da interface.
- **Saída do LLM:** o Streamlit escapa HTML por padrão. Não ligue `unsafe_allow_html` para renderizar respostas. Diagrama mermaid com erro de sintaxe é exibido como código.

## 9. Entrega e testes

- **Docker Compose:** app e worker como serviços de longa duração da mesma imagem (`docker/`); a avaliação como comando avulso (SPEC-010). Um volume nomeado, `dados`, guarda o bronze, o Chroma e o arquivo do catálogo: o SQLite em WAL precisa de lock compartilhado entre os contêineres, o que falha em pasta do host no WSL.
- **Configuração:** `.env` com a chave do Gemini, o token somente leitura do GitHub e o sal do id pseudônimo; as credenciais OIDC do Google entram com o login (SPEC-014). `.env.example` versionado, sem valores, conferido por teste contra as chaves da composição. O `.env` não entra na imagem.
- **HTTPS:** obrigatório se bolsistas usarem o sistema, porque o login com Google não aceita endereço público sem HTTPS (RNF10).
- **Testes (sugestão):** núcleo testado com adaptadores falsos em memória, sem rede; adaptadores reais em testes de integração marcados à parte. É um benefício direto de portas e adaptadores e vale como argumento no Cap. 4.
