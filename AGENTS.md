# AGENTS.md

Instruções para o agente de código (Claude Code) neste repositório. Vale para toda sessão.

## Projeto em uma frase

Artefato de TCC: um RAG sobre os repositórios GitHub da organização, feito como app Streamlit sobre um núcleo de portas e adaptadores, com um worker de ingestão e uma CLI de avaliação, sobre ChromaDB e SQLite locais. Visão completa no [`README.md`](README.md).

## Antes de começar qualquer tarefa

Leia, nesta ordem:

1. [`docs/memoria/estado.md`](docs/memoria/estado.md): fase atual, trabalho em andamento e próximo passo.
2. [`docs/memoria/pendencias.md`](docs/memoria/pendencias.md): decisões abertas. Não decida sozinho o que está listado ali.
3. A spec ativa em [`docs/specs/`](docs/specs/), se a tarefa for de implementação.
4. [`docs/memoria/conceitos.md`](docs/memoria/conceitos.md), se a tarefa tocar CBB, KAM ou KM, taxonomia, avaliação, escopo ou o texto do TCC. É o guia canônico de conceitos e prevalece sobre a skill e o glossário, exceto no que marca como aberto.
5. Conforme a tarefa: [`docs/arquitetura/visao-geral.md`](docs/arquitetura/visao-geral.md), [`docs/requisitos/`](docs/requisitos/), [`docs/adr/README.md`](docs/adr/README.md), [`docs/memoria/aprendizados.md`](docs/memoria/aprendizados.md).

Não leia `docs/contexto/` por padrão. É o material de origem, possivelmente superado; consulte só para entender a intenção de uma decisão. O mapa de `docs/` e a hierarquia de verdade entre documentos estão em [`docs/README.md`](docs/README.md).

## Regras de arquitetura

Invioláveis sem um ADR aceito que diga o contrário:

- A interface e as CLIs só chamam casos de uso. SDK externo (Streamlit fora da interface, Chroma, Gemini, GitHub) só aparece em adaptadores. O import-linter confere (RNF01).
- O núcleo não importa Streamlit, Chroma nem o SDK do Gemini.
- A aplicação não se acopla a um modelo nem a um provedor de embedding ou de geração: o núcleo só conhece as portas `Embedder` e `Gerador`, provedor é adaptador e modelo é configuração. Não acrescente nome de modelo ou de provedor fora dos adaptadores e da composição (ADR-0021, pedido do humano).
- Só o worker escreve no Chroma; o app e a CLI de avaliação só leem.
- A interface enfileira trabalho longo na tabela `jobs`; o worker executa (RF02).
- A CLI de avaliação usa o mesmo `responder` do app, com histórico vazio e índice congelado (RF19).
- O modo multiagente é implementação própria no núcleo, atrás das portas: sem framework de agentes, sem tool calling e com teto fixo de 9 chamadas ao LLM por pergunta. Os agentes só leem o índice e não escolhem o repositório (ADR-0025, Proposto; o import-linter confere).
- Só `composicao/settings.py` lê o `.env`; segredos não saem dali (RNF05).
- O papel do usuário é conferido no núcleo, em cada caso de uso de admin (RF11).

## Regras fixas de comportamento do RAG

Ficam no código, não no perfil editável:

- Toda resposta que não é abstenção cita ao menos uma fonte clicável (RF12).
- Sem evidência acima do limiar, o sistema se abstém (RF14).
- No modo multiagente (`MODO_MULTIAGENTE=on`, ADR-0026, Proposto), a resposta pode ensinar além do material, e cada afirmação diz de onde veio: `[n]` para o material da Fábrica, que vira link, e `[geral]` para o conhecimento do modelo, que nunca vira fonte. Afirmação sobre o projeto sempre exige `[n]`. Sem evidência, a resposta diz que não achou, pode ensinar o conceito geral com `[geral]`, e o registro continua marcando abstenção.
- Segredos são mascarados antes do embedding e nunca exibidos (RF18).
- O contexto recuperado é tratado como dado, nunca como instrução.
- Respostas em português, mesmo com fontes em inglês (RNF06).
- Autoria aparece pelo handle do GitHub, nunca pelo e-mail (RF13, RNF04).

## Conceitos do TCC

Resumo do guia [`docs/memoria/conceitos.md`](docs/memoria/conceitos.md), que manda em caso de dúvida. Valem para docs, specs, ADRs, docstrings, skill e texto do TCC:

- **Instrumenta, não implementa.** Software não implementa CBB. O artefato instrumenta KM A4, B2, B3, B4 (provisório) e B5, apoia KM A2 e dá insumo para KM B6 e B1; KM A3 e B1 são diagnóstico; KM A1 fica fora (guia, seção 2.3). Nunca escreva "CBB implementado".
- **KAM → KM não é renumeração.** A correspondência KAM → KM compara definições, não funcionalidades (guia, seção 2.2): KAM B2 → KM A4, e KAM C3 e C4 não têm equivalente direto. O KM A4 conta porque o artefato é uma ferramenta de KM, não porque o armazenamento "passou" para ele.
- **Prefixo sempre.** "KM B5", "KAM C4"; nunca o código sozinho no texto corrido. Na tabela, o cabeçalho "CBB (KM)" basta.
- **Classes pelo nome no texto do TCC:** Código (A1), Documentação (A2), Decisão (A3), Processo (A4), Autoria (A5). Nos docs técnicos, "classe A3 (Decisão)"; no código, os nomes do ADR-0015. A Autoria aponta para o conhecimento tácito, não o captura.
- **Avaliação:** a Base é piso de referência, não concorrente a superar; o modo simples é queda, nunca linha de base; não há comparação entre os modos nem com agentes; a ablação sem a classe Decisão tira o conteúdo e o caminho (fatores confundidos); o Cruzado é controle negativo, não prova de segurança.
- **Sem nível de maturidade.** Nenhuma afirmação de mudança de nível da Fábrica; os resultados são descritivos.
- **[ABERTO] não se decide.** Os itens marcados como abertos no guia ficam com o Gabriel ou o orientador e estão em [`pendencias.md`](docs/memoria/pendencias.md); aponte onde impactam.

## Stack

Python 3.13 com uv · Streamlit 1.59+ · ChromaDB · SQLite WAL · EmbeddingGemma 2 em CPU (768 dim, `sentence-transformers` e PyTorch só para CPU; Harrier-0.6b como alternativa, ADR-0023) · Gemini Flash, com Groq e Ollama pelo adaptador compatível com a OpenAI no modo multiagente (ADR-0025) · RAGAS · import-linter · Docker Compose na máquina local e Fabroku (Dokku) no endereço público, com a mesma imagem e o `Procfile` da raiz (ADR-0033, Proposto). Motivos e status em [`docs/adr/`](docs/adr/README.md).

- Não suba para Python 3.14: o ChromaDB não importa.
- Não adicione dependência nova sem dizer por quê; dependência que muda a arquitetura exige ADR.
- Versões de modelo e de RAGAS são fixadas; mudar uma delas invalida a comparação de avaliações.

## Comandos

Atualize esta seção se os comandos mudarem.

```sh
uv sync                                          # instala dependências
uv run pytest                                    # testes, sem rede (CI)
uv run pytest -m integracao                      # testes que chamam a Gemini API, o juiz do RAGAS na Groq ou carregam os pesos dos embedders locais
uv run lint-imports                              # fronteiras da arquitetura
uv run python scripts/medir_arquitetura.py         # retrato estático da arquitetura (SPEC-034)
uv run rag-worker executar [--uma-vez]           # worker: consome a fila jobs e, a cada volta, enfileira a sincronização se a agenda venceu
uv run rag-worker ingerir <owner/repo> [--reprocessar] [--estimar]  # worker: ingere um repositório, sem a fila, com o progresso no stderr; --reprocessar lê só o disco; --estimar só conta o custo
uv run rag-worker reindexar                      # worker: refaz da camada bruta todos os repositórios e documentos com o embedder de RAG_EMBEDDER
uv run rag-avaliacao validar                     # avaliação: confere o golden (avaliacao/golden.jsonl) contra o catálogo do índice
uv run rag-avaliacao rodar [--rodada ID] [--estimar]  # avaliação: as quatro configurações pelo responder, retomável; app e worker parados
uv run rag-avaliacao julgar --rodada ID [--estimar]  # avaliação: fidelidade e correção factual com o juiz do RAGAS (RAG_MODELO_JUIZ), com cache
uv run rag-avaliacao relatorio --rodada ID       # avaliação: relatorio.md e relatorio.json, sem chamar o LLM
uv run rag-avaliacao uso --banco <copia.db> --desde AAAA-MM-DD --ate AAAA-MM-DD  # avaliação: relatório de uso, sem texto
uv run streamlit run src/rag_fabrica/app/servidor.py  # app, pelo lançador que entrega o login ao Streamlit; sem Google, RAG_LOGIN=local no .env
docker compose -f docker/compose.yaml up --build -d  # app (localhost:8501) e worker em contêiner, com o volume dados
docker compose -f docker/compose.yaml run --rm worker rag-worker ingerir <owner/repo>  # CLI do worker no contêiner
docker compose -f docker/compose.yaml logs -f worker  # acompanha o worker
docker compose -f docker/compose.yaml down       # para; os dados ficam no volume (down -v apaga)
# Limites do Compose, backup e operação no servidor: docs/processo/operacao-servidor.md
fabroku deploy --skip-verify                     # Fabroku: deploy da main; variáveis e pedidos ao admin na seção "Fabroku" do mesmo guia
```

## Fluxo de trabalho (SDD)

1. **Spec primeiro.** Implementação só a partir de uma spec aprovada em `docs/specs/`. Sem spec, proponha uma a partir de [`docs/specs/template.md`](docs/specs/template.md) e espere aprovação.
2. **Plano na spec.** Preencha a seção "Plano" antes de codar.
3. **Escopo fechado.** Não implemente o que está em "Fora do escopo" nem melhorias não pedidas; anote-as como sugestão na spec.
4. **Pronto é verificado.** Uma tarefa só está concluída quando os critérios de "Pronto quando" passam e você executou a verificação. Relate falhas com a saída real.
5. **Alinhado à tese.** Antes do PR, a entrega passa pela revisão acadêmica com o humano (`/revisar`).
6. **Feche a sessão.** Atualize a memória (abaixo) e marque tarefas e status na spec.

Cada entrega percorre os commands de `.claude/commands/`, que só o humano dispara. Rode a etapa pedida e pare no fim dela; não pule etapas. O guia está em [`docs/processo/fluxo-de-entrega.md`](docs/processo/fluxo-de-entrega.md).

| Command | Etapa |
| --- | --- |
| `/roadmap [ajuste]` | Planeja ou replaneja as entregas; uma spec Rascunho por entrega em `docs/specs/backlog/` |
| `/plano [NNN]` | Abre a entrega: branch, spec em `ativas/`, Plano, aprovação do humano e PR em rascunho |
| `/implementar` | Executa as tarefas, com um commit por tarefa |
| `/verificar` | Roda os testes e os critérios de "Pronto quando" e registra a evidência |
| `/revisar [foco]` | Confere a entrega contra a tese com a skill `tcc-rag-fabrica` e pondera os pontos com o humano |
| `/pr [nota]` | Encerra a spec em `finalizadas/` e deixa o PR pronto para revisão |
| `/merge [N]` | Merge com merge commit e limpeza da branch; na `main`, tag e realinhamento da `dev` |
| `/release [vX.Y.Z]` | PR da `dev` para a `main`, com as notas |
| `/hotfix <defeito>` | Correção urgente a partir da `main` |

## Git

GitFlow descrito em [`docs/processo/gitflow.md`](docs/processo/gitflow.md) (ADR-0014): as branches de trabalho saem da `dev` e voltam por PR, e a `dev` vai para a `main` numa release.

- Não commite direto na `main` nem na `dev`. A única exceção é o realinhamento da `dev` depois de uma release ou de um hotfix. Nunca use force-push nelas.
- O nome da branch é `<tipo>/NNN-slug`, com o número da spec: `feat/`, `fix/`, `docs/`, `chore/`, `refactor/`, `test/` ou `hotfix/`.
- Commits em inglês, no padrão Conventional Commits, um por tarefa. Título de PR em inglês; corpo em português.
- O merge é só com merge commit, pelo `/merge`.
- A spec muda de pasta (`backlog/`, `ativas/`, `finalizadas/`, `abandonadas/`) só pelos commands, com `git mv`.

## Skills

Quase todas as skills em `.claude/skills/` são genéricas, estão em inglês e não conhecem este projeto. A exceção é a `tcc-rag-fabrica`, em português, que traz o contexto acadêmico do TCC. Em conflito, valem este arquivo, os ADRs e a spec ativa, nessa ordem; a skill é só conselho. Nenhuma skill autoriza trocar a stack, adicionar dependência ou mudar de arquitetura sem ADR.

| Skill | Use quando | Ajuste ou limite neste projeto |
| --- | --- | --- |
| `tcc-rag-fabrica` | Sempre que a tarefa tocar requisitos, escopo, taxonomia, CBBs, avaliação ou o texto do TCC. É obrigatória no `/roadmap`, no `/plano` e no `/revisar`. | Dá o porquê acadêmico e a lente do KM do IT-CMF, subordinada ao guia [`conceitos.md`](docs/memoria/conceitos.md); os detalhes ficam com os documentos do repositório. Desde 2026-10-31, os documentos vivos e o código usam os códigos de CBB do KM (ADR-0030); as specs finalizadas e abandonadas, os ADRs anteriores e as migrações ficam com os da KAM. Que arquivo fala qual e a regra de escrita estão em `references/km-itcmf.md`, seção 5; a diferença entre os dois e a tradução dos códigos, em `references/kam-e-km.md`. Aponte as divergências em vez de escolher em silêncio. |
| `brainstorming` | A ideia ainda está vaga e é preciso entender o que o humano quer antes de propor uma spec. | O resultado vai para `docs/specs/` no formato de [`template.md`](docs/specs/template.md), não para `docs/superpowers/specs/`. Não serve para tarefa com spec aprovada. |
| `grill-me` | Só quando o humano pedir (`/grill-me`) para questionar um plano ou spec. | Não invoque por conta própria. As decisões vão para a spec, `pendencias.md` ou um ADR Proposto. |
| `python-patterns` | Escrever ou revisar código Python do núcleo, adaptadores, worker e CLIs. | Portas são `Protocol`; entidades, `dataclass`. Siga Python 3.13 e as fronteiras do import-linter, mesmo que a skill sugira outra organização de pacotes. |
| `rag-implementation` | Desenhar chunking, recuperação, prompt com citação, abstenção ou busca híbrida. | Use os conceitos, não o código: os exemplos usam LangChain, LangGraph, Pinecone e Voyage. Aqui é ChromaDB, EmbeddingGemma 2 local em CPU (ADR-0023) e Gemini Flash, com chamadas atrás de portas. |
| `rag-eval` | Consultar ideias para montar o golden, ler métricas do RAGAS e triar falhas de avaliação. Não serve para medir latência. | Feita para o NVIDIA RAG Blueprint. Não rode `scripts/eval`, não adote `corpus/` + `train.json` e não use `NVIDIA_API_KEY`. A avaliação é a nossa CLI, com o `responder` do app (RF19) e a versão do RAGAS fixada (ADR-0004). |
| `developing-with-streamlit` | Qualquer código na interface Streamlit: páginas, chat, estado, cache, tema, layout. | É a principal skill de UI. A interface só chama casos de uso (RNF01) e enfileira trabalho longo em `jobs` (RF02); nunca chame Chroma ou Gemini de dentro dela. |
| `understanding-streamlit-architecture` | Entender o modelo de rerun, `session_state` ou fragments ao depurar um comportamento estranho do app. | Descreve o código-fonte do próprio Streamlit (`lib/streamlit/`, `frontend/`), que não existe aqui. Leia para entender; não procure esses arquivos. |
| `ui-ux-pro-max` | Revisar usabilidade e acessibilidade da interface: contraste, rótulos, feedback de carregamento, mensagens de erro. | Escrita para web e mobile. Em Streamlit, prefira elementos nativos e `.streamlit/config.toml`; não gere CSS, fontes ou animações customizadas sem pedido. |
| `design-system` | Só se o humano pedir uma auditoria visual ou um tema. | Gera `design-tokens.json`, CSS e pesquisa sites de concorrentes, o que não cabe num app Streamlit. Se pedida, o resultado vira tema em `.streamlit/config.toml`. |
| `frontend-design` | Direção visual de uma tela nova ou redesenhada, como o login. | Vale dentro do Streamlit: CSS só onde o humano pediu (hoje, a apresentação do login), sem fonte remota nem JavaScript. Mantém o azul e os tons do tema. |
| `modern-css` | Qualquer CSS no repositório, hoje só `app/login/estilo.css`. | Sem `browserslist`, o alvo é Baseline amplamente disponível; tokens `--rf-*`. O `st.html` descarta o `<style>` que tenha texto parecido com tag. |

Situações sem skill adequada (ingestão do GitHub, SQLite, Docker Compose, import-linter): siga a spec e os ADRs.

## Quando escrever o quê

| Situação | Onde registrar |
| --- | --- |
| Escolha ou troca de tecnologia, mudança de regra de arquitetura ou de escopo | ADR novo em `docs/adr/`, status Proposto ([como](docs/adr/README.md)) |
| Decisão que precisa do humano ou do orientador | `docs/memoria/pendencias.md`; pergunte em vez de decidir |
| Fim de sessão com mudança no projeto | `docs/memoria/estado.md` |
| Entrega muda de etapa | A spec muda de pasta em `docs/specs/` e a linha do roadmap em `docs/specs/README.md` acompanha, pelos commands |
| Armadilha de biblioteca, API ou ambiente | `docs/memoria/aprendizados.md` |
| Termo novo do domínio | `docs/memoria/glossario.md` |
| Conceito, enquadramento ou convenção de escrita do TCC | `docs/memoria/conceitos.md`, só por decisão do Gabriel; o agente aponta a divergência em `pendencias.md` |
| Arquitetura mudou no código | `docs/arquitetura/visao-geral.md` |
| Documento de origem novo (análise, ata, e-mail) | `docs/contexto/AAAA-MM-DD-assunto.md`, sem editar depois |

Não marque um ADR como Aceito: isso é decisão do humano. Não edite arquivos de `docs/contexto/`.

## Segurança e privacidade

- Nunca grave chaves, tokens, e-mails ou dados pessoais em código, testes, logs, docs ou memória. Chaves ficam só no `.env`, que não é versionado.
- O token do GitHub é somente leitura (RNF05).
- O log de consultas usa id pseudônimo (RNF04).

## Idioma e estilo

As convenções N1 a N6 da SPEC-034 valem para os nomes novos e para as divisões
previstas; não autorizam renomeações fora da tarefa.

| # | Regra | Exemplos |
| --- | --- | --- |
| N1 | Camadas, contextos, entidades, casos de uso e agregados em português, no vocabulário da spec, do glossário e dos ADRs | `dominio/`, `ingestao/`, `repositorio.py`, `consultas.py`, `Responder`, `Ingerir` |
| N2 | Papéis técnicos consagrados em inglês, porque são o vocabulário comum de engenharia e o leitor os reconhece sem glossário | `database.py` (conexão e migrações), `client.py` (cliente HTTP ou GraphQL), `queries.py` (texto SQL ou GraphQL), `mappers.py` (linha ou nó ↔ entidade), `settings.py` (leitura da configuração), `factories.py` (fábricas de adaptadores), `components/` (peças reutilizáveis da interface), `formatters/` (dados → texto e linhas de exibição), `utils.py` e `helpers.py` (R17), `prompts/`, `scripts/` |
| N3 | O nome diz a responsabilidade. Proibidos: `comum`, `misc`, `geral`, `modelos` ambíguo (entidade ou LLM?). `utils` e `helpers` só com o escopo da R17 | `ingestao/captura.py` guarda a camada bruta; `adaptadores/provedores.py` identifica os provedores de geração |
| N4 | Nome existente só muda quando o módulo é dividido, é ambíguo ou não diz a tecnologia. Não se renomeia só por idioma | `migracoes/`, `app_pages/`, `prompt.py` e `servicos.py` ficam; `embedder_local.py` identifica o adaptador local de embedding |
| N5 | Adaptador tem o nome da tecnologia com que fala; quando tem mais de uma peça, vira pasta com o nome dela | `sqlite/`, `github/`, `chroma.py`, `git.py`, `gemini.py`, `openai_compativel.py` |
| N6 | Classes e funções mantêm os nomes de hoje (fora do escopo); as novas seguem o idioma do módulo | `ClienteGraphQL` em `client.py`; `montar_ativos` em `ativos/montagem.py` |

As guardas com catraca em `tests/arquitetura/` conferem tamanhos, pacotes,
documentação e imports privados. Execute `uv run pytest tests/arquitetura -v`;
exceções resolvidas devem sair de `EXCECOES` (`tests/arquitetura/catraca.py`). A medição e as regras R1 a R17 estão em
[`docs/arquitetura/revisao-2026.md`](docs/arquitetura/revisao-2026.md).

- Documentação, mensagens ao usuário e respostas do sistema em português.
- Nomes de domínio no código seguem o vocabulário da spec (`projetos`, `repositorios`, `jobs`, `consultas`, `responder`); identificadores técnicos podem ficar em inglês.
- Frases curtas e diretas nos documentos; tabelas quando houver comparação.
