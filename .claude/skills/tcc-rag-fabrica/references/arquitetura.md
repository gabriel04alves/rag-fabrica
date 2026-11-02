# Arquitetura do artefato

Consolidado em 30/10/2026. Este arquivo guarda os porquês da arquitetura, o que o Cap. 4 precisa justificar. O detalhe vigente fica no repositório:

| Precisa do detalhe de | Leia |
|---|---|
| Contêineres, módulos, fluxo, camadas de dados, regras | `docs/arquitetura/visao-geral.md` |
| Que modelo atende cada etapa, de onde vem a escolha | `docs/arquitetura/modelos.md` e `analise-modelos.md` |
| Convenções da interface | `docs/arquitetura/interface.md` |
| Papel e motivo de cada agente e das escolhas finas | o documento da SPEC-047, quando existir |
| Decisões e status | `docs/adr/README.md` |

Se o código e este arquivo divergirem, vale o código e a `visao-geral.md`; aponte a divergência.

## Sumário

1. Stack e porquês
2. Processos
3. Módulos e fronteiras
4. O caminho de uma pergunta
5. Ingestão em camadas
6. Índice vetorial
7. Catálogo e registro
8. Interface e papéis
9. Entrega e testes

## 1. Stack e porquês

| Camada | Escolha | Registro |
|---|---|---|
| Interface | Streamlit 1.59 ou superior, puro | ADR-0001 |
| Linguagem | Python 3.13, fixado com uv | ADR-0007 |
| Login e papéis | `st.login` com Google; papéis e permissão por projeto checados no núcleo | ADR-0002, ADR-0016 |
| Índice vetorial | ChromaDB local, uma collection por repositório e uma de documentos | ADR-0003 |
| Catálogo, conversas e registro | SQLite em modo WAL | ADR-0008 |
| Camada bruta | Disco: clones, JSON de issues e PRs, autores, documentos enviados | ADR-0009 |
| Embeddings | EmbeddingGemma 2 local em CPU, 768 dimensões (Harrier-0.6b como alternativa); revisão dos pesos no nome da collection | ADR-0023 |
| Geração | Mapa papel → cadeia `provedor:modelo` no perfil versionado (Gemini, Groq e Ollama); fallback só na sobrecarga, nunca na avaliação | ADR-0018, ADR-0021, ADR-0028 |
| Modo agêntico | Implementação própria no núcleo, sem framework de agentes | ADR-0025 (Proposto) |
| Avaliação | RAGAS, versão fixada no lock | ADR-0004 |
| Coleta | API do GitHub com token somente leitura, mais git | ADR-0011 |
| Arquitetura | Portas e adaptadores; fronteiras checadas pelo import-linter | ADR-0005 |
| Entrega | Docker Compose | ADR-0012 |
| Desenvolvimento | Claude Code guiado por specs (SDD), com GitFlow e commands | ADR-0013, ADR-0014 (Propostos) |

Os porquês que mais geram dúvida:

- **Python 3.13:** a 3.14 quebra o import do ChromaDB, por causa da camada de compatibilidade com o Pydantic v1. A 3.13 tem correções de segurança até 2029, o que cobre a defesa.
- **Streamlit puro:** escolhido depois de comparar Gradio, Streamlit + Django, Django com templates, DRF + Vue e DRF + Astro. Cobre os requisitos sem um segundo serviço. Não reabrir.
- **Embedder local:** a cota diária gratuita dos embeddings da Gemini travava a ingestão. Os 46 repositórios não cabiam, e documentos grandes disputavam a cota. O modelo local é aberto e gratuito, o que serve a uma instituição pública. O custo é a RAM: app e worker carregam o modelo cada um (SPEC-049 mede).
- **Modelos por papel:** a cota diária dos modelos da Gemini (cerca de 20 chamadas por dia em alguns) não aguenta a rodada. O mapa por papel permite pôr cada etapa no provedor que cabe, sem código, e a versão do perfil o congela para a avaliação.
- **Implementação própria do modo agêntico:** sem dependência nova, atrás das portas `Gerador` e `IndiceVetorial`. Teto e papéis ficam sob controle do núcleo, que a avaliação e o registro exigem.

## 2. Processos

Três processos Python usam o núcleo como biblioteca e compartilham o armazenamento local.

| Processo | Papel | Lê | Escreve | Fala com |
|---|---|---|---|---|
| App Streamlit | Chat e páginas de admin | Chroma, SQLite | SQLite (conversas, consultas, jobs, perfis, usuários, feedback) e os documentos enviados no disco | Google (login), provedores de geração; embedder local em CPU |
| Worker de ingestão | Consome a fila `jobs` e sincroniza pela agenda | SQLite, disco | Chroma, SQLite (jobs, ramos), disco (bruto) | GitHub (API e git); embedder local em CPU |
| CLI de avaliação | Roda o golden nas configurações (SPEC-010) | Chroma, SQLite, golden | SQLite (rodadas) e relatórios | Provedores de geração e o juiz |

O app nunca escreve no Chroma: quem indexa é sempre o worker. Isso evita escrita concorrente no índice e permite conferir o congelamento na avaliação. A CLI carrega o embedder, então a rodada roda com o app parado.

## 3. Módulos e fronteiras

```
src/rag_fabrica/
├── dominio/       entidades, taxonomia (Enum), TipoFonte, agentes, ramos, diagramas, consentimento
├── aplicacao/     casos de uso em contextos: ingestao/ (ingerir, execucao...), resposta/ (responder, simples.py, chamadas.py, multiagente/), chat/ (Perguntar), gestao/ (painel, sincronizacao...), contas/, perfil/; acesso.py e segredos.py na raiz
├── portas/        Protocols: IndiceVetorial, Embedder, Gerador, ProvedoresGeracao, Catalogo, Coletor, Fila, Perfis, Conversas, Observador...
├── adaptadores/   chroma, gemini, openai_compativel (Groq, Ollama), embedder_local (embedders em CPU), provedores, github/, git, documentos/, sistema/, sqlite/
├── composicao/    lê o .env (settings.py) e liga cada adaptador à sua porta
├── app/           Streamlit (entrada): app_pages/, components/ (peças que se repetem), formatters/ (dados → linhas, sem Streamlit), utils.py
└── cli/           worker, rag-worker (entrada); a CLI de avaliação chega com a SPEC-010
```

Os mesmos seis contextos (`ingestao`, `resposta`, `chat`, `gestao`, `contas`, `perfil`) são pastas no domínio e na aplicação, e a árvore de `tests/dominio/` e `tests/aplicacao/` os espelha (SPEC-034, R16). O contexto diz que capacidade do sistema o módulo atende; a camada diz o papel dele. A ordem entre contextos, de cima para baixo (cada um importa só os de baixo): no domínio, `gestao` → `chat | perfil | contas` → `resposta` → `ingestao` → `taxonomia`; na aplicação, `chat` → os demais, independentes entre si.

As dependências apontam para dentro. O import-linter tem 16 contratos e falha o build se uma regra quebrar (RNF01):

- camadas: as dependências apontam para o núcleo;
- o núcleo não importa SDK externo;
- interface e CLIs só chamam casos de uso, sem adaptadores nem portas;
- só a composição lê o `.env`, e só ela importa adaptador;
- adaptadores independentes entre si;
- sem ciclos entre módulos irmãos, e a ordem dos contextos no domínio e na aplicação;
- Streamlit só na interface;
- a interface não executa trabalho do worker;
- a interface pergunta por `Perguntar`, que confere a permissão do projeto;
- o modelo local só no adaptador;
- o modo multiagente não usa framework de agentes nem o modo simples (salvo o `fluxo`, que cai nele).

As guardas de `tests/arquitetura/` conferem o que o import-linter não alcança: tamanho de módulo, classe e função (400, 200 e 60 linhas), `__init__` que só reexporta, `README.md` em todo pacote, docstring em todo módulo, símbolo privado que não sai do módulo e `utils` com escopo. As exceções ficam numa catraca com motivo; hoje são só as três funções de `app/utils.py` com um chamador cada (R17). O relatório `docs/arquitetura/revisao-2026.md` traz as regras R1 a R17 e o antes e o depois. O ADR-0032 (Proposto) registra os contextos e as regras como decisão de arquitetura.

A lista vigente está em `pyproject.toml`.

**Para o Cap. 4:** a separação entre núcleo e entradas justifica avaliar exatamente o caminho que o usuário usa. Também permite testar o núcleo com adaptadores falsos, sem rede.

## 4. O caminho de uma pergunta

**Antes do `responder`:** o caso de uso `Perguntar` confere a permissão do projeto e monta o escopo da conversa. O `responder` não confere a permissão, para a avaliação seguir o mesmo caminho.

**No modo agêntico** (o núcleo; `MODO_MULTIAGENTE=on`), dentro do teto de 9 chamadas:

1. **Reescrita:** com histórico, a pergunta é reescrita como autônoma (1 chamada). Sem histórico, como na avaliação, não há reescrita.
2. **Orquestrador:** lê a pergunta como dado e devolve o plano em JSON: que especialistas acionar, subperguntas, se usa o mapa e a linha do tempo, e o risco. Não escolhe repositório (1 chamada).
3. **Ferramentas de leitura, sem LLM:** busca por classe com k vagas por especialista, só abaixo do limiar do perfil. O mapa e a linha do tempo entram como contexto, fora da evidência. O ramo nomeado e a regra de ramos em andamento valem aqui.
4. **Sem evidência:** o compositor diz que não achou e pode ensinar o geral com `[geral]`. O registro marca abstenção.
5. **Especialistas em paralelo:** até 4 (código e mapa; documentação; porquê com a linha do tempo; autoria). Cada um lê só a sua classe e cita os trechos.
6. **Compositor:** junta as partes numa resposta didática, com `[n]` e `[geral]`.
7. **Verificador:** confere cada afirmação contra os trechos citados e pode pedir uma revalidação dirigida a um especialista (até 2 chamadas).
8. **Regras fixas no núcleo, sem LLM:**
   - renumera as citações contra o que os agentes leram (RF12);
   - anexa os autores pelo handle (RF13);
   - sugere quem trabalhou na área na abstenção;
   - mascara segredos (RF18);
   - registra a consulta e as etapas (RF16).

**Queda para o modo simples:** plano inválido ou falha de todos os especialistas levam ao modo simples, registrado como `simples-por-falha`. A falha de um especialista tira só a parte dele. A falha do verificador entrega a resposta como `nao-verificada`.

**Modo simples:** busca única no escopo e uma chamada de resposta, mais a reescrita.

**Contagem típica:** 5 chamadas sem histórico; 2 sem evidência (orquestrador e compositor).

O Chroma devolve distância, não similaridade. Com espaço cosseno, similaridade = 1 − distância. O limiar do perfil é de distância; o semeado (0,40) saiu de poucas consultas e precisa ser recalibrado fora do golden.

**Para o Cap. 4:** cada peça tem um motivo, e a SPEC-047 o documenta. O teto de 9 controla custo e latência. A divisão por classe instancia a taxonomia. O verificador e a renumeração sustentam a fidelidade. O `[geral]` separa o conhecimento da Fábrica do conhecimento do modelo.

## 5. Ingestão em camadas

| Camada | Conteúdo | Onde | Refaz quando |
|---|---|---|---|
| Bruta | Clones com todos os ramos do remoto, JSON de issues e PRs, mapa SHA → login dos autores, documentos enviados | Disco | Nova sincronização, de forma incremental |
| Prata | `Ativo`s classificados, com segredos mascarados e autores pelo handle; ativos de autoria (A5), mapa do repositório (A1) e linha do tempo (A3) | Memória do worker, durante o job | Muda o filtro, a regra de classificação ou de ramos |
| Índice | Chunks e embeddings | Chroma | Muda o chunking (refaz a partir da bruta) ou o embedder (collection nova) |

- **GitHub consultado uma vez:** reprocessar (`--reprocessar`) lê só a camada bruta.
- **Filtro de ruído:** `node_modules`, ambientes virtuais, `build` e `dist`, lockfiles, minificados, binários, migrations geradas e arquivos acima de um teto.
- **Filtro de segredos (RF18):** padrões de credencial mascarados antes do embedding. A contagem por repositório é um achado do diagnóstico.
- **Ramos (ADR-0027):**
  - entram o principal (`main`, `master`), a integração (`dev`, `develop`, `development`) e os 5 ramos em andamento de commit mais recente;
  - o resto sai do índice (expurgo);
  - os commits vêm de todos os ramos;
  - versões iguais de um arquivo em vários ramos são embeddadas uma vez (blob deduplicado).
- **Incremental (RF03, SPEC-015):** diferença por chunk contra a collection; issues e PRs pelo `updatedAt`.
- **Sem checkpoint:** reindexar recomeça do zero. O progresso gravado (SPEC-029) serve para acompanhar, não para retomar. Não afirme retomada no texto.
- **Nunca misture configurações:** embeddings ou chunkings diferentes na mesma collection contaminam a comparação.
- **Chunking:** até 2.048 tokens. A estratégia se justifica pela literatura, sem experimento próprio. No estudo de 864 configurações (arXiv 2605.04763), janela deslizante e cAST (arXiv 2506.15655) ficam na fronteira de Pareto entre custo e qualidade. São preprints: confira antes de citar. Issues e PRs: um ativo por thread, com título e número repetidos em cada chunk.

## 6. Índice vetorial

- **Uma collection por repositório.** Resolveu o estouro de RAM do filtro por metadado num índice HNSW grande. Os documentos ficam numa collection própria, filtrada pelo vínculo com o projeto.
- **Nome com a configuração:** o nome da collection inclui o embedder e a revisão dos pesos. Trocar de embedder cria collection nova.
- **Metadados de cada chunk:** projeto, repositório, classe, `tipo_fonte` (`codigo`, `mapa`, `doc`, `documento`, `issue`, `pr`, `commit`, `linha-do-tempo`, `autoria`), caminho e linhas ou número, SHA, ramos, `em_andamento`, blob, autores e data. Eles permitem a configuração sem A3 (filtro de classe), o resultado por tipo de fonte e as referências do golden no nível do ativo.
- **Distância:** espaço cosseno explícito, com vetores normalizados. Vetor truncado e não renormalizado muda o ranking sem nenhum erro visível.
- **HNSW:** parâmetros congelados e registrados em todas as configurações.

## 7. Catálogo e registro

O esquema fica no núcleo, em migrações SQL versionadas.

| Tabelas | Guardam | Requisitos |
|---|---|---|
| `projetos`, `projetos_usuarios` | Projeto, visibilidade e membros do projeto restrito | RF01, RF11 |
| `repositorios`, `repositorios_ramos` | Repositórios, todos os ramos do remoto com ponta, classe e se estão no índice, e a marca de pausa | RF02, RF03 |
| `documentos`, `documentos_versoes`, `documentos_projetos` | Documento enviado, classe A2 ou A4, versões e vínculos | RF04 |
| `jobs` | Pedido, tipo, estado, progresso, contagens e erros; o e-mail de quem pediu, como auditoria do admin | RF02, RNF02 |
| `perfis` | Versões (só INSERT): mapa de modelos por papel, temperatura, top-k, limiar e política | RF09, RF10 |
| `usuarios` | E-mail, papel, ativo e versão do termo aceita | RF11, RNF04 |
| `conversas`, `mensagens` | Escopo fixo e histórico | RF06 |
| `consultas`, `consultas_etapas` | Uma linha por pergunta e uma por chamada ao LLM (`avaliacao.md` e `requisitos.md`, RF16) | RF16, RNF03 |
| `feedback` | Voto e comentário mascarado, ligados à consulta | RF17 |

A autoria não tem tabela: fica no metadado `autores` dos chunks, nos ativos A5 do Chroma e no mapa SHA → login da camada bruta. A tabela `consultas` existe desde o primeiro dia: sem ela não há KM B4, nem latência e custo medidos.

## 8. Interface e papéis

- **Páginas:** o chat, com as conversas na barra lateral, e, para o admin, Configurações (projetos, repositórios com o inventário, documentos, sincronização, resposta, modelos, usuários e painel). As convenções estão em `docs/arquitetura/interface.md` (SPEC-030).
- **Identidade e papel:** o `st.login` dá o e-mail, a tabela `usuarios` dá o papel, e o `st.navigation` mostra as páginas por papel. O caso de uso confere o papel de novo, porque esconder a página não é controle de acesso.
- **Modo desenvolvedor:** o admin vê cada passo da pergunta num depurador ao lado do chat. O rastro fica só na sessão.
- **Reexecução:** o Streamlit reexecuta o script a cada interação. Estado vai para `st.session_state`, recursos pesados para `st.cache_resource`; nada de tarefa longa no processo da interface.
- **Saída do LLM:** o Streamlit escapa HTML por padrão. Não ligue `unsafe_allow_html` para renderizar respostas. Diagrama mermaid inválido é exibido como código.

## 9. Entrega e testes

- **Docker Compose:** app e worker como serviços da mesma imagem; a avaliação como comando avulso. O volume `dados` guarda o bruto, o Chroma e o SQLite; o volume `modelos`, os pesos do embedder. O `.env` é montado só para leitura e não entra na imagem.
- **HTTPS:** obrigatório se bolsistas usarem o sistema, porque o login com Google não aceita endereço público sem HTTPS (RNF10). Depende do servidor da Fábrica, que a SPEC-049 dimensiona.
- **Testes:** o núcleo é testado com adaptadores falsos em memória, sem rede; os adaptadores reais, em testes de integração marcados à parte (`-m integracao`). Os testes de domínio e de aplicação ficam nas pastas dos contextos, e `tests/arquitetura/` guarda as regras de projeto. Vale como argumento no Cap. 4.
