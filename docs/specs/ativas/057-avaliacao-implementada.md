# SPEC-057: Avaliação implementada contra saídas falsas: golden, rodada congelada, métricas sem juiz e com juiz, relatório de uso

- **Status:** Em andamento (2026-11-22)
- **Tipo:** feat
- **Requisitos:** RF08, RF19, RNF03, RNF09; toca RF16 (origem da consulta) e RF17 (leitura dos votos no relatório de uso)
- **CBBs (KM):** A4, B3, B4 (provisório), B5, Avaliação
- **ADRs relacionados:** ADR-0003, ADR-0004, ADR-0005, ADR-0028, [ADR-0025](../../adr/0025-modo-multiagente-implementacao-propria.md), [ADR-0026](../../adr/0026-resposta-aberta-com-atribuicao-de-origem.md) e [ADR-0035](../../adr/0035-juiz-ragas-llama-na-groq.md) (Propostos)
- **Depende de:** — (as pendências "Gerador final igual entre as configurações" e "Juiz do RAGAS" fecharam no `/plano`, em 2026-11-22)
- **Marco:** Avaliação (cerca de 2026-12-05, a confirmar com o orientador)
- **Branch:** `feat/057-avaliacao-implementada`
- **PR:** #67

## Objetivo

Todo o código da avaliação fica pronto e testado contra saídas falsas, para que a rodada real (SPEC-058) comece logo depois do fechamento do formulário, por volta de 2026-12-01. Entram a leitura e a validação do golden, a CLI que roda as quatro configurações pelo mesmo `responder` do app, as métricas sem juiz, as métricas com o juiz do RAGAS e o relatório de uso do estudo naturalístico.

Absorve as antigas SPEC-004 (golden), 010 (modo avaliação), 031 (métricas sem juiz) e 011 (métricas com juiz), abandonadas no roadmap de 2026-11-22 (segundo). Os detalhes que continuam valendo estão nelas e nas pendências citadas abaixo.

### A avaliação tem dois resultados

| Resultado | Instrumento | Onde |
| --- | --- | --- |
| Naturalístico | Questionário aos membros da Fábrica (fora do software) e registros de uso (`consultas` e `feedback`) da versão de teste em 12 projetos | O relatório de uso desta spec, rodado sobre a cópia da SPEC-058 |
| Técnico | Golden de 50 perguntas do autor em dois projetos, Painel e Fabroku: 12 de A1, 12 de A2, 16 de A3, 5 de A5 e 5 de abstenção | A rodada e as métricas desta spec, rodadas na SPEC-058 |

### Configurações (uma rodada, sem repetições)

| Configuração | Índice consultado | Gerador da resposta final | Papel no texto (guia de conceitos, seção 6.1) |
| --- | --- | --- | --- |
| Base | Nenhum, nem o mapa | O primário do papel compositor da versão do perfil, numa chamada | Piso de referência |
| RAG agêntico | Projeto da pergunta, todas as classes | O compositor | O artefato avaliado |
| Agêntico sem A3 | Projeto da pergunta, sem o especialista do porquê, sem a classe A3 (issues, PRs, commits e a linha do tempo) e sem a revalidação A3 | O compositor | Resultado central: ablação da classe Decisão e do seu caminho, com os fatores confundidos |
| Cruzado | As perguntas do Painel vão ao escopo do Fabroku, e as do Fabroku ao do Painel, com os documentos do outro projeto | O compositor | Controle negativo: segregação (KM B3) e abstenção |

O resultado central é a diferença entre o RAG agêntico e o sem A3 nas perguntas de A3.

### Como o RAGAS entra

O RAGAS trata o RAG agêntico como caixa-preta. Para cada pergunta, recebe a pergunta, a resposta final, os contextos (os trechos de todos os especialistas mais o contexto fixo: mapa e linha do tempo) e a resposta de referência do golden. O juiz julga a resposta final, não cada agente. O que é de cada agente (recuperação, abstenção, custo por papel) vem das métricas sem juiz.

| Métrica | O juiz compara | Configurações |
| --- | --- | --- |
| Fidelidade | Resposta tratada × contextos | As três com índice, só nas respostas que não se abstiveram |
| Correção factual (F1) | Resposta × referência do golden | As quatro, nas 45 perguntas com referência |

## Fora do escopo

- Rodar a avaliação contra o índice real, a cópia dos dados do teste e a coleta dos resultados (SPEC-058).
- Repetições da rodada e a dispersão entre elas (decisão do humano; limitação do RF19 declarada na SPEC-058).
- Calibrar o limiar: vale o do perfil atual, declarado como limitação.
- Métricas por CBB (SPEC-012, primeiro corte).
- Context precision, context recall e relevância da resposta (motivos na antiga SPEC-011).
- Bloquear jobs durante a rodada: o congelamento é conferido, não imposto.
- Testes estatísticos: os resultados são descritivos.
- Escrever ou corrigir perguntas do golden; a spec só lê, valida e aponta.
- Traduzir os prompts do RAGAS para o português (ADR-0035).

## Pronto quando

- [x] **Leitura do golden.** O esquema fica no núcleo. A leitura do JSONL recusa linha fora dele, `id` repetido e categoria desconhecida, apontando a linha. Ela aceita `ramo`, `esperado` e `diretorio` opcional no ativo de autoria, e resolve o SHA curto por prefixo contra o catálogo, recusando prefixo ambíguo. O golden do humano sai de `docs/eval/golden.jsonl` para `avaliacao/golden.jsonl` e passa na leitura, com a distribuição por projeto e por categoria (teste).
- [x] **Validador contra o catálogo.** Um comando confere cada ativo de referência contra o catálogo do índice: caminho em algum ramo, issue, PR, commit por prefixo, período da linha do tempo e diretório de autoria. Com `esperado = fora_do_indice`, o ativo do ramo pode faltar (teste com catálogo falso).
- [x] **CLI de avaliação.** Um comando roda as quatro configurações acima, uma vez, pelo mesmo `responder` do app, com histórico vazio, a versão do perfil fixada e sem fallback entre modelos (RF19, ADR-0028). Ele aplica a regra do sem A3 e a troca de escopo do Cruzado da tabela; a Base não recebe índice nem mapa e gera com o primário do compositor (teste com gerador falso).
- [x] **Congelamento conferido.** A rodada não começa com job pendente ou em execução. Ela grava no início e confere no fim os SHAs de cada repositório, o escopo de documentos (id, versão e hash) e a versão do perfil, e uma divergência a marca como inválida. O limiar do perfil fica registrado, e o texto da política vai para o registro se não for vazio (teste).
- [x] **Registro da rodada (RNF03).** Grava o SHA do commit do código avaliado, os SHAs e os ramos indexados com a classe, a data de coleta das issues e dos PRs, os repositórios do escopo de cada pergunta, a versão do perfil e o mapa papel → modelo, o hash das instruções de cada configuração, as versões das bibliotecas e os parâmetros do HNSW (teste).
- [x] **Saídas guardadas e retomada.** Ficam guardados a resposta bruta, os trechos recuperados por agente, o plano e as etapas. O mapa e a linha do tempo, quando entram como contexto fixo, ficam separados dos trechos. Uma pergunta que falha por cota ou sobrecarga fica pendente e é refeita na execução seguinte, com os mesmos modelos. `--estimar` mostra as chamadas previstas por modelo (teste).
- [x] **Origem e contexto fixo da consulta.** Cada consulta grava a origem, chat ou avaliação, e as da avaliação ficam fora do painel de uso. O contexto fixo (mapa e linha do tempo) vai para uma coluna própria, separado dos trechos recuperados (pendência "Mapa no registro da consulta"; teste).
- [x] **Métricas sem juiz.** São calculadas das saídas guardadas, sem chamar o LLM nem o Chroma (teste com saídas falsas):
  - Recall@k e MRR no nível do ativo, por configuração e por categoria. Qualquer versão do mesmo caminho conta como acerto. A linha do tempo conta pela presença no contexto fixo. A autoria conta com algum ativo A5 do repositório ou, havendo `diretorio`, do diretório. O tamanho efetivo do conjunto recuperado vai ao lado.
  - Taxa de abstenção correta separada pela origem (`limiar` e `modelo`; `politica` não conta como acerto nem como erro), nas perguntas de abstenção, no Cruzado e nos casos com `esperado`: `fora_do_indice` acerta com o aviso, e `em_andamento`, com o rótulo. Ao lado, a abstenção nas perguntas respondíveis.
  - O campo `esperado` prevalece sobre a categoria na pontuação.
  - Latência média e p95, chamadas ao LLM e tokens por configuração e por papel (`consultas_etapas`).
- [x] **Juiz do RAGAS.** O RAGAS fica fixado no lock (ADR-0004). O juiz é o `groq:openai/gpt-oss-120b` (revisão do ADR-0035 na tarefa 12), fora do mapa de papéis da rodada, com temperatura 0 e os prompts da versão fixada, e os três ficam registrados (ADR-0035; teste que recusa juiz igual a algum papel). Antes do juiz da fidelidade, saem as frases com `[geral]`, o bloco mermaid e as notas fixas de ramo que o núcleo acrescenta, e o relatório registra quanto saiu de cada resposta. O juiz recebe os trechos de todos os agentes mais o contexto fixo (teste).
- [x] **Relatório.** Traz a fidelidade nas configurações com contexto e a correção factual nas quatro, no total e por categoria, com o RAG agêntico contra o sem A3 nas perguntas de A3 em destaque. Os julgamentos ficam em cache por pergunta, resposta, contexto e versão do juiz; recalcular o relatório não chama o LLM (teste).
- [x] **Relatório de uso do estudo naturalístico.** Um comando lê uma cópia do `catalogo.db` num período, só para leitura, e traz as consultas de origem chat por projeto, os usuários distintos pelo pseudônimo, a abstenção por origem, as respostas avaliadas e a taxa de votos positivos. Não mostra o texto das perguntas nem dos comentários (RNF04, decisão da SPEC-013; teste com banco falso).
- [x] O `docs/arquitetura/dados.md` registra o golden, as rodadas, os julgamentos e os relatórios (pendência "`dados.md` e a avaliação"). A CLI só lê o Chroma (contrato do import-linter), `uv run lint-imports` passa (RNF01) e os testes passam.

Mudanças no `/plano`: a tabela de configurações ganhou o gerador da Base e a linha do tempo saiu do sem A3 (decisões do humano, abaixo); a seção "Como o RAGAS entra" é nova; o critério da origem passou a cobrir o contexto fixo em `consultas`, que fecha a pendência "Mapa no registro da consulta" com a mesma migração; o critério do juiz nomeia o modelo e o ADR-0035; as notas fixas de ramo que saem antes da fidelidade incluem os avisos do ramo nomeado, que também são texto do núcleo; a abstenção nas perguntas respondíveis entra ao lado da correta, porque sem ela um sistema que sempre se abstém acertaria tudo.

## Plano

### Decisões tomadas no `/plano` (humano, 2026-11-22)

| Pendência | Decisão |
| --- | --- |
| Gerador final igual entre as configurações | A Base gera com o primário do papel compositor da versão do perfil da rodada, com a temperatura do perfil. A diferença para o agêntico fica só na arquitetura |
| Linha do tempo na ablação (revista) | A linha do tempo sai junto com o especialista do porquê no sem A3, como diz o guia (seção 6.1): ela é classe A3 e é feita de títulos de PRs e issues. A decisão anterior de 22/11 ("fica") muda; a pendência registra a troca |
| Juiz do RAGAS | `groq:llama-3.3-70b-versatile`, o melhor modelo da Groq que a rodada não usa, de outra família que os papéis; plano B: `gemini:gemini-3.1-flash-lite`. ADR-0035 Proposto. A Mistral, escolhida antes, saiu porque a API é paga |

Decididos pelo agente, para o humano ajustar na aprovação:

- **Prompt da Base:** responder em português sobre os projetos da Fábrica, sem acesso aos repositórios, sem citação, e abrir com `SEM_EVIDENCIA` quando não souber. Assim a Base também tem abstenção medida (origem `modelo`). A Base só existe na avaliação: o `Perguntar` não expõe a variante, e o chat continua com a regra do RF12.
- **Correção factual:** as 5 perguntas de abstenção, de referência vazia, ficam fora e são medidas só pela abstenção correta. A resposta que se absteve não vai ao juiz e conta 0. O relatório mostra a média com elas e só nas respondidas.
- **Fidelidade:** só nas respostas que não se abstiveram e têm contexto. O tratamento (`[geral]`, mermaid e notas) vale só antes da fidelidade, como decidido; a correção factual julga a resposta inteira.
- **MRR:** a posição é a do conjunto registrado (os especialistas na ordem do plano, cada um por distância), só nos trechos recuperados. A referência contada pela presença no contexto fixo (a linha do tempo) não entra no MRR, e o relatório declara isso.
- **Sem A3 no fluxo:** o orquestrador recebe uma variante das instruções com três agentes e sem a marca de histórico; o plano que ainda trouxer o porquê perde a tarefa; a revalidação do porquê é ignorada; a queda para o modo simples busca sem os tipos da classe A3. O hash das instruções muda com a variante e fica registrado.

### Arquitetura

O caso de uso da avaliação chama o `Responder`, nunca um caminho paralelo (RF19). O `Responder` ganha dois parâmetros, ambos com o valor do chat como padrão: a **variante** (completa, sem índice, sem raciocínio) e a **origem** (chat, avaliação). Ganha também o método `rastrear`, que devolve a resposta e a `Consulta` registrada. O `__call__` do chat passa a chamá-lo e devolve só a resposta.

```mermaid
flowchart LR
    G[avaliacao/golden.jsonl] --> V[ValidarGolden]
    I[(Chroma, só leitura)] --> V
    G --> R[RodarAvaliacao]
    R -->|variante, escopo, versão do perfil, sem fallback| RE[Responder.rastrear]
    RE --> I
    RE --> C[(consultas, origem avaliação)]
    R --> S[(dados/avaliacao/rodada/saidas.jsonl)]
    S --> M[métricas sem juiz]
    S --> J[Julgar: tratamento, cache, RAGAS]
    J --> JJ[(julgamentos.jsonl)]
    M --> REL[relatório .md e .json]
    JJ --> REL
    U[(cópia do catalogo.db)] --> USO[relatório de uso]
```

### Pacotes e módulos

| Camada | Módulo | O que faz | RF, métrica |
| --- | --- | --- | --- |
| Domínio | `dominio/avaliacao/golden.py` | Esquema (`PerguntaGolden`, `AtivoReferencia`, `Categoria`, `Esperado`), leitura do JSONL com erro por linha, resolução do SHA por prefixo | RF08 |
| Domínio | `dominio/avaliacao/catalogo.py` | O catálogo do índice para o validador: caminhos por ramo, issues, PRs, commits, períodos da linha do tempo e diretórios de autoria | RF08 |
| Domínio | `dominio/avaliacao/rodada.py` | `Configuracao`, `Congelamento`, `RegistroRodada`, `Saida` e a situação da rodada | RF19, RNF03 |
| Domínio | `dominio/avaliacao/referencias.py` | Se um trecho acerta um ativo de referência, com as regras do recall | Recall@k, MRR |
| Domínio | `dominio/avaliacao/metricas.py` | Recall@k, MRR, abstenção correta, latência, chamadas e tokens | KM B5, B3, A4; RNF09 |
| Domínio | `dominio/avaliacao/tratamento.py` | O que sai antes da fidelidade e quanto saiu | Fidelidade |
| Domínio | `dominio/avaliacao/uso.py` | Agregação do relatório de uso, sem texto | KM B5, insumo de B6 e B1 |
| Domínio | `dominio/resposta/agentes/variante.py` | `Variante` e o que cada uma tira: agentes, tipos de fonte, linha do tempo | RF19 |
| Domínio | `dominio/resposta/consulta.py` | `OrigemConsulta`; `Consulta` com `origem`, `contexto` e `notas` | RF16, RNF03 |
| Portas | `portas/avaliacao.py` | `ArmazemAvaliacao` (golden, registro, saídas, julgamentos, relatórios), `Juiz`, `Ambiente` (commit, bibliotecas, data de coleta), `LeituraUso` | — |
| Aplicação | `aplicacao/resposta/base.py` | `EstrategiaBase`: uma chamada, sem busca, com o modelo do compositor | Base |
| Aplicação | `aplicacao/resposta/` (responder, fluxo, simples, ferramentas, prompts do orquestrador) | Variante, origem, contexto fixo, notas e `rastrear` | RF19 |
| Aplicação | `aplicacao/avaliacao/golden.py`, `validacao.py` | Carregar e validar o golden contra o índice | RF08 |
| Aplicação | `aplicacao/avaliacao/congelamento.py`, `rodada.py`, `estimativa.py` | Fotografia do índice, registro, execução retomável e estimativa | RF19, RNF03 |
| Aplicação | `aplicacao/avaliacao/julgamento.py` | Tratamento, cache e chamada ao juiz, com a recusa do juiz do mapa | Fidelidade, correção factual |
| Aplicação | `aplicacao/avaliacao/relatorio.py`, `uso.py` | Relatório da rodada em Markdown e JSON; relatório de uso | Cap. 5 |
| Adaptadores | `adaptadores/avaliacao/arquivos.py` | Golden, registro e saídas em JSON e JSONL, no volume | RNF03 |
| Adaptadores | `adaptadores/ragas.py` | `JuizRagas`: Faithfulness e FactualCorrectness (F1) do RAGAS 0.4.3, cliente compatível com a OpenAI apontado para a URL do provedor do juiz (a Groq), temperatura 0, espera entre chamadas e repetição no 429 | ADR-0035 |
| Adaptadores | `adaptadores/sistema/ambiente.py` | SHA do commit (`git rev-parse`), versões das bibliotecas (`importlib.metadata`) e data de coleta das discussões (data do `.discussoes.json`) | RNF03 |
| Adaptadores | `adaptadores/sqlite/uso.py` | Leitura da cópia do banco só para leitura (`mode=ro`), sem migrar, tolerante à falta da coluna `origem` | Relatório de uso |
| Adaptadores | `adaptadores/sqlite/catalogo/consultas.py`, `mappers.py` | Grava `origem` e `contexto`; o painel lista só as de chat | RF16 |
| Composição | `composicao/servicos_avaliacao.py`, `settings.py` | `montar_validacao`, `montar_rodada`, `montar_julgamento`, `montar_relatorio`, `montar_uso`; `RAG_GOLDEN` e `RAG_MODELO_JUIZ` (`groq:` ou `gemini:`, com as chaves que já existem) | RNF05 |
| CLI | `cli/avaliacao.py` (`rag-avaliacao`) | `validar`, `rodar [--estimar]`, `julgar [--estimar]`, `relatorio`, `uso --banco --desde --ate` | RF19 |

Os pacotes novos têm `README.md` e `__init__.py` só com reexportação. Domínio e aplicação ganham o contexto `avaliacao` nos dois lados, como as guardas pedem (R16).

### Dados

- **Migração `025_origem_contexto_consultas.sql`:** `consultas.origem TEXT NOT NULL DEFAULT 'chat'` e `consultas.contexto TEXT`, um JSON com os metadados do mapa e da linha do tempo lidos, no formato de `ativos`. As consultas antigas ficam como chat e sem contexto.
- **Rodada em disco, no volume:** `RAG_DIR_DADOS/avaliacao/<rodada>/`, com `registro.json` (registro e congelamento), `saidas.jsonl` (uma linha por tentativa de configuração e pergunta, com os textos dos trechos e do contexto fixo, que o juiz precisa), `julgamentos.jsonl` (cache) e `relatorio.md` e `relatorio.json`. Não há dado pessoal: o texto dos trechos já vem mascarado, e a autoria aparece pelo handle. A SPEC-058 versiona o relatório e o registro.
- **Golden:** `avaliacao/golden.jsonl`, versionado, com um `README.md` do formato.

### Import-linter

- Camadas da aplicação: `chat | avaliacao` acima de `resposta | ingestao | ...`. No domínio, `avaliacao` acima de `gestao`.
- Contrato novo, **"A avaliação só lê o índice (RF19)":** `aplicacao.avaliacao` e `composicao.servicos_avaliacao` não importam `aplicacao.ingestao` nem `composicao.servicos_worker`, nem indiretamente. Um teste com índice falso que falha em qualquer escrita confere a rodada.
- Contrato novo, **"RAGAS só no adaptador do juiz (ADR-0004, ADR-0035)":** `ragas`, `instructor`, `langchain` e `langchain_core` proibidos no domínio, nas portas, na aplicação, na interface, nas CLIs e na composição.

### Dependência

O `ragas==0.4.3` entra fixado num grupo de dependências `avaliacao`, nos `default-groups` do uv (o `uv sync` local o instala), e fica fora da imagem com `--no-group avaliacao` no `Dockerfile`. A versão é a 0.4.3 (2026-01), e não a 0.4.4, que saiu em 2026-11-14. Ela resolve no Python 3.13 (conferido com `uv pip compile`) e traz cerca de 100 pacotes, entre eles `openai`, `instructor` e `langchain`, só usados pelo adaptador. Não muda a arquitetura: o RAGAS já é o ADR-0004, e o juiz fica atrás de uma porta.

### Como cada critério será verificado

| Critério | Verificação |
| --- | --- |
| Leitura do golden | Testes de recusa (linha fora do esquema, `id` repetido, categoria desconhecida, prefixo ambíguo) e teste sobre `avaliacao/golden.jsonl` com a distribuição 26 Painel e 24 Fabroku, 12, 12, 16, 5 e 5 |
| Validador | Testes com catálogo falso, incluindo o `fora_do_indice`; `rag-avaliacao validar` contra o índice local, se houver |
| CLI de avaliação | Testes com gerador e índice falsos: as quatro configurações, a Base sem busca e sem mapa com o modelo do compositor, o sem A3 sem os tipos A3 nem o porquê, o Cruzado com o escopo e os documentos trocados, sem fallback |
| Congelamento | Testes: recusa com job ativo, divergência de SHA, documento ou perfil marca a rodada inválida, política registrada |
| Registro da rodada | Teste dos campos do `registro.json` com ambiente falso |
| Saídas e retomada | Teste: `ProvedorIndisponivel` deixa a pergunta pendente, e a execução seguinte a refaz com os mesmos modelos; teste do `--estimar` |
| Origem e contexto fixo | Testes do adaptador SQLite, do painel sem as de avaliação e do contexto separado dos trechos nos dois modos |
| Métricas sem juiz | Testes com saídas falsas, um por regra |
| Juiz | Teste da recusa do juiz do mapa; testes do tratamento e do contexto entregue ao juiz falso; um teste `integracao` com o Llama na Groq numa amostra |
| Relatório | Teste: recalcular com o cache completo não chama o juiz |
| Relatório de uso | Testes com banco falso no esquema atual e num anterior à migração 025 |
| Docs e fronteiras | `uv run lint-imports`, `uv run pytest`, leitura do `dados.md` |

### CBBs e requisitos

| Parte | RF ou RNF | CBB (KM) | Métrica do Cap. 5 |
| --- | --- | --- | --- |
| Golden e validador | RF08 | B5 (instrumentado) | Base das métricas por categoria |
| Rodada, congelamento e registro | RF19, RNF03 | Avaliação | Reprodutibilidade declarada |
| Recall@k, MRR | RF08 | B5, B3 | Recuperação por categoria |
| Abstenção correta e Cruzado | RF14 | B3, B5 | Segregação e abstenção |
| Latência, chamadas e tokens | RNF09 | A4 | Custo por pergunta e por papel |
| Fidelidade e correção factual | RF19 | B5; B4 provisório nas perguntas de A3 | Resultado central |
| Origem da consulta e relatório de uso | RF16, RF17 | B5; insumo de B6 e B1 | Resultado naturalístico |

### Riscos

- **Tamanho:** 12 critérios e 15 tarefas, cerca de 15 h. Se faltar tempo antes de cerca de 2026-12-01, o corte natural são as tarefas 12 e 13 (RAGAS e relatório com juiz), que podem virar uma spec própria rodada depois da coleta.
- **RAGAS com a Groq:** a métrica do RAGAS 0.4 pede saída estruturada pelo `instructor`. A tarefa 12 começa com uma chamada real; se o modo de ferramentas falhar no Llama, o adaptador usa o modo JSON do `instructor`.
- **Cota da Groq:** fontes de terceiros falam em cerca de 12 mil tokens por minuto e 100 mil por dia no gratuito; a chamada de fidelidade chega a 15 mil, e a rodada levaria semanas. O valor real está no console (pendência nova). Saídas: o plano Developer (poucos dólares) ou o plano B na Gemini. O julgamento é retomável e mostra o custo antes.
- **A Base não cita fonte:** é exceção ao RF12 só na avaliação, declarada; o chat não tem como pedir a variante.
- **O sem A3 muda as instruções do orquestrador:** é parte da ablação do caminho e fica no hash registrado.
- **O perfil precisa do papel compositor:** a rodada recusa uma versão do perfil sem mapa ou sem o compositor.
- **A cópia do banco de produção** pode não ter a coluna `origem`, se o deploy não acontecer antes do teste: o relatório de uso trata tudo como chat, porque a avaliação roda local.
- **Contexto grande na fidelidade:** os trechos de todos os agentes chegam a cerca de 15 mil tokens por chamada; o Llama 3.3 70B tem 131 mil de contexto.

## Tarefas

Cada tarefa é um commit, com teste quando é código.

- [x] 1. Golden no núcleo: esquema, leitura e resolução do SHA (`dominio/avaliacao/golden.py`), pacotes `avaliacao` no domínio e na aplicação, `git mv` do golden para `avaliacao/` com o `README.md` do formato; testes de recusa e da distribuição do golden do humano
- [x] 2. Validador: catálogo do índice (`dominio/avaliacao/catalogo.py`), `ValidarGolden`, porta e adaptador de arquivos (leitura do golden), composição, `rag-avaliacao validar`, script no `pyproject.toml` e os dois contratos novos do import-linter; testes com catálogo falso
- [x] 3. Registro da consulta: migração 025 (`origem` e `contexto`), `OrigemConsulta`, `Consulta.origem`, `Consulta.contexto` e `Consulta.notas`, o contexto fixo preenchido nos dois modos, `Responder.rastrear` e o painel só com as de chat; testes
- [x] 4. Variante Base: `Variante`, `EstrategiaBase` com o modelo do compositor e o prompt da Base, `Pedido.variante`; testes de que a Base não busca nem lê o mapa
- [x] 5. Variante sem A3: instruções do orquestrador com três agentes, plano filtrado, sem linha do tempo, revalidação do porquê ignorada, queda sem os tipos A3, hash por variante; testes
- [x] 6. Congelamento e registro da rodada: `Congelamento`, `RegistroRodada`, `aplicacao/avaliacao/congelamento.py`, adaptador `sistema/ambiente.py`; testes
- [x] 7. Execução retomável: `RodarAvaliacao` (escopos, Cruzado, usuário de avaliação, saídas, pendentes, conferência no fim), armazém das saídas, `montar_rodada` (multiagente, sem fallback), `rag-avaliacao rodar`; testes com gerador e índice falsos
- [x] 8. Estimativa: `rodar --estimar` com as chamadas previstas e máximas por modelo, só das pendentes; testes
- [x] 9. Métricas de recuperação: `referencias.py` e Recall@k, MRR e tamanho efetivo em `metricas.py`; testes por regra
- [x] 10. Métricas de abstenção e custo: abstenção correta por origem, `esperado`, abstenção nas respondíveis, latência, chamadas e tokens por papel; testes
- [x] 11. Relatório sem juiz: `relatorio.py` em Markdown e JSON, `rag-avaliacao relatorio`, sem LLM nem Chroma; testes
- [x] 12. Juiz: grupo `avaliacao` com o `ragas==0.4.3`, `Dockerfile`, `settings.py` e `.env.example` (`RAG_MODELO_JUIZ`), porta `Juiz`, `adaptadores/ragas.py`, chamada real com o juiz registrada na spec (o `groq:llama-3.3-70b-versatile` saiu da Groq; ficou o `groq:openai/gpt-oss-120b`); teste `integracao`
- [x] 13. Julgamento e relatório com juiz: `tratamento.py`, `julgamento.py` (recusa do juiz do mapa, contextos, cache, `--estimar`), fidelidade e correção factual no relatório com o resultado central em destaque; testes com juiz falso
- [x] 14. Relatório de uso: `adaptadores/sqlite/uso.py`, `dominio/avaliacao/uso.py`, `aplicacao/avaliacao/uso.py`, `rag-avaliacao uso`; testes com banco falso nos dois esquemas
- [x] 15. Docs: `dados.md`, `visao-geral.md`, comandos do `AGENTS.md`, `README.md` dos pacotes, referências da skill (`avaliacao.md`, `decisoes.md`, `SKILL.md`) com a linha do tempo fora do sem A3 e o golden em `avaliacao/`; `uv run lint-imports` e `uv run pytest`

## Verificação

**2026-11-24, commit `c2e4c03`.** Árvore limpa; `uv sync`, `uv run pytest` e `uv run lint-imports`. Todos os critérios são por teste ou comando; nenhum é passo manual.

| Critério | Como | Resultado |
| --- | --- | --- |
| Leitura do golden | `pytest -k golden` (inclui a distribuição do golden do humano em `avaliacao/golden.jsonl`) | Passou: 29 testes |
| Validador contra o catálogo | `pytest -k "catalogo or validar"`; `rag-avaliacao --help` lista `validar` | Passou: 31 testes |
| CLI de avaliação | `pytest -k "base or sem_a3 or variante or cruzado or historico"`; `tests/aplicacao/avaliacao/test_rodada.py` | Passou: 40 testes |
| Congelamento conferido | `pytest -k congel` (`test_congelamento.py`) | Passou: 4 testes |
| Registro da rodada (RNF03) | `pytest -k registro` | Passou: 16 testes |
| Saídas guardadas e retomada | `pytest -k "retom or pendente or estimar or saidas"` | Passou: 25 testes |
| Origem e contexto fixo | `pytest -k "origem or contexto"`; `test_sqlite_consultas.py` | Passou: 34 testes |
| Métricas sem juiz | `pytest -k "recall or mrr or abstencao or latencia or custo"` | Passou: 35 testes |
| Juiz do RAGAS | `pytest -k "juiz or ragas or tratamento or geral or mermaid"`; contrato "RAGAS só no adaptador do juiz"; chamada real registrada na tarefa 12 (`-m integracao` não rodou de novo aqui) | Passou: 24 testes |
| Relatório | `pytest -k "cache or relatorio or central"` | Passou: 8 testes |
| Relatório de uso | `pytest -k uso` (`test_sqlite_uso.py`, banco falso nos dois esquemas) | Passou: 16 testes |
| `dados.md`, contratos e testes | leitura de `docs/arquitetura/dados.md` (golden, rodada, julgamentos, relatório, `consultas.origem`); `lint-imports`; suíte | Passou |

Pastas de avaliação: `tests/dominio/avaliacao` e `tests/aplicacao/avaliacao`, 91 passed; adaptadores da avaliação, 25 passed.

```text
1730 passed, 5 deselected, 5 warnings in 102.55s (0:01:42)

A avaliação só lê o índice (RF19) KEPT
RAGAS só no adaptador do juiz (ADR-0004, ADR-0035) KEPT
Contracts: 18 kept, 0 broken.
```

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- Criada no roadmap de 2026-11-22 (segundo), a pedido do humano, que quis a preparação da avaliação em só duas specs: esta implementa, e a SPEC-058 roda e coleta. Tem 12 critérios, acima dos cerca de 10 da regra, por esse pedido. Se faltar prazo, o corte natural é separar o RAGAS (tarefas 12 e 13).
- Decisões do humano no roadmap, que fecham pendências: o limiar é o do perfil atual, sem calibração separada; o sem A3 tira o especialista do porquê, a classe A3 e a revalidação; `[geral]`, mermaid e a nota de ramo saem antes do juiz da fidelidade; a rodada é única; o golden cobre dois projetos.
- `/plano` (2026-11-22): o humano trocou a decisão do roadmap sobre a linha do tempo. Ela sai do sem A3 com o especialista do porquê, porque só ele a lia e porque ela é classe A3. Fica alinhado ao guia de conceitos (seção 6.1). Na Base, o gerador é o do compositor. O juiz foi primeiro a Mistral, que saiu por ser paga; ficou o `groq:llama-3.3-70b-versatile` (ADR-0035).
- O golden tem duas perguntas de A3 com `esperado` (`painel-a3-008`, `fora_do_indice`; `fabroku-a3-008`, `em_andamento`). Como o `esperado` prevalece, o resultado central fica com 14 perguntas de A3.
- Custo previsto na rodada: cerca de 600 chamadas ao LLM da rodada (Base 1, agêntico cerca de 5, sem A3 cerca de 4, Cruzado cerca de 2, por pergunta) e cerca de 700 do juiz (2 por resposta na fidelidade, 4 na correção factual), com 2 a 3 milhões de tokens.
- Sugestão fora do escopo, da antiga SPEC-031: as falhas do modo agêntico (quedas para o modo simples, respostas sem verificação, revalidações) como descrição do artefato. Os dados ficam nas saídas guardadas.
- RAM: a CLI carrega o embedder, como o app e o worker. A rodada roda com o app e o worker parados. O `relatorio`, o `julgar` e o `uso` não carregam o embedder.
- `/implementar`, tarefa 3: no modo multiagente, o contexto fixo registrado é tudo o que o mapa e a linha do tempo deram, mesmo o chunk que a busca também trouxe; no simples, o mapa já exclui o que a busca trouxe. Assim a linha do tempo conta pela presença no contexto em qualquer caso, e o juiz recebe os dois sem repetir (o julgamento junta sem duplicar).
- `/implementar`, tarefa 3: a classe `Responder` passou de 200 linhas (R7); `_perfil_da_pergunta`, `_cadeias` e `_exigir_mesmo_embedder` viraram funções do módulo. Na tarefa 5, pelo mesmo motivo, `_analisar` saiu da `EstrategiaMultiagente`. Nenhum comportamento mudou.
- `/implementar`, tarefa 4: o `ModoResposta` ganhou `base`, para que o registro diga que a Base respondeu. A chamada única da Base fica no papel `resposta`, com o modelo do compositor.
- `/implementar`, tarefa 7: a `Saida` ficou em `dominio/avaliacao/saida.py`, e não em `rodada.py`, para separar a linha de cada tentativa do registro da rodada. A primeira pendência de cota para a execução, para não gastar a cota nas perguntas seguintes; a falha que não é de cota fica como `erro`, registrada e não refeita. O commit do código registrado leva `+sujo` quando há mudança não commitada.
- `/implementar`, tarefa 9: o recall é a fração dos ativos de referência achados no conjunto registrado inteiro (o k efetivo, que vai ao lado), com os chunks do mesmo arquivo contados como um ativo. O mapa, como a linha do tempo, conta pela presença no contexto fixo e fica fora do MRR (o golden não tem referência de mapa). As perguntas com `esperado` ficam fora do recall e do MRR: são pontuadas pelo aviso ou pelo rótulo.
- `/implementar`, tarefa 10: a abstenção correta é contada por caso (abstenção, Cruzado, `fora_do_indice`, `em_andamento`) e, no caso respondível, `corretas` conta as que não se abstiveram, ao lado. O rótulo do `em_andamento` acerta quando a resposta cita alguma fonte de ramo em andamento (campo `fontes_em_andamento` da saída); o aviso do `fora_do_indice`, quando o registro marca o ramo `fora_do_indice`. O p95 é pelo posto mais próximo.
- `/implementar`, tarefa 12 (2026-11-22): o `ragas==0.4.3` não importa com o `langchain-community` 0.4.2, que tirou um módulo que ele usa; o grupo `avaliacao` fixa também o `langchain-community==0.4.1` (dependência transitiva, motivo em `aprendizados.md`). O adaptador desliga a telemetria do RAGAS (`RAGAS_DO_NOT_TRACK`), que mandaria o uso a um servidor de terceiros. O `groq:llama-3.3-70b-versatile` deu 404: a Groq o tirou da conta. Decisão do humano: o juiz é o `groq:openai/gpt-oss-120b`, e a versão do perfil da rodada (SPEC-058) não pode usá-lo em nenhum papel; revisão no ADR-0035, que segue Proposto. Chamada real, pelo teste `integracao` (`uv run pytest tests/adaptadores/test_ragas.py -m integracao -s`): `juiz=groq:openai/gpt-oss-120b versao={'ragas': '0.4.3', 'temperatura': '0.0', 'prompts': 'dafcad01478401bb'} fiel=1.0 infiel=0.0 correcao=1.0`, em 16 s. O plano B (`gemini:gemini-3.1-flash-lite`) deu o mesmo resultado.
- `/implementar`, tarefa 13: o juiz é recusado se for qualquer modelo das cadeias da versão do perfil da rodada (primários e reservas) ou o modelo do perfil. Na fidelidade, os contextos vão sem repetir texto; a resposta que fica vazia depois do tratamento, ou sem contexto, não vai ao juiz. A falha do juiz que não é de cota fica fora do cache e é tentada de novo na execução seguinte. O relatório usa os julgamentos do juiz mais recente do cache e diz quantos faltam. O `julgar --estimar` conta 2 chamadas por fidelidade e 4 por correção factual, e os tokens pelos caracteres (4 por token).
