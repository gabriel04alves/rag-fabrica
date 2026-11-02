# SPEC-034: Revisão da arquitetura: módulos por responsabilidade, acoplamento e dependências

- **Status:** Em andamento
- **Tipo:** refactor
- **Requisitos:** RNF01, RNF08
- **CBBs (KM):** A4
- **ADRs relacionados:** ADR-0005, ADR-0016, ADR-0021, ADR-0023, ADR-0025, ADR-0032 (Proposto, tarefa 21)
- **Depende de:** nenhuma; antecipada pelo humano em 2026-11-01, antes da SPEC-004 (era SPEC-011)
- **Marco:** Complementos (indispensável para o humano; antecipada para antes da rodada)
- **Branch:** `refactor/034-revisao-arquitetura`
- **PR:** [#53](https://github.com/gabriel04alves/rag-fabrica/pull/53), em rascunho

## Objetivo

A arquitetura fica **interpretável**: quem abre `src/rag_fabrica/` entende o sistema pela árvore, sem ler código. A leitura tem três níveis:

1. a **camada** (domínio, portas, aplicação, adaptadores, composição, interface);
2. o **contexto**, isto é, a capacidade do sistema (ingestão, resposta, chat, gestão, contas, perfil), com os mesmos nomes no domínio e na aplicação;
3. o **módulo**, pequeno e explicável numa frase, que o README da pasta lista.

A entrega não muda o comportamento. Pedido do humano no roadmap de 2026-10-21, confirmado como indispensável no de 2026-10-30 (segundo) e antecipado e ampliado no `/plano` de 2026-11-01.

Para isso:

1. **Arquivos grandes viram pastas** de módulos menores, cada um com uma responsabilidade: o adaptador SQLite, o GitHub, os documentos, a composição, as portas, o domínio de `modelos.py` e `agentes.py`, a camada prata, os documentos da aplicação, os prompts do multiagente, a interface e as tabelas do app.
2. **Contextos nomeados.** O domínio e a aplicação, hoje planos (19 e 30 módulos), passam a ter os seis contextos como pastas. Um contrato do import-linter diz a ordem entre eles, e a árvore dos testes os espelha.
3. **Convenção de nomes.** O domínio e os conceitos do TCC ficam em português. Os papéis técnicos consagrados (`database`, `client`, `queries`, `mappers`, `settings`, `factories`, `prompts`, `components`, `formatters`, `utils`) ficam em inglês, para seguir o vocabulário comum de engenharia. A estrutura é híbrida, escolhida pelo humano entre três (seção "Estrutura avaliada").
4. **Regras de projeto conferidas por teste.** Tamanho de módulo, classe e função, responsabilidade, docstring, forma dos pacotes, símbolo privado, ciclos e direção das dependências. As exceções ficam numa lista que só pode encolher (catraca).
5. **Menos acoplamento.** Somem os ciclos do domínio, o multiagente deixa de importar auxiliares do modo simples, nenhum módulo importa privado de outro e os casos de uso dependem da porta mais estreita.
6. **Funções legíveis.** As orquestrações longas viram passos nomeados, na mesma ordem de hoje.
7. **Dependências revisadas** e **documentação atualizada a cada tarefa**, no mesmo commit.

O que mudou no `/plano` (2026-11-01):

- **Primeira versão:** o levantamento achou dois ciclos no domínio, o multiagente preso ao `simples.py`, um privado importado de outro módulo, seis funções acima de 60 linhas e `pandas` e `altair` sem declaração.
- **Segunda versão,** pedida pelo humano: regras de projeto, catraca, fases de execução, estrutura esperada e documentação por tarefa.
- **Terceira versão,** pedida pelo humano: arquivos transformados em pastas de módulos explicáveis, nomes técnicos em inglês e uma arquitetura interpretável pela árvore. Entram os contextos no domínio e na aplicação, a convenção de nomes, a docstring obrigatória, os pacotes da interface e dos documentos, os prompts do multiagente e o espelho dos testes. O `Projeto` sai de `dominio/jobs.py`, onde estava fora de lugar.
- **Quarta versão,** pedida pelo humano: avaliar uma estrutura por padrões de projeto (components, domain, infra, view) e permitir `utils` e `helpers`. Com o trade-off levantado, o humano escolheu a estrutura híbrida: as camadas ficam com os nomes de hoje, e dentro delas entram os padrões em inglês. Na interface, `components/` e `formatters/`; `utils` e `helpers` são permitidos com escopo (R17).
- A nota "se passar de dez critérios, dividir em duas" foi trocada por fases numa spec só, com corte no fim de qualquer fase (aprovado pelo humano na segunda versão).

## Fora do escopo

- Mudar comportamento, interface, layout, esquema do SQLite, collections, prompts, `INSTRUCOES` ou hashes. Um defeito achado vira sugestão nesta spec ou um `/hotfix`.
- Trocar a arquitetura de portas e adaptadores, a stack ou o banco (exigiriam ADR). Os contextos organizam a mesma arquitetura; não criam camada nova.
- Renomear as camadas (`dominio`, `portas`, `aplicacao`, `adaptadores`, `composicao`, `app`, `cli`) ou pastas existentes só por idioma (`migracoes/`, `app_pages/`). Elas estão nos ADRs, no import-linter e no texto.
- Renomear classes e funções públicas usadas fora do módulo. Só módulos e pastas mudam; um privado que passa a ser compartilhado perde o `_`.
- Mudar construtor de caso de uso, de adaptador ou de serviço, ou os fakes dos testes. A segregação da porta `Catalogo` é só de tipo.
- Mudar o conteúdo dos testes, além do que o critério "Em toda a entrega" permite. Mover arquivo de teste é permitido: só `git mv`.
- Dividir as páginas de `app/app_pages/` em vários arquivos; nelas, só extração de função no mesmo arquivo.
- Expor o núcleo por API (SPEC-035) e otimizar desempenho (os dados da SPEC-049 viram sugestão).
- Ferramenta de análise nova como dependência. A medida e os testes de arquitetura usam `ast` e o `grimp`, que já vem com o import-linter.

## Pronto quando

Agrupados pela fase que os fecha.

**Fase 0, guardas**

- [x] O relatório `docs/arquitetura/revisao-2026.md` traz a convenção de nomes, as regras de projeto e, antes e depois, as linhas por módulo, as funções e classes acima do teto, as importações entre pacotes e contextos, os ciclos e as dependências, com a decisão de cada ponto. Os números saem de `scripts/medir_arquitetura.py`.
- [x] `tests/arquitetura/` confere as regras R5 a R15. As exceções ficam numa lista com motivo, que cada fase encolhe, e um teste falha se uma exceção listada já não é necessária. No fim, a lista só tem exceções permanentes justificadas no relatório.

**Fase 1, domínio**

- [x] O domínio fica organizado nos seis contextos e no `taxonomia.py`, na raiz. Os detalhes:
  - `modelos.py` (439 linhas) se divide em `repositorio`, `captura`, `fontes`, `ativo` e `chunk` (ingestão) e em `trecho`, `resposta` e `consulta` (resposta);
  - `agentes.py` (241) vira o pacote `resposta/agentes/`;
  - o `Projeto` sai de `jobs.py` para `gestao/projetos.py`;
  - não fica ciclo nem `TYPE_CHECKING`;
  - `from rag_fabrica.dominio import X` continua valendo.

**Fase 2, portas**

- [x] As portas (`portas/__init__.py`, 608) ficam em módulos por área. O `Catalogo` passa a ser a soma de quatro portas estreitas, e cada caso de uso anota a porta mais estreita que usa. `from rag_fabrica.portas import X` continua valendo.

**Fase 3, adaptadores**

- [x] Os adaptadores ficam por tecnologia:
  - `sqlite/` por agregado, com `database.py` e `mappers.py`; o `CatalogoSqlite` é composto das partes que implementam as portas estreitas, e `registrar_consulta` vira passos;
  - `github/` com `client.py`, `queries.py`, `mappers.py` e um módulo por adaptador;
  - `documentos/` com o extrator e o armazém;
  - `sistema/` com relógio, memória do processo e pseudônimo;
  - `modelos.py` passa a se chamar `provedores.py`, e `local.py`, `embedder_local.py`.

**Fase 4, aplicação**

- [x] A aplicação fica organizada nos seis contextos, com `acesso.py` e `segredos.py`, que são transversais, na raiz. Um contrato do import-linter fixa a ordem entre os contextos, e a interface não importa `aplicacao.ingestao` nem `aplicacao.resposta`.
- [x] No contexto da resposta, os auxiliares comuns saem do `simples.py` para `recuperacao.py`, `saida.py` e `estrategia.py`, e o multiagente só importa `simples` em `fluxo.py`, para a queda. O `Responder` e o fluxo multiagente ficam com a orquestração em passos, e o registro da consulta sai para `registro_consulta.py`. Os prompts do multiagente (332 linhas) viram o pacote `prompts/`, com um módulo por papel.
- [x] A camada prata (`ativos.py`, 412) vira pacote, e o `Ingerir` vira passos. Os documentos (`documentos.py`, 336) viram pacote. `_da_pessoa` passa a ser `acesso.conversa_da_pessoa`, e `identificacao` e `nome_colecao` vão para `ingestao/colecoes.py`.

**Fases 5 e 6, composição e interface**

- [x] A composição (`composicao.py`, 655) vira pacote, com `settings.py`, `login.py`, `factories.py`, `servicos_app.py` e `servicos_worker.py`, e `montar_app` vira montagens por área. Os nomes que o app e a CLI usam continuam valendo.
- [x] Na interface (a camada de view), `interface.py` (235) vira `app/components/`, com as peças reutilizáveis do Streamlit, e `tabelas.py` (401) vira `app/formatters/`, com a transformação dos dados em linhas e rótulos de exibição, sem Streamlit. As funções genéricas vão para `app/utils.py`, e `painel_ingestao` (71 linhas) vira funções no mesmo arquivo. O que as páginas desenham não muda.

**Fase 7, fechamento**

- [x] Contratos novos do import-linter (RNF01), cada um com um teste de quebra em `tests/test_fronteiras.py`:
  - sem ciclos entre módulos irmãos;
  - ordem dos contextos no domínio e na aplicação;
  - adaptadores independentes entre si e importados só pela composição;
  - interface e CLIs sem importar portas, `aplicacao.ingestao` e `aplicacao.resposta`;
  - multiagente sem o modo simples, salvo o `fluxo`.
- [x] Os testes de domínio e de aplicação ficam nas pastas dos contextos (`tests/dominio/<contexto>/`, `tests/aplicacao/<contexto>/`), movidos só com `git mv`.
- [x] Dependências:
  - o relatório confere o uso de cada uma, e a sem uso sai;
  - `pandas` e `altair` passam a ser declaradas com o piso da versão do lock;
  - o `uv.lock` é atualizado e `uv sync --locked` passa;
  - as bibliotecas críticas continuam importando (RNF08).

**Em toda a entrega**

- [x] `uv run pytest` e `uv run lint-imports` passam no fim de cada tarefa. Nos testes que já existiam, só pode mudar:
  - import;
  - caminho de módulo ou de arquivo, inclusive dentro de uma asserção que só compara caminhos (testes de fronteira);
  - o alvo de `monkeypatch` ou de chamada (módulo e nome) de um símbolo que mudou de lugar ou perdeu o `_`;
  - o lugar do arquivo de teste.

  Nenhuma asserção de comportamento muda. Os testes novos são só os de `tests/arquitetura/` e os dos contratos novos. O `/verificar` lê o diff de `tests/` linha a linha.
- [x] Cada tarefa atualiza, no mesmo commit, os documentos que citam o que ela mexe (tabela "Documentação por tarefa"). No fim:
  - `visao-geral.md` traz o mapa dos contextos e as regras;
  - um `grep` dos caminhos antigos não acha nada nos documentos vivos (`visao-geral.md`, `rag-agentico.md`, `modelos.md`, `interface.md`, READMEs dos pacotes, `AGENTS.md` e `references/arquitetura.md` da skill).
- [x] Passo manual: o app e o `rag-worker` sobem pelo Compose e respondem uma pergunta com fonte clicável, com `MODO_MULTIAGENTE` ligado e desligado.

## Plano

### Rastreio

| Parte | Requisito | CBB (KM) | Métrica |
| --- | --- | --- | --- |
| Contextos, pastas, regras de projeto e contratos | RNF01 (portas e adaptadores conferidos pelo import-linter) | KM A4 (o artefato como plataforma de KM, mantida e descrita) | Linhas por módulo, funções e classes acima do teto, ciclos e contratos, antes e depois |
| Revisão das dependências | RNF08 (stack declarada e reprodutível) | KM A4 | Dependências com uso conferido; `uv sync --locked` |
| Sem mudança de comportamento | RF19 e RNF03 (a rodada usa o mesmo `responder`) | — | Suíte inteira sem mudança de asserção de comportamento; hashes das `INSTRUCOES` iguais |

A entrega não mexe em métrica da avaliação. Antecipada, ela entra antes da rodada: o commit avaliado já é o código revisado. O mapa dos contextos rende uma figura do Cap. 4.

### Estrutura avaliada

O humano pediu uma estrutura por padrões de projeto (components, domain, infra, view). Três foram comparadas no `/plano`, com os números do código:

| Opção | Estrutura | Custo | Por que não, ou por que sim |
| --- | --- | --- | --- |
| **A. Híbrida (escolhida)** | Camadas como hoje; dentro delas, padrões em inglês | O do plano | As camadas já são o padrão Ports & Adapters (ADR-0005) em português e batem 1:1 com o texto do TCC e com os ADRs. O papel de cada camada no vocabulário comum: `dominio` (domain), `portas` (ports), `aplicacao` (application), `adaptadores` (adapters, a infraestrutura), `composicao` (composition root), `app` (view, com `components/` e `formatters/`) |
| B. Camadas em inglês | `domain/`, `ports/`, `application/`, `adapters/` ou `infra/`, `bootstrap/`, `ui/` | Cerca de 627 linhas de import em 183 arquivos, 29 linhas de contrato, 10 documentos vivos, a skill e o texto | Os 5 ADRs que citam as pastas e o texto deixam de bater com o código; `infra` vem de outra escola (DDD/Clean) e confunde ao lado de `ports` e `adapters`; os contextos dariam caminhos com dois idiomas (`domain/ingestao/`) |
| C. Módulos por funcionalidade | `modulos/<contexto>/{domain, application, infra}` mais `shared/` | Toda a árvore, acima das 12 h, e um ADR (muda a arquitetura) | As portas são compartilhadas entre contextos (`IndiceVetorial`, `Catalogo`, `Gerador`), e o SQLite e o Chroma servem a todos; quase tudo cairia em `shared/`, e o acoplamento só mudaria de nome |

A tabela vai para o relatório como decisão registrada. A figura do Cap. 4 pode mostrar o nome do padrão ao lado de cada camada.

### Contextos

Os mesmos seis nomes no domínio e na aplicação. O contexto diz que capacidade do sistema o módulo atende; a camada diz o papel dele na arquitetura.

| Contexto | O que guarda | Requisitos | Quem usa |
| --- | --- | --- | --- |
| `ingestao` | Do repositório e do documento ao índice: camada bruta, prata (ativos e classes), chunks, autoria, inventário da organização, sincronização incremental, segredos mascarados | RF02, RF03, RF04, RF13, RF15, RF18 | Só o worker (RF02) |
| `resposta` | Da pergunta à resposta registrada: busca, limiar, abstenção, citação, modo simples e multiagente, ramo nomeado, prompts, chamadas ao LLM | RF06, RF07, RF10, RF12, RF14, RF19 | O chat pelo `Perguntar` e a CLI de avaliação |
| `chat` | A conversa do usuário: escopo fixo, histórico, feedback | RF06, RF17 | O app |
| `gestao` | O que o admin opera: repositórios, projetos e permissão, inventário, jobs e progresso, sincronização, documentos enviados, painel de uso | RF01 a RF04, RF16, ADR-0016 | O app (admin) e o worker |
| `contas` | Usuários, papéis, entrada e consentimento | RF11, RNF04 | O app |
| `perfil` | Configuração versionada: parâmetros da resposta, política e mapa de modelos por papel | RF09, RF10 | O app (admin) e a resposta, pela porta `Perfis` |

A ordem entre eles, conferida por contrato (R16), lê-se de baixo para cima. No domínio, o contexto de cima pode importar o de baixo, nunca o contrário:

```text
dominio:    gestao
            chat | perfil | contas      (independentes entre si)
            resposta
            ingestao
            taxonomia.py                (o constructo do TCC, na raiz)

aplicacao:  chat
            resposta | ingestao | gestao | contas | perfil   (independentes entre si)
            acesso.py, segredos.py      (transversais, na raiz)
```

A ordem foi tirada das importações de hoje, medidas no `/plano`. Uma importação legítima que a contrarie, achada na tarefa, vira camada explícita no contrato e linha no relatório, nunca exceção silenciosa.

### Convenção de nomes

| # | Regra | Exemplos |
| --- | --- | --- |
| N1 | Camadas, contextos, entidades, casos de uso e agregados em português, no vocabulário da spec, do glossário e dos ADRs | `dominio/`, `ingestao/`, `repositorio.py`, `consultas.py`, `Responder`, `Ingerir` |
| N2 | Papéis técnicos consagrados em inglês, porque são o vocabulário comum de engenharia e o leitor os reconhece sem glossário | `database.py` (conexão e migrações), `client.py` (cliente HTTP ou GraphQL), `queries.py` (texto SQL ou GraphQL), `mappers.py` (linha ou nó ↔ entidade), `settings.py` (leitura da configuração), `factories.py` (fábricas de adaptadores), `components/` (peças reutilizáveis da interface), `formatters/` (dados → texto e linhas de exibição), `utils.py` e `helpers.py` (R17), `prompts/`, `scripts/` |
| N3 | O nome diz a responsabilidade. Proibidos: `comum`, `misc`, `geral`, `modelos` ambíguo (entidade ou LLM?). `utils` e `helpers` só com o escopo da R17 | `dominio/modelos.py` sai; `adaptadores/modelos.py` passa a ser `provedores.py` |
| N4 | Nome existente só muda quando o módulo é dividido, é ambíguo ou não diz a tecnologia. Não se renomeia só por idioma | `migracoes/`, `app_pages/`, `prompt.py` e `servicos.py` ficam; `local.py` passa a ser `embedder_local.py` |
| N5 | Adaptador tem o nome da tecnologia com que fala; quando tem mais de uma peça, vira pasta com o nome dela | `sqlite/`, `github/`, `chroma.py`, `git.py`, `gemini.py`, `openai_compativel.py` |
| N6 | Classes e funções mantêm os nomes de hoje (fora do escopo); as novas seguem o idioma do módulo | `ClienteGraphQL` em `client.py`; `montar_ativos` em `ativos/montagem.py` |

### Regras de projeto

Valem para esta entrega e para todo código novo depois dela. O relatório as registra, e a seção "Regras de arquitetura" de `visao-geral.md` passa a citá-las.

| # | Regra | Por quê | Conferida por |
| --- | --- | --- | --- |
| R1 | Dependências apontam para o núcleo: `app` e `cli` → `composicao` → `adaptadores` → `aplicacao` → `portas` → `dominio` (ADR-0005) | Trocar tecnologia é trocar adaptador (RNF01) | Contrato de camadas (já existe) |
| R2 | A composição é o único ponto que conhece adaptador concreto, e só `composicao/settings.py` lê `.env` e ambiente | Raiz de composição única; segredos não saem dali (RNF05) | Contrato `protected` (novo); `test_segredos.py` |
| R3 | Adaptadores não se importam entre si | Um adaptador cai sem levar outro | Contrato `independence` (novo) |
| R4 | Interface e CLIs importam só a aplicação (menos `ingestao` e `resposta`), o domínio e a composição | Elas chamam casos de uso; a resposta passa pelo `Perguntar` (ADR-0016), e o trabalho longo passa pela fila (RF02) | Contratos `forbidden` |
| R5 | Sem ciclo entre módulos irmãos, nem disfarçado por `TYPE_CHECKING` no núcleo | Ciclo é responsabilidade mal cortada | Contrato `acyclic_siblings`; `tests/arquitetura/` |
| R6 | Um módulo, uma responsabilidade, que cabe numa frase do README da pasta | O leitor acha o código pelo nome | `tests/arquitetura/` (R12); revisão no `/verificar` |
| R7 | Módulo com alvo de 300 linhas e teto de 400; classe com teto de 200; função ou método com alvo de 40 e teto de 60 | Cabe numa leitura; o teto de 400 é o do roadmap de 2026-10-30 | `tests/arquitetura/`, com catraca |
| R8 | Símbolo com `_` não sai do módulo; o que é compartilhado é público, no módulo da sua responsabilidade | O privado pode mudar sem aviso | `tests/arquitetura/` (só `src/`) |
| R9 | `__init__.py` de pacote só tem docstring, imports e `__all__`, e o `__all__` lista exatamente o que ele reexporta | API pública num lugar só; nenhuma lógica escondida no `__init__` | `tests/arquitetura/` |
| R10 | Todo pacote tem `__init__.py` | O import-linter só confere pacotes com `__init__.py` (aprendizados, 2026-10-18) | `tests/arquitetura/` |
| R11 | Portas são `Protocol`s estreitos, por papel, e quem usa várias recebe a soma. Entidades são `dataclass`. O caso de uso recebe as dependências pelo construtor | Segregação de interface; teste com fake | Revisão; tipo anotado nos casos de uso |
| R12 | Todo pacote tem um `README.md` com uma linha por módulo e subpacote | A documentação acompanha a divisão | `tests/arquitetura/` |
| R13 | Mover não muda texto: prompt, `INSTRUCOES`, SQL, GraphQL e mensagens ao usuário mudam de arquivo sem mudar de conteúdo | A rodada e os hashes registrados continuam valendo (RNF03) | Testes de hash; suíte sem mudança de asserção |
| R14 | Todo módulo começa com uma docstring de uma ou duas frases: o que ele faz e, quando houver, o requisito ou ADR | O módulo se explica sozinho | `tests/arquitetura/` |
| R15 | Pasta com até cerca de 12 módulos; acima disso, um subcontexto | A pasta continua legível | `tests/arquitetura/`, com catraca |
| R16 | Contextos com os mesmos nomes no domínio e na aplicação e na ordem da seção "Contextos" | A árvore conta a arquitetura | Contratos `layers` com `containers`; `tests/arquitetura/` |
| R17 | `utils.py` e `helpers.py` só dentro de um pacote, nunca na raiz de uma camada; só com funções genéricas, que não importam domínio, portas nem aplicação; e só com o que 2 ou mais módulos do pacote usam | Padrão comum, sem virar gaveta de tudo, que é o risco conhecido do nome | `tests/arquitetura/` |

Exceções permanentes previstas: nenhuma. Se uma aparecer, o motivo vai para a catraca e para o relatório.

### Estado de partida

Medido no `/plano` com `ast` e `grimp` (2026-11-01, `dev` em `964e358`):

- 14.505 linhas em `src/` e 790 funções, 6 delas acima de 60 linhas;
- domínio plano com 19 módulos e aplicação plana com 30;
- um módulo sem docstring (`adaptadores/relogio.py`);
- 1.383 testes no último registro.

| Módulo | Linhas | Problema |
| --- | --- | --- |
| `adaptadores/sqlite/__init__.py` | 1.211 | Nove classes num arquivo; `CatalogoSqlite` com 373 linhas e quatro agregados; `registrar_consulta` com 95 |
| `composicao.py` | 655 | Configuração, login, fábricas e montagem dos dois processos juntos; `montar_app` com 91 |
| `portas/__init__.py` | 608 | Todas as portas no `__init__`; `Catalogo` com quatro papéis |
| `dominio/modelos.py` | 439 | Da camada bruta à resposta num arquivo; dois ciclos por `TYPE_CHECKING`; nome confunde com LLM |
| `aplicacao/ativos.py` | 412 | Arquivo, discussão, commit, autoria, mapa e linha do tempo juntos |
| `app/tabelas.py` | 401 | Rótulos e tabelas de oito páginas juntos |
| `adaptadores/github.py` | 398 | Cliente, consultas, três adaptadores e conversão juntos |
| `aplicacao/simples.py` | 392 | Estratégia simples e auxiliares que o multiagente usa |
| `aplicacao/responder.py` | 366 | `Responder` com 256 linhas; `__call__` com 105 |
| `aplicacao/documentos.py` | 336 | Dez casos de uso e a validação do formato |
| `aplicacao/multiagente/prompts.py` | 332 | Prompts dos quatro papéis e do verificador num arquivo |
| `aplicacao/ingerir.py` | 310 | `__call__` com 66; `identificacao` e `nome_colecao` usados fora |
| `aplicacao/multiagente/fluxo.py` | 264 | `__call__` com 131 |
| `dominio/agentes.py` | 241 | Papéis, plano, veredito, etapa e marcas juntos |
| `app/interface.py` | 235 | Ícones, campos, navegação, tabela e estados juntos |
| `dominio/jobs.py` | 218 | Guarda também `Projeto` e `Visibilidade` |
| `adaptadores/documentos.py` | 161 | Dois adaptadores (extrator e armazém) |
| `app/app_pages/repositorios.py` | 354 | `painel_ingestao` com 71 linhas |

Acoplamento: ciclos `dominio.modelos` ↔ `agentes` e `modelos` ↔ `inventario`; `multiagente.ferramentas` e `fluxo` importam auxiliares de `simples`; `feedback` importa `conversas._da_pessoa`; `indexacao_documentos` importa do `ingerir`.

O que já está certo:

- os adaptadores não se importam entre si;
- a interface não importa portas nem a resposta;
- a aplicação não tem ciclo;
- a resposta não importa nada da ingestão;
- o README de cada pacote cita cada módulo (só `app/app_pages/` não tem README).

Testado no `/plano` com uma cópia do `pyproject.toml` (os nove contratos atuais e quatro dos novos): 12 passam, e só o de ciclos quebra, nos dois pontos do domínio.

### Estrutura esperada

A árvore inteira de `src/rag_fabrica/` depois da entrega. `*` marca a pasta cujo `__init__.py` só reexporta; o comentário é a linha do README.

```text
src/rag_fabrica/
  dominio/ *
    taxonomia.py            ClasseAtivo: as cinco classes do constructo (ADR-0015)
    ingestao/ *
      repositorio.py        Repositorio: dono e nome, a identidade de um repositório
      inventario.py         LinhaInventario, Ramo e classificar_ramos (ADR-0027)
      captura.py            Arquivo, Captura, Comentario, Discussao, MensagemCommit: a camada bruta
      fontes.py             TipoFonte e Fonte: a origem de um ativo e a citação clicável que ele gera
      ativo.py              Ativo: a unidade da camada prata, com classe e autores
      chunk.py              Chunk, RepositorioIndexado, ResultadoIngestao, Estimativa: o índice
      autoria.py            handle, autores_por_caminho, contribuicoes (RF13)
      diferenca.py          DiferencaIndice: o que a sincronização troca (SPEC-015)
      documentos.py         Documento enviado, formatos e versões (RF04)
    resposta/ *
      trecho.py             Trecho: chunk recuperado com a distância
      resposta.py           Resposta, OrigemAbstencao, Geracao
      consulta.py           Consulta: o que o registro guarda (RF16)
      ramos.py              Ramo nomeado na pergunta (SPEC-044)
      diagramas.py          Segmentos e conferência do mermaid (RF07)
      depuracao.py          EventoDepuracao do modo desenvolvedor
      agentes/ *
        papeis.py           PapelAgente, ESPECIALISTAS, Esforco, Estilo, Risco, ModoResposta
        leitura.py          Leitura tolerante do JSON do modelo
        plano.py            TarefaAgente, Plano, PlanoInvalido
        veredito.py         Veredito, SituacaoVeredito, VereditoInvalido
        etapa.py            Etapa, SituacaoEtapa: uma chamada ao LLM
        marcas.py           MARCA_GERAL e contar_marcas_gerais (ADR-0026)
    chat/ *
      conversa.py           Conversa, Mensagem, PapelMensagem
      feedback.py           Feedback, Voto (RF17)
    gestao/ *
      projetos.py           Projeto, Visibilidade, expostos (ADR-0016; sai de jobs.py)
      jobs.py               TipoJob, StatusJob, Job e as recusas da fila
      progresso.py          EtapaIngestao, ProgressoIngestao (SPEC-029)
      situacao.py           JobEmExecucao, SituacaoDaIngestao: situação do painel (SPEC-049)
      estado.py             EstadoRepositorio da gestão
      sincronizacao.py      AgendaSincronizacao (SPEC-015)
      painel.py             ConsultaRegistrada, Painel (RF16)
    contas/ *
      acesso.py             Papel, Usuario, UsuarioCadastrado e as recusas de AcessoNegado
      consentimento.py      Termo versionado
    perfil/ *
      parametros.py         Perfil, ParametrosPerfil, DISTANCIA_MAXIMA
      modelos.py            MapaModelos, ProvedorGeracao: o mapa papel → cadeia (ADR-0028)
  portas/ *
    coleta.py               Coletor, Historico, Organizacao, Rastreador, Identidades
    indice.py               Vetor, Embedder, IndiceVetorial
    geracao.py              Gerador, ModeloEscolhido, ProvedorIndisponivel, CadeiaModelos, ProvedoresGeracao, Observador
    catalogo.py             CatalogoRepositorios, CatalogoInventario, CatalogoProjetos, RegistroConsultas e Catalogo (a soma)
    perfis.py               Perfis
    agenda.py               Agenda
    fila.py                 Fila
    conversas.py            Conversas, Feedbacks
    usuarios.py             Usuarios, Pseudonimizador
    documentos.py           Documentos, ArmazemDocumentos, Extrator
    relogio.py              Relogio
  aplicacao/
    acesso.py               exigir_admin, exigir_permissao, conversa_da_pessoa (RF11, ADR-0016)
    segredos.py             mascarar e conferir segredos (RF18)
    ingestao/ *
      ingerir.py            Ingerir, em passos; selecionar_ramos
      selecao.py            Quais arquivos entram e com que classe (RF15)
      chunking.py           Ativo → chunks
      colecoes.py           identificacao e nome_colecao (ADR-0003)
      ativos/ *
        montagem.py         montar_ativos, Mascara, ativos de arquivo, discussão e commit
        autoria.py          Ativos da classe A5 (Autoria)
        mapa.py             Mapa do repositório (SPEC-038)
        linha_do_tempo.py   Linha do tempo por período (SPEC-025)
      levantamento.py       Inventário da organização (RF01)
      execucao.py           ExecutarProximoJob: o laço do worker
      reindexacao.py        ReindexarTudo
      remocao.py            RemoverRepositorio
      indexacao_documentos.py  IndexarDocumento, RemoverDocumento
    resposta/ *
      responder.py          Responder: perfil, escopo, reescrita, estratégia, sugestão e registro, em passos
      estrategia.py         Pedido, Registro: o contrato entre o Responder e as estratégias
      recuperacao.py        Busca nos repositórios, limiar, junção dos trechos, ordem cronológica
      saida.py              Citações, abstenção do modelo e recusa da política
      simples.py            EstrategiaSimples: uma busca e uma chamada; a queda do multiagente
      registro_consulta.py  Monta a Consulta do registro (RF16)
      ramos.py              Aviso do ramo nomeado, sem LLM (SPEC-044)
      prompt.py             INSTRUCOES, reescrita, política e montagem do conteúdo
      chamadas.py           Chamadas: teto, etapas e fallback da cadeia (ADR-0025, ADR-0028)
      multiagente/ *
        fluxo.py            EstrategiaMultiagente, em passos: planejar, buscar, especialistas, compor, verificar
        orquestrador.py     O plano
        ferramentas.py      Busca por classe, mapa e linha do tempo
        especialistas.py    Os quatro especialistas em paralelo
        compositor.py       A resposta com [n] e [geral]
        verificador.py      O veredito e a revalidação
        prompts/ *
          orquestrador.py, especialistas.py, compositor.py, verificador.py, trechos.py
    chat/ *
      conversas.py          IniciarConversa, ListarConversas, AbrirConversa, Perguntar
      feedback.py           AvaliarResposta, FeedbackDaConversa
    gestao/ *
      catalogo.py           ListarRepositorios
      repositorios.py       Estado, sincronizar, reindexar, pausar e remover
      projetos.py           ListarProjetos, DefinirAcessoProjeto e a gestão dos projetos
      inventario.py         Inventário na interface
      jobs.py               ListarJobs, PainelDaIngestao, SolicitarIngestao, SolicitarInventario
      sincronizacao.py      Agenda e "sincronizar todos"
      painel.py             PainelDeUso
      documentos/ *
        formato.py          formato_do_arquivo, TAMANHO_MAXIMO, FORMATOS_ACEITOS
        regras.py           Conferências comuns: documento, projeto, fila, descrição
        envio.py            EnviarDocumento, EnviarVersao
        edicao.py           Vincular, Desvincular, EditarDescricao, SolicitarRemocao, Reindexar
        leitura.py          EstadoDocumento, ListarDocumentos, AbrirDocumento, BaixarOriginal
    contas/ *
      usuarios.py           Entrar, RegistrarConsentimento, ListarUsuarios, SalvarUsuario, SemearAdmins
    perfil/ *
      parametros.py         Semente, versão nova, ConfiguracaoResposta, DefinirConfiguracao (sai de perfil.py)
      modelos.py            MapaDeModelos, DefinirModelos, SemearModelos (SPEC-026)
  adaptadores/
    sqlite/ *
      database.py           Banco: conexão, WAL e migrações
      mappers.py            Linha ↔ entidade e os JSON guardados (resposta, progresso, atividades)
      catalogo/ *           As quatro partes do catálogo, uma por porta estreita (R15)
        repositorios.py     RepositoriosSqlite
        inventario.py       InventarioSqlite
        projetos.py         ProjetosSqlite
        consultas.py        ConsultasSqlite, com o registro em passos
        completo.py         CatalogoSqlite: a soma das quatro partes
      perfis.py, agenda.py, usuarios.py, fila.py, conversas.py, feedback.py, documentos.py
      migracoes/            sem mudança
    github/ *
      client.py             ClienteGraphQL, ErroGitHub, URL_GRAPHQL
      queries.py            Textos GraphQL, sem mudar o conteúdo
      mappers.py            Nó do GraphQL → Discussao e Comentario
      organizacao.py        OrganizacaoGitHub
      rastreador.py         RastreadorGitHub e a camada bruta das discussões
      identidades.py        IdentidadesGitHub
    documentos/ *
      extrator.py           ExtratorDocumentos: PDF, DOCX e Markdown
      armazem.py            ArmazemEmDisco
    sistema/ *
      relogio.py            RelogioSistema
      memoria.py            Memória do processo
      pseudonimo.py         PseudonimizadorHmac
    chroma.py               IndiceChroma
    git.py                  ColetorGit
    gemini.py               Gerador e embedder Gemini
    openai_compativel.py    Groq e Ollama
    embedder_local.py       EmbeddingGemma 2 e Harrier em CPU (ADR-0023; era local.py)
    provedores.py           ProvedoresConfigurados: a cadeia por papel (era modelos.py)
  composicao/ *
    settings.py             Configuracao, carregar_configuracao: o único que lê .env e ambiente (RNF05)
    login.py                ModoLogin, usuario_local, segredos_do_login (SPEC-014)
    factories.py            embedder, geradores, provedores e armazéns
    servicos_worker.py      ServicosWorker, montar_worker
    servicos_app.py         ServicosApp, montar_app em montagens por área, FUSO
  app/
    main.py, servidor.py, servicos.py, sessao.py, depurador.py, copiar.py   sem mudança (app/ é a camada de view)
    components/ *           Peças reutilizáveis do Streamlit (era interface.py)
      icones.py             ICONES e o selo [geral]
      campos.py             CAMPOS, rotulo, ESCOLHA(S)
      navegacao.py          Páginas de admin, configuracoes, menu_da_conta
      tabela.py             tabela, colunas_de_data, VAZIO, cores da situação
      estados.py            falha, estado_vazio, confirmar_remocao, aviso_modo_local
    formatters/ *           Dados → linhas e rótulos de exibição, sem Streamlit (era tabelas.py)
      rotulos.py            Rótulos de papel, classe, visibilidade e status
      repositorios.py, jobs.py, documentos.py, projetos.py, painel.py, usuarios.py, conversas.py
    utils.py                Genérico, sem domínio: sem_acento, duracao, faixa_de_data (R17)
    app_pages/              sem mudança de arquivo; README novo
    login/                  sem mudança
  cli/                      sem mudança
scripts/
  medir_arquitetura.py      A medida do relatório
tests/
  arquitetura/              Regras R5 a R16, com a catraca
  dominio/<contexto>/       Espelho do domínio (só git mv)
  aplicacao/<contexto>/     Espelho da aplicação (só git mv)
```

O que a árvore não mostra:

- **Imports que continuam valendo.** `rag_fabrica.dominio`, `portas`, `adaptadores.sqlite`, `adaptadores.github`, `aplicacao.ingestao.ativos` e `composicao` reexportam a API de hoje. `app.interface` (14 imports) e `app.tabelas` (17) passam a ser `app.components` e `app.formatters`. Mudam os imports de módulo que saiu do lugar (por exemplo, `dominio.agentes` passa a ser `dominio.resposta.agentes`, e `aplicacao.ingerir` passa a ser `aplicacao.ingestao.ingerir`). A troca é mecânica, feita por script na tarefa e conferida pela suíte.
- **SQLite.** Cada parte do catálogo implementa uma porta estreita sozinha, sobre o mesmo `Banco`. As migrações continuam achadas por `importlib.resources` sobre o pacote `adaptadores.sqlite`, que não muda.
- **Composição.** `servicos_app` e `servicos_worker` chamam as fábricas pelo módulo (`factories.embedder(config)`), não por um nome importado, para que o `monkeypatch` dos testes alcance.
- **Interface.** O app chama `composicao.montar_app(composicao.carregar_configuracao())` pelo atributo do pacote, então o `monkeypatch` das páginas segue igual. Os caminhos das páginas (`app_pages/chat.py`) são relativos ao script principal e não mudam.
- **Hashes.** `hash_simples`, `hash_instrucoes` e os textos das instruções não mudam. Os testes de hash que já existem conferem.

### Ordem de execução

De dentro para fora, depois das guardas. O núcleo vem primeiro porque tudo depende dele: com o `__init__` reexportando, as camadas de fora mudam pouco a cada passo, e cada fase termina com a suíte e os contratos verdes. Dentro de cada contexto, primeiro se **move** (só `git mv` e imports, sem mexer no código) e depois se **divide**. Assim cada commit faz uma coisa só e o diff se lê.

| Fase | Tarefas | Ataca | Por que nesta ordem | Fecha com |
| --- | --- | --- | --- | --- |
| 0. Guardas | 1, 2 | Medida, convenção, regras, testes de arquitetura com a catraca, README de `app_pages`, docstring do `relogio`, três contratos que já passam | Primeiro trava, depois mexe: nenhum passo seguinte piora o que já está certo | Relatório "antes"; catraca com 6 módulos, 2 classes, 6 funções, 2 pastas acima do limite (`dominio`, `aplicacao`) e as formas de pacote de hoje |
| 1. Domínio | 3, 4 | Contextos, `modelos.py`, `jobs.py`, `agentes.py`, ciclos | Base de tudo; libera os contratos de ciclo e de ordem no domínio | Contratos `acyclic_siblings` e ordem do domínio |
| 2. Portas | 5 | Portas por área, `Catalogo` estreito, anotações | Os adaptadores e a aplicação se dividem contra portas já estreitas | Casos de uso com a porta mais estreita |
| 3. Adaptadores | 6, 7, 8 | SQLite, GitHub, documentos, sistema, nomes | O maior módulo; as partes do SQLite seguem as portas da Fase 2 | Contratos `independence` e `protected` com as pastas novas |
| 4. Aplicação | 9 a 15 | Contextos (mover), acoplamento, `simples`, `Responder`, fluxo e prompts, prata e `Ingerir`, documentos | Depende do domínio e das portas; mover antes de dividir; o `simples` antes do `Responder` e do fluxo, que importam dele | Contratos de ordem da aplicação, da interface e do multiagente |
| 5. Composição | 16 | `composicao/` | Importa tudo; dividi-la por último evita refazer os imports dela | Catraca sem `composicao` |
| 6. Interface | 17 | `components/`, `formatters/`, `utils.py`, `painel_ingestao` | Só a borda; não afeta o núcleo | Catraca só com exceções permanentes |
| 7. Fechamento | 18, 19, 20 | Espelho dos testes, dependências, relatório final e conferência dos documentos | Mede e documenta o resultado de tudo | Todos os critérios |

### Como os testes preservam a arquitetura

Quatro camadas de proteção, todas no `uv run pytest`:

1. **Contratos do import-linter** (`pyproject.toml`), conferidos por `test_contratos_passam`:

   | Contrato | Tipo | Regra | Hoje |
   | --- | --- | --- | --- |
   | Camadas (já existe) | `layers` | R1 | Passa |
   | Os nove contratos de hoje | `forbidden` | RNF01, RNF05, RF02, ADR-0016, ADR-0023, ADR-0025 | Passam; os que citam `aplicacao.ingerir`, `levantamento`, `execucao`, `remocao`, `indexacao_documentos`, `reindexacao` e `responder` passam a citar `aplicacao.ingestao` e `aplicacao.resposta` |
   | Sem ciclos entre irmãos (`dominio`, `portas`, `aplicacao`, `adaptadores`, `app`) | `acyclic_siblings` | R5 | Quebra no domínio; passa depois da tarefa 3 |
   | Ordem dos contextos no domínio | `layers` com `containers = ["rag_fabrica.dominio"]` | R16 | Entra na tarefa 3 |
   | Ordem dos contextos na aplicação | `layers` com `containers = ["rag_fabrica.aplicacao"]` | R16 | Entra na tarefa 9 |
   | Adaptadores independentes | `independence` | R3 | Passa |
   | Adaptadores só pela composição | `protected` | R2 | Passa |
   | Interface e CLIs sem portas, `aplicacao.ingestao` e `aplicacao.resposta` | `forbidden` | R4 | Passa |
   | Multiagente sem o modo simples, salvo o `fluxo` | `forbidden` | Acoplamento | Quebra hoje; passa depois da tarefa 11 |

   Cada contrato novo ganha um teste de quebra em `test_fronteiras.py`, no padrão dos que existem: copia o pacote para `tmp_path`, planta um infrator e espera a falha. Assim também é pego um contrato que deixa de valer por erro de configuração.
2. **Testes de arquitetura** (`tests/arquitetura/`, novos, só com `ast` e `pathlib`):

   | Teste | Regra | Catraca inicial |
   | --- | --- | --- |
   | `test_tamanho_dos_modulos`, `_das_classes`, `_das_funcoes` | R7 | 6 módulos, 2 classes (`CatalogoSqlite`, `Responder`) e 6 funções. Falha se algo novo passa do teto e se uma exceção listada já cabe nele |
   | `test_tamanho_das_pastas` | R15 | `dominio/` (19) e `aplicacao/` (30) |
   | `test_init_so_reexporta`, `test_all_coerente` | R9 | `portas/__init__.py`, `adaptadores/sqlite/__init__.py` |
   | `test_privado_nao_sai_do_modulo` | R8 | `aplicacao/feedback.py → conversas._da_pessoa` |
   | `test_sem_type_checking_no_nucleo` | R5 | `dominio/modelos.py` |
   | `test_todo_pacote_tem_init`, `test_todo_pacote_tem_readme`, `test_readme_cita_cada_modulo` | R10, R12 | Nenhuma, depois do README de `app_pages` |
   | `test_todo_modulo_tem_docstring` | R14 | Nenhuma, depois da docstring do `relogio` |
   | `test_nomes_proibidos` | N3 | `dominio/modelos.py`, `adaptadores/modelos.py` |
   | `test_contextos_espelhados` | R16 | Entra na tarefa 9, quando os dois lados existem |
   | `test_utils_com_escopo` | R17 | Nenhuma: hoje não há `utils` nem `helpers` |

3. **A suíte de comportamento**, sem mudança de asserção de comportamento. É ela que prova que a divisão não mudou o que o sistema faz: o `responder`, a ingestão, o SQLite, a interface pelo `AppTest` e os hashes das instruções.
4. **A leitura do diff de `tests/`** no `/verificar`, contra a tabela abaixo. As mudanças já mapeadas:

   | Teste | Muda | Tarefa |
   | --- | --- | --- |
   | Imports de `dominio.modelos`, `dominio.agentes` (45 linhas), `dominio.jobs` e de cada módulo da aplicação que vai para um contexto (`aplicacao.ingerir`, 21; `responder`, 20; `prompt`, 24; e os demais) | Caminho do módulo, por script | 3, 4, 9 |
   | `test_fronteiras.py`: código plantado e mensagem esperada que citam `aplicacao.ingerir` e `aplicacao.responder`; conjuntos esperados `{"aplicacao/execucao.py"}` e `{"aplicacao/indexacao_documentos.py"}`; arquivos que definem o método (`portas/__init__.py`, `adaptadores/sqlite/__init__.py`) | Só o caminho dentro da asserção | 5, 6, 9 |
   | `test_segredos.py`; filtros de nome de modelo em `test_composicao.py` | `composicao.py` passa a ser `composicao/settings.py` ou o pacote `composicao/`; `parent.name != "adaptadores"` passa a ser "dentro de `adaptadores/`" | 16, 8 |
   | `test_composicao.py` | `composicao._embedder` → `composicao.factories.embedder`; `composicao._fila` → `composicao.servicos_worker.fila`; `monkeypatch` de `github.URL_GRAPHQL` → `github.client.URL_GRAPHQL` | 16, 7 |
   | `adaptadores/test_documentos.py` | `monkeypatch` de `documentos.MAXIMO_XML` → `documentos.extrator.MAXIMO_XML` | 8 |
   | `test_em_andamento_resposta.py` | `_resposta`, `_resposta_json` de `adaptadores.sqlite` → `adaptadores.sqlite.mappers` | 6 |
   | Imports de `app.interface` e `app.tabelas` nos testes da interface | `app.components`, `app.formatters` ou `app.utils` | 17 |
   | `tests/dominio/*`, `tests/aplicacao/*` | Lugar do arquivo, por `git mv` | 18 |

Cada tarefa roda `uv run pytest` e `uv run lint-imports` antes do commit, e a catraca perde as exceções que a tarefa resolveu. Se um teste existente pedir mudança fora dessa lista, a tarefa para e a mudança vai para "Desvios e notas" antes de seguir.

### Documentação por tarefa

A documentação muda junto com o código, no mesmo commit. O `test_readme_cita_cada_modulo` e o `test_todo_modulo_tem_docstring` impedem o README e a docstring de ficarem para trás. O relatório ganha, a cada fase, a linha "depois" dela.

| Tarefa | Documentos |
| --- | --- |
| 1, 2 | `revisao-2026.md` (convenção, regras, antes); `app/app_pages/README.md` (novo); `AGENTS.md` (comando da medida, `tests/arquitetura/` e as convenções N1 a N6 em "Idioma e estilo") |
| 3, 4 | `dominio/README.md` e os READMEs dos contextos (novos); `visao-geral.md` (linha `dominio/` e o mapa dos contextos, que nasce aqui) |
| 5 | `portas/README.md`; `visao-geral.md` (linha `portas/`) |
| 6, 7, 8 | `adaptadores/README.md`, `adaptadores/sqlite/README.md` e os READMEs de `github/`, `documentos/` e `sistema/` (novos); `visao-geral.md` (linha `adaptadores/`) |
| 9 a 15 | `aplicacao/README.md` e os READMEs dos contextos, de `ativos/`, `documentos/`, `multiagente/` e `prompts/`; `visao-geral.md` (linha `aplicacao/`, "Fluxo de uma pergunta", "Modo multiagente", "Documentos enviados", "Gestão dos repositórios"); `rag-agentico.md` e `modelos.md` (apontamentos de código) |
| 16 | `composicao/README.md` (novo); `src/rag_fabrica/README.md`; `visao-geral.md` (linha da composição); `AGENTS.md` (regra do `.env` cita `composicao/settings.py`); `docker/README.md`, se citar o caminho |
| 17 | `app/README.md` e os READMEs de `components/` e `formatters/`; `interface.md` (que hoje cita `app/interface.py` como lugar das peças que se repetem) |
| 18 | `tests/README.md`, se existir, ou a seção de testes do relatório |
| 19 | `revisao-2026.md` (dependências) |
| 20 | `revisao-2026.md` (depois, decisões, exceções); `visao-geral.md` ("Regras de arquitetura" com R1 a R16 e o diagrama de pacotes por contexto); `references/arquitetura.md` da skill; `grep` final dos caminhos antigos; `aprendizados.md`, se surgir armadilha |

Specs finalizadas e abandonadas, ADRs e `docs/contexto/` não se reescrevem: citam os caminhos da época.

### Dependências

| Dependência | Uso | Decisão prevista |
| --- | --- | --- |
| `chromadb` | `adaptadores/chroma.py` | Fica |
| `google-genai` | `adaptadores/gemini.py` (geração e `RAG_EMBEDDER=gemini`) | Fica |
| `pypdf` | `adaptadores/documentos/extrator.py` | Fica |
| `python-dotenv` | `composicao/settings.py` | Fica |
| `sentence-transformers`, `torch` | `adaptadores/embedder_local.py` | Ficam |
| `torchvision` | Sem import direto; o processador do EmbeddingGemma 2 o exige | Fica, com o comentário que já existe |
| `streamlit[auth]` | Interface; o extra traz o `authlib` do `st.login` | Fica |
| `pandas`, `altair` | Importadas direto em `app/interface` e `app_pages/painel.py`, mas só presentes como dependência do Streamlit | Passam a ser declaradas, com o piso do lock (`pandas>=3.0.6`, `altair>=6.3.0`). Já estão no ambiente; declarar evita que uma versão nova do Streamlit as tire sem aviso |
| `import-linter`, `pytest` (dev) | CI | Ficam; o `grimp` da medida vem com o import-linter |

Os contratos que citam `torch`, `transformers` e `sentence_transformers` continuam iguais; o caminho do adaptador muda, a regra não.

### Verificação de cada critério

| Critério | Como |
| --- | --- |
| Relatório | `uv run python scripts/medir_arquitetura.py` antes e depois, com a saída no relatório |
| Regras de projeto | `uv run pytest tests/arquitetura -v`; a lista de exceções no fim |
| Domínio, portas, adaptadores, aplicação, composição, interface | `tree src/rag_fabrica` comparada com "Estrutura esperada"; `grep` de `streamlit` em `app/formatters/` (não pode haver); `grep` de `dominio.modelos`, `_da_pessoa`, `TYPE_CHECKING` e de `simples` em `multiagente/`; a suíte |
| Contratos | `uv run lint-imports`; os testes de quebra |
| Espelho dos testes | `tree tests`; `git log --follow` num teste movido |
| Dependências | `uv lock`; `uv sync --locked`; um `python -c` que importa `chromadb`, `google.genai`, `pypdf`, `dotenv`, `sentence_transformers`, `torch`, `torchvision`, `streamlit`, `authlib`, `pandas` e `altair` |
| Testes | `uv run pytest`; `git diff dev -M -- tests/` lido linha a linha contra a tabela de mudanças previstas |
| Documentação | `grep` dos caminhos antigos nos documentos vivos; os testes de README e docstring |
| Passo manual | `docker compose -f docker/compose.yaml up --build -d` e uma pergunta no chat com `MODO_MULTIAGENTE` ligado e desligado |

### Riscos

| Risco | Mitigação |
| --- | --- |
| Tempo: cerca de 12 h, quase todas as horas de desenvolvimento que restam, antes do golden e da rodada | Corte no fim de qualquer fase: o que fica pronto é coerente (suíte verde, documentos em dia, catraca com o que sobrou). As fases que faltarem viram sugestão. Mínimo útil: Fases 0 a 3, cerca de 5 h. O humano decide o corte no fim de cada fase |
| Mover módulos quebra imports em lugares não óbvios (strings de caminho, `importlib`, páginas do Streamlit) | Mover por script com `git mv` e substituição de import; `grep` das strings `rag_fabrica.` e `app_pages/`; suíte a cada tarefa |
| A ordem dos contextos não bate com uma importação legítima | O contrato é escrito a partir da medida; a importação vira camada explícita e linha no relatório, decidida com o humano se mudar a figura |
| Extrair passos do `Responder` e do fluxo multiagente muda comportamento sem querer | Só extração de método, na mesma ordem e com os mesmos argumentos; a suíte do `responder` e do multiagente roda a cada passo; nenhum texto de regra muda |
| `monkeypatch` num nome reexportado não alcança quem chama pelo módulo novo | Chamada pelo módulo (`factories.embedder`); o teste falha alto se o alvo errar (sem rede, sem pesos) |
| Import circular em tempo de execução ao dividir domínio e portas | Ordem dos imports nos `__init__`; contrato de ciclos; suíte a cada tarefa |
| As migrações deixam de ser achadas | `importlib.resources` sobre o pacote, que não muda; os testes de SQLite migram um banco novo |
| A anotação estreita num caso de uso esconde um método que ele usa | O tipo é só anotação; o fake e o `CatalogoSqlite` continuam completos; a revisão confere cada anotação contra os métodos chamados |
| A entrega toca quase todos os arquivos e conflita com outra branch | Nenhuma branch nem PR aberto em 2026-11-01; a 048 e a 052 começam depois do merge |
| Teste novo de arquitetura frágil | Só `ast` e caminhos; mensagens que dizem a regra e o arquivo; a catraca aceita motivo escrito |
| A figura da arquitetura no Cap. 4 fica desatualizada | O mapa dos contextos nasce em `visao-geral.md` na tarefa 3 e é revisto na 20; o texto usa esse mapa |

## Tarefas

Cada tarefa é um commit, com o código, os testes que mudam de caminho e os documentos da tabela "Documentação por tarefa". Antes de cada commit, `uv run pytest` e `uv run lint-imports` passam, e a catraca perde as exceções que a tarefa resolveu. No fim de cada fase, o humano decide se segue ou corta.

**Fase 0, guardas**

- [x] 1. Medida: `scripts/medir_arquitetura.py` e `docs/arquitetura/revisao-2026.md` com a convenção N1 a N6, as regras R1 a R16 e o retrato de antes
- [x] 2. Testes de arquitetura em `tests/arquitetura/` com a catraca do estado de hoje; `app/app_pages/README.md`; docstring do `relogio`; contratos `independence`, `protected` e interface sem portas, com os testes de quebra

**Fase 1, domínio**

- [x] 3. Domínio em contextos: `modelos.py` dividido, `Projeto` fora de `jobs.py`, progresso e estado em módulos próprios, `perfil.py` em `perfil/`, imports por script; contratos `acyclic_siblings` e ordem do domínio, com os testes de quebra; mapa dos contextos em `visao-geral.md`
- [x] 4. `dominio/resposta/agentes/` em pacote: papéis, leitura, plano, veredito, etapa e marcas

**Fase 2, portas**

- [x] 5. `portas/` em módulos por área; `Catalogo` como soma de quatro portas estreitas; casos de uso anotados com a porta mais estreita

**Fase 3, adaptadores**

- [x] 6. `adaptadores/sqlite/` por agregado, com `database.py`, `mappers.py`, o `CatalogoSqlite` composto e `registrar_consulta` em passos
- [x] 7. `adaptadores/github/` com `client.py`, `queries.py`, `mappers.py` e um módulo por adaptador
- [x] 8. `adaptadores/documentos/` e `adaptadores/sistema/`; `modelos.py` → `provedores.py`; `local.py` → `embedder_local.py`

**Fase 4, aplicação**

- [x] 9. Aplicação em contextos, só movendo (`git mv` e imports por script); contratos de ordem da aplicação e da interface atualizados, com os testes de quebra; `test_contextos_espelhados`
- [x] 10. Acoplamento pequeno: `acesso.conversa_da_pessoa` e `ingestao/colecoes.py` (o `perfil.py` → `perfil/parametros.py` já saiu na tarefa 9)
- [x] 11. `resposta/recuperacao.py`, `saida.py` e `estrategia.py` saem do `simples`; contrato do multiagente com o teste de quebra
- [x] 12. `Responder` em passos; `registro_consulta.py`; o aviso do ramo para `resposta/ramos.py`
- [x] 13. Fluxo multiagente em passos; `multiagente/prompts/` com um módulo por papel
- [x] 14. `ingestao/ativos/` em pacote; `Ingerir.__call__` em passos
- [x] 15. `gestao/documentos/` em pacote

**Fase 5, composição**

- [x] 16. `composicao/` em pacote; `montar_app` em montagens por área

**Fase 6, interface**

- [x] 17. `app/components/` (de `interface.py`), `app/formatters/` (de `tabelas.py`) e `app/utils.py`; `painel_ingestao` em funções

**Fase 7, fechamento**

- [x] 18. Testes de domínio e de aplicação nas pastas dos contextos, só com `git mv`
- [x] 19. Dependências: `pandas` e `altair` declaradas, o que estiver sem uso sai, `uv.lock` atualizado e importação das bibliotecas críticas conferida
- [x] 20. Relatório final (depois, decisão de cada ponto, exceções permanentes), regras e diagrama em `visao-geral.md`, `references/arquitetura.md` da skill e `grep` final dos caminhos antigos

**Ajustes do `/revisar` (2026-11-02)**

- [x] 21. ADR Proposto curto com as regras novas de arquitetura: os seis contextos e a ordem entre eles, as regras R1 a R17, os contratos novos do import-linter e a catraca de `tests/arquitetura/`. Ele cita o ADR-0005 (portas e adaptadores, que não muda) e o `revisao-2026.md`, e entra no índice de `docs/adr/README.md`. Os documentos vivos que listam as regras (`visao-geral.md`, `references/arquitetura.md`) passam a citá-lo
- [x] 22. R17 sem exceção: `duracao` e `faixa_de_data` vão para `app/formatters/`, e `sem_acento` fica ao lado do chamador (`formatters/conversas.py`). Se `app/utils.py` ficar vazio, ele sai, e as menções em `AGENTS.md` (N2), na spec e no relatório se ajustam. A categoria `utils` da catraca fica vazia. Nos testes, só o import muda (critério "Em toda a entrega"). O relatório e `estado.md` registram a decisão
- [x] 23. Correção da verificação de 2026-11-02: `visao-geral.md` deixa de citar `app/utils.py`, que a tarefa 22 removeu

## Verificação

**2026-11-02, commit `5b80bf1`** (depois da tarefa 23). Todos os critérios passaram. Desde a rodada anterior (`5d03c50`) só mudaram documentos (`visao-geral.md`, `estado.md`, a spec); o código é o mesmo. Por isso as linhas abaixo valem com a suíte, os contratos e as guardas rodados de novo neste commit, e o passo manual de `5d03c50` continua valendo.

| Critério | Como | Resultado |
| --- | --- | --- |
| Relatório `revisao-2026.md` com convenção, regras, antes e depois e decisão de cada ponto | `scripts/medir_arquitetura.py` rodado de novo: 16.146 linhas, 201 módulos, 248 classes, 827 funções; nenhum módulo acima de 400, nenhuma classe ou função acima do teto, nenhuma pasta acima de 12, nenhum ciclo. Seção "Exceções permanentes" atualizada pela tarefa 22 | Passou |
| `tests/arquitetura/` confere R5 a R15, catraca que falha com exceção sobrando, só exceções permanentes justificadas | `uv run pytest tests/arquitetura -q` (15 passed); `catraca.py` com todas as categorias vazias, inclusive `utils` | Passou |
| Domínio, portas, adaptadores e aplicação (Fases 1 a 4) | Suíte e contratos; `grep` sem `dominio.modelos`, sem `TYPE_CHECKING` e sem o privado `_da_pessoa` (só `acesso.conversa_da_pessoa`); em `multiagente/`, `simples` só aparece em docstring e comentário, fora do `fluxo` | Passou |
| Composição em pacote, nomes preservados | Suíte (`tests/test_composicao.py`) e contratos | Passou |
| Interface em `components/` e `formatters/` (sem Streamlit); `painel_ingestao` em funções | `grep` de `streamlit` em `formatters/` sem resultado; `interface.py`, `tabelas.py` e `utils.py` não existem (a tarefa 22 tirou o `utils.py`; o critério o previa, e a decisão do `/revisar` o substituiu) | Passou |
| Cinco contratos novos com teste de quebra | `uv run lint-imports` (16 kept, 0 broken); testes de quebra em `tests/test_fronteiras.py` na suíte | Passou |
| Testes nas pastas dos contextos | Árvore sem mudança desde a verificação anterior | Passou |
| Dependências | `uv sync --locked` sem erro; `pandas>=3.0.6` e `altair>=6.3.0` no `pyproject.toml`; import de `chromadb`, `google.genai`, `pypdf`, `dotenv`, `sentence_transformers`, `torch`, `torchvision`, `streamlit`, `authlib`, `pandas`, `altair` | Passou |
| `pytest` e `lint-imports` em toda a entrega; diff de `tests/` só com mudanças permitidas | Os dois passam no HEAD. `git diff fca6664 HEAD -- tests/` lido inteiro: só o import de `faixa_de_data` (`test_chat.py`) e de `duracao` (`test_duracao.py`) e as três exceções tiradas da catraca. Nenhuma asserção mudou | Passou |
| Documentos atualizados; `grep` dos caminhos antigos nos documentos vivos | `grep` de `app/utils` e `app.utils` em `AGENTS.md`, `visao-geral.md`, `rag-agentico.md`, `modelos.md`, `interface.md`, na skill, nos READMEs dos pacotes, em `src/` e em `tests/` | Passou: nenhuma menção, depois da tarefa 23 corrigir `visao-geral.md:99` |
| Passo manual: Compose com `MODO_MULTIAGENTE` ligado e desligado | O humano subiu o app pelo Compose, perguntou nos dois modos e conferiu as faixas de data na barra lateral do chat | Passou (humano) |

```text
uv run pytest
1526 passed, 4 deselected, 5 warnings in 79.98s (0:01:19)

uv run lint-imports
Contracts: 16 kept, 0 broken.

uv run pytest tests/arquitetura -q
15 passed in 1.82s

grep -rn "app/utils" (documentos vivos, src/, tests/)
(nenhum resultado)
```

## Revisão acadêmica

**Segunda rodada, 2026-11-02, commit `f015c03`.** Conferidos os ajustes da primeira rodada (tarefas 21 a 23). O ADR-0032 está Proposto e no índice, com a linha de aceite em `pendencias.md`; não muda o ADR-0005 nem fala em CBB. A tarefa 22 deixou a catraca vazia, e as duas funções movidas continuam cobertas pelos mesmos testes, só com o import trocado. A tarefa 23 tirou a última menção a `app/utils.py` dos documentos vivos. Os itens 3 a 7 continuam sem ressalva: as tarefas novas não tocam resposta, multiagente, taxonomia, avaliação nem segredos. As duas pendências da primeira rodada (os números da arquitetura no Cap. 4 e a SPEC-034 antes da rodada no roadmap e na skill) continuam abertas, como decidido. Nenhum ponto novo, e nenhum ajuste.

**Primeira rodada:**

**2026-11-02, commit `fca6664`** (a verificação foi em `1fb5ea5`; o commit seguinte só registra a verificação).

**CBBs e objetivo.** A entrega instrumenta o KM A4 (o artefato como ferramenta de KM, mantida e legível), por RNF01 e RNF08. Não avança diretamente nenhum dos objetivos 1 a 6: entra na etapa de projeto e desenvolvimento da DSR, como qualidade do artefato que os objetivos 3 e 4 entregam.

**Sem ressalva:**

- **RAG agêntico:** nenhum papel, chamada ou ferramenta nova, e o teto de 9 chamadas ficou igual. Entrou o contrato "multiagente sem o modo simples, salvo o `fluxo`".
- **Taxonomia:** o `Enum` agora fica em `dominio/taxonomia.py`, na raiz; `classe` e `tipo_fonte` continuam no chunk.
- **Avaliação honesta:** a avaliação continua chamando o mesmo `responder` (RF19).
- **Reprodutibilidade:** os prompts do multiagente da `dev` foram comparados com o pacote `prompts/`. Os 31 textos longos estão iguais (só a docstring do módulo mudou), `_REGRAS_FIXAS` só passou a se chamar `REGRAS_FIXAS`, e os testes de hash das `INSTRUCOES` passam (R13, RNF03).
- **Escopo:** nada do que estava "Fora do escopo" entrou.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| Entrega só do KM A4, sem métrica da avaliação; os números de arquitetura podem ser lidos como resultado | Registrar como pendência | `pendencias.md`, "Escopo": números da arquitetura no texto |
| O roadmap e a skill (`decisoes.md`, seção 6) põem a 034 depois da rodada, mas ela foi antecipada; a tag do commit avaliado agora vem depois do merge dela | Registrar como pendência, para o próximo `/roadmap` | `pendencias.md`, "Cronograma": SPEC-034 antes da rodada |
| Contextos, R1 a R17, contratos novos e catraca sem ADR (o `AGENTS.md` pede ADR para regra de arquitetura) | Ajustar nesta entrega | Tarefa 21 (ADR Proposto curto) |
| Três exceções da R17 em `app/utils.py` | Ajustar nesta entrega: mover para junto do chamador | Tarefa 22 |
| Item fechado de `pendencias.md` acima do cabeçalho | Corrigido nesta revisão | `pendencias.md`, movido para "Escopo" |

**Para o texto:**

- **Cap. 4, arquitetura:** a figura dos pacotes por contexto, com o nome do padrão ao lado de cada camada (`visao-geral.md`, "Contextos"), no nível de contêiner do C4 e no padrão de portas e adaptadores (`escrita.md`).
- **Cap. 4, fronteiras testadas:** a tabela das regras R1 a R17, cada uma com o que a confere (import-linter, `tests/arquitetura/`). Ela sustenta que as fronteiras são testadas, e não só descritas. Se esses números entram está em pendência.
- **Cap. 4, alternativas:** a comparação das três estruturas (híbrida, camadas em inglês, módulos por funcionalidade), com o motivo da escolha. Mostra uma decisão justificada.
- **Cap. 5:** nada. A entrega não produz resultado. Ela garante que a rodada avalia o mesmo comportamento sobre o código revisado (hashes e prompts iguais).
- **Pergunta provável da banca:** por que refatorar na finalização. A resposta é a manutenção do artefato por quem vier depois (KM A4) e a avaliação feita sobre o código final.

## Desvios e notas

### Impedimento antes da tarefa 6 (2026-11-01)

A árvore aprovada de `adaptadores/sqlite/` lista 14 módulos imediatos,
sem contar `__init__.py`. A guarda `test_tamanho_das_pastas` impõe teto
de 12, e a catraca não contém exceção para essa pasta. Seguir a árvore
introduziria uma violação nova; criar um subpacote mudaria a árvore aprovada.
Decisão solicitada ao humano: agrupar os quatro agregados em
`sqlite/catalogo/`, preservando a API pública, ou autorizar uma exceção
permanente de 14 módulos, justificada no relatório. Nenhuma opção aplicada.
Pendência registrada em `docs/memoria/pendencias.md`.

**Decisão (2026-11-01, humano, com recomendação do agente):** agrupar em
`sqlite/catalogo/` (`repositorios`, `inventario`, `projetos`, `consultas` e
`completo.py` com o `CatalogoSqlite`). A raiz de `sqlite/` fica com 9 módulos
e um subpacote, sem exceção na catraca. `from rag_fabrica.adaptadores.sqlite
import CatalogoSqlite` continua valendo pelo reexporte. Árvore da spec corrigida.

Branch conferida: `refactor/034-revisao-arquitetura`; árvore inicialmente
limpa; tarefas 1 a 5 marcadas e presentes em `git log --oneline dev..HEAD`.
Verificação inicial, antes de qualquer alteração:

```text
uv run pytest -q
1512 passed, 4 deselected, 5 warnings in 79.20s (0:01:19)
uv run lint-imports
Analyzed 174 files, 676 dependencies.
Contracts: 14 kept, 0 broken.
```

Os cinco avisos são depreciações do Chroma já conhecidas. O uv ignorou
o `VIRTUAL_ENV` herdado e usou a `.venv` do projeto. Código, testes,
catraca e dependências intactos. Tarefas 6, 7 e 8 continuam desmarcadas;
sem commit ou push de tarefa incompleta. A Fase 3 permanece aberta.

- **Pré-execução das tarefas 3 e 4 (2026-11-01):** encontrada uma dependência
  incompatível com a árvore prevista: `Job.progresso` usa `ProgressoIngestao`,
  e `SituacaoDaIngestao` usa `Job` e `JobEmExecucao`. Colocar `Job` em
  `gestao/jobs.py` e os tipos de progresso e situação em `gestao/progresso.py`
  cria o ciclo `jobs ↔ progresso`, contrário à R5. Decisão solicitada ao
  humano antes de editar código: criar `gestao/situacao.py` para
  `JobEmExecucao` e `SituacaoDaIngestao` (recomendado), ou mantê-los em
  `gestao/jobs.py`, deixando só `EtapaIngestao` e `ProgressoIngestao` em
  `gestao/progresso.py`. Alternativa 1 aprovada pelo humano na retomada: criar
  `gestao/situacao.py`; tarefas continuam desmarcadas até a verificação. Branch correta, árvore inicialmente limpa e tarefas 1 e 2
  conferidas em `git log dev..HEAD`. Verificação inicial real:
  `1501 passed, 4 deselected, 5 warnings in 77.21s (0:01:17)`;
  `Analyzed 139 files, 537 dependencies. Contracts: 12 kept, 0 broken.`
  Nenhum código ou teste alterado, nenhuma exceção retirada, nenhum commit
  ou push desta execução.

- A entrega mexe em quase todos os arquivos. Rodar sem outra branch aberta.
- Roadmap de 2026-10-30 (segundo): vinha depois da rodada e das métricas, para o commit avaliado não mudar no meio e para não conflitar com as SPEC-031, 012 e 011. A ordem era dinâmica: se o golden atrasasse, ela podia subir para antes da SPEC-004. O limite passou de 300 para cerca de 400 linhas.
- **`/plano` de 2026-11-01:** antecipada pelo humano para antes da SPEC-004, com a dependência da SPEC-011 dispensada. Como não muda comportamento, a rodada roda sobre o código revisado. O humano liberou mudar o plano para refletir a arquitetura nova e pediu, em duas rodadas, um plano mais completo que o padrão: regras de projeto, ordem de execução, estrutura esperada, testes que preservam a arquitetura, documentação ao longo da execução, arquivos transformados em pastas, nomes técnicos em inglês e uma arquitetura interpretável.
- A nota antiga "se passar de dez critérios, dividir em duas" foi trocada por fases numa spec só, com corte no fim de qualquer fase.
- Na ordem de corte, o mínimo são as Fases 0 a 3; depois, a Fase 5 (composição) vem antes da 4.
- Sugestão, fora do escopo: a versão do `pyproject.toml` (`0.1.0`) não acompanha as tags (`v0.2.0`).

- **Tarefa 1 (2026-11-01):** medição inclui decoradores nos intervalos do AST
  e exclui `__init__.py` na contagem de módulos imediatos por pasta.
  Por isso `painel_ingestao` tem 72 linhas, e as pastas planas têm 18 e 29
  módulos (19 e 30 com `__init__`). Dois ciclos por pares formam uma
  componente fortemente conexa. Convenções e saída integral no relatório;
  não houve mudança em testes, `src`, dependências ou hashes.

### Evidência da tarefa 1

Antes de editar:

```text
1484 passed, 4 deselected, 5 warnings in 78.64s (0:01:18)
Contracts: 9 kept, 0 broken.
```

Depois, `uv run pytest -q` e `uv run lint-imports`:

```text
1484 passed, 4 deselected, 5 warnings in 75.41s (0:01:15)
Analyzed 139 files, 537 dependencies.
Contracts: 9 kept, 0 broken.
```

`uv run python scripts/medir_arquitetura.py` terminou com código 0;
saída integral em `docs/arquitetura/revisao-2026.md`. Duas execuções idênticas
conferidas, assim como os tetos do script (156 linhas, funções abaixo de 60).
`git diff -M -- tests/` e `git diff --numstat -- src tests pyproject.toml uv.lock`
sem saída. `git diff --check` sem saída. Não há caminho antigo removido para
buscar. `tests/arquitetura/` e a catraca ainda não existem (tarefa 2).
A Fase 0 continua aberta; nenhum critério global foi marcado antecipadamente.


### Notas da tarefa 2 (2026-11-01)

- Ajuste do levantamento: quatro `__init__.py` estavam vazios e também sem
  docstring (`adaptadores`, `aplicacao`, `app`, `cli`). Receberam somente
  docstrings, além da prevista no relógio, para R14 conferir todos os módulos.
  AST conferido contra HEAD, retirando só as docstrings: código idêntico.
- A guarda de __all__ detectou `JobEmExecucao` e `SituacaoDaIngestao`
  duplicados em `dominio/__init__.py`. Registrado na catraca com motivo,
  para resolver na tarefa 3; não se alterou a API do domínio nesta tarefa.
- Catraca inicial: seis módulos, duas classes, seis funções, duas pastas,
  dois inicializadores com lógica, três __all__ incoerentes, um import privado,
  um módulo com TYPE_CHECKING e dois nomes ambíguos. Nenhuma exceção retirada.
  As contagens seguem a convenção da tarefa 1. O retrato depois e a lista
  completa, com motivos, estão no relatório.
- Testes existentes preservados: apenas três funções de teste novas foram
  acrescentadas ao fim de `tests/test_fronteiras.py`, uma por contrato novo.
  Nenhuma asserção, import ou função anterior mudou. Os outros testes novos
  ficam exclusivamente em `tests/arquitetura/`.


### Evidência da tarefa 2

Antes de editar, árvore limpa na branch prevista e tarefa 1 em `1093905`:

```text
1484 passed, 4 deselected, 5 warnings in 76.03s (0:01:16)
Contracts: 9 kept, 0 broken.
```

Na primeira execução das guardas novas, o __all__ duplicado do domínio
foi detectado: `1 failed, 29 passed in 3.25s`. Incluído como exceção inicial
com motivo, sem alterar teste existente nem API. Depois:

```text
uv run pytest tests/arquitetura -v
============================== 14 passed in 1.23s ==============================

uv run pytest -q
1501 passed, 4 deselected, 5 warnings in 76.42s (0:01:16)

uv run lint-imports
Analyzed 139 files, 537 dependencies.
Contracts: 12 kept, 0 broken.
```

`uv run python scripts/medir_arquitetura.py`: código 0; saída integral do
retrato depois registrada no relatório. `git diff --check`: sem saída.
`git diff -M -- tests/`: lido; apenas os três testes de quebra foram
acrescentados ao arquivo anterior. Novos módulos somente em `tests/arquitetura/`.
O conteúdo anterior de `test_fronteiras.py` foi conferido como prefixo intacto.
Não houve movimento de arquivo ou caminho antigo removido para buscar.

Verificações auxiliares: AST de src idêntico ao HEAD após retirar as cinco
docstrings; tetos dos módulos de teste novos conferidos; seis infrações
sintéticas detectadas pelas guardas e exceções obsoletas recusadas.
Nenhuma exceção foi retirada; esta tarefa cria a catraca inicial.

**Fim da Fase 0:** guardas prontas; o humano decide se segue ou corta.
Os critérios globais que exigem a eliminação das exceções e os contratos de
fases futuras continuam desmarcados. A tarefa 3 não foi iniciada.


Resumo real de `git diff --stat HEAD`, antes de acrescentar este registro:

```text
20 files changed, 861 insertions(+), 8 deletions(-)
```

### Tarefa 3 — movimentos

Primeiro passo: 16 módulos movidos com `git mv` para os seis contextos,
imports atualizados por script e API do domínio reexportada sem duplicatas.
Retiradas as exceções `pastas:dominio` e `all:dominio/__init__.py`.
`modelos.py`, `jobs.py` e o perfil serão divididos no próximo commit da
mesma tarefa; os contratos de ciclos e ordem entram nessa divisão.

Verificação do movimento, antes do commit:

```text
uv run pytest tests/arquitetura -q
14 passed in 1.42s
uv run pytest -q
1501 passed, 4 deselected, 5 warnings in 79.80s (0:01:19)
uv run lint-imports
Analyzed 145 files, 537 dependencies.
Contracts: 12 kept, 0 broken.
```

Medição executada com código 0. `git diff -M HEAD -- tests/` lido:
36 arquivos existentes só com caminhos de import alterados, mais a retirada
de duas exceções em `tests/arquitetura/catraca.py`. AST dos testes de
comportamento conferido após normalizar apenas o caminho do import.
Busca dos módulos movidos em `src` e `tests` sem ocorrências antigas;
`git diff --check` sem saída. Sem mudança de asserção, hash ou dependência.

### Tarefa 3 — divisão

- `modelos.py` dividido em oito módulos de ingestão e resposta conforme a
  árvore; tipos `Ramo` e `Etapa` importados diretamente, sem TYPE_CHECKING.
- `gestao/jobs.py` dividido em projetos, progresso, situação, estado e fila;
  `perfil/parametros.py` separado do mapa em `perfil/modelos.py`.
- `gestao/situacao.py` segue a alternativa 1 escolhida por Gabriel. Nenhum
  construtor, texto de mensagem, regra ou hash mudou.
- Contratos de ciclos entre irmãos nas cinco camadas e da ordem dos
  contextos do domínio. Dois testes de quebra novos, parametrizados em
  cinco locais de ciclo e seis violações de ordem/independência.
- Retiradas as três exceções restantes de `dominio/modelos.py`: tamanho de
  módulo, TYPE_CHECKING e nome ambíguo. As duas anteriores saíram no commit
  de movimento (`178a924`, `95 files changed, 345 insertions(+), 193 deletions(-)`).
- A tarefa 4 ainda não foi executada. O critério global da Fase 1 aguarda
  o pacote dos agentes e a verificação do fechamento da fase.

Verificação da divisão, antes do commit:

```text
uv run pytest tests/arquitetura -v
14 passed in 1.36s
uv run pytest tests/arquitetura tests/test_fronteiras.py -q
41 passed in 4.82s
uv run pytest -q
1512 passed, 4 deselected, 5 warnings in 79.25s (0:01:19)
uv run lint-imports
Analyzed 157 files, 618 dependencies.
Contracts: 14 kept, 0 broken.
uv run python scripts/medir_arquitetura.py
Grafo: 114 módulos, 365 imports internos diretos; 0 componentes cíclicas.
```

`git diff -M HEAD -- tests/` lido: nesta divisão só saíram três exceções da
catraca e entraram os dois testes de quebra parametrizados; nenhum teste
anterior mudou. AST das 162 definições e constantes originais do domínio
idêntico e conjunto da API raiz preservado. Busca de `dominio.modelos` em
`src` e `tests` sem ocorrências; TYPE_CHECKING ausente no domínio.
`git diff --check` sem saída; dependências e hashes preservados.

### Tarefa 4 — agentes

- `resposta/agentes.py` virou `resposta/agentes/`: `papeis.py`, `leitura.py`,
  `plano.py`, `veredito.py`, `etapa.py` e `marcas.py`, com README e API
  reexportada pelo `__init__.py`. Movimento feito com `git mv` antes da
  extração; os consumidores mantêm `dominio.resposta.agentes`.
- `_ler_json` e `_especialista` passaram a `ler_json` e `especialista` em
  `leitura.py`, pois plano e veredito os compartilham (R8). Apenas o nome
  muda; corpos, mensagens e ordem das validações preservados.
- Nenhum teste existente mudou nesta tarefa; nenhuma exceção adicional da
  catraca precisou sair. As cinco exceções do domínio saíram na tarefa 3.
- Único ajuste da árvore nesta fase: `gestao/situacao.py`, aprovado pelo
  humano para evitar `jobs ↔ progresso`. Nenhuma pendência nova de escopo.

### Evidência da tarefa 4 e fechamento da Fase 1

```text
uv run pytest tests/arquitetura tests/dominio/test_agentes.py tests/test_fronteiras.py -q
63 passed in 4.96s
uv run pytest tests/arquitetura -v
14 passed in 1.51s
uv run pytest -q
1512 passed, 4 deselected, 5 warnings in 79.34s (0:01:19)
uv run lint-imports
Analyzed 163 files, 634 dependencies.
Contracts: 14 kept, 0 broken.
uv run python scripts/medir_arquitetura.py
Total: 15000 linhas em 120 módulos; 237 classes; 790 funções e métodos.
Grafo: 120 módulos, 376 imports internos diretos; 0 componentes cíclicas.
```

Saída integral da medição registrada no relatório, na seção depois da Fase 1.
`git diff -M HEAD -- tests/` sem saída na tarefa 4. Na fase inteira, 36
arquivos de testes existentes só mudaram caminhos de import; a catraca perdeu
cinco exceções e `test_fronteiras.py` recebeu os dois testes de quebra.
O conteúdo anterior dos testes de fronteira é um prefixo intacto. AST de
comportamento conferido após normalizar só o caminho do import.

As 162 definições e constantes originais do domínio permanecem iguais,
normalizando apenas os nomes dos dois auxiliares que perderam o prefixo
privado. A API raiz mantém o conjunto de nomes. Os tipos de `Ramo` e `Etapa`
resolvem com `get_type_hints` nas três entidades que antes usavam
TYPE_CHECKING. Nenhum hash, texto de prompt, SQL, GraphQL, mensagem ou
construtor mudou, e nenhuma dependência foi adicionada.

Busca dos caminhos antigos sem ocorrências em `src`, `tests` e documentos
vivos; o relatório e a spec conservam os caminhos nos retratos e no histórico
das transformações. Apontamentos vivos do termo e do diagrama na memória e
o exemplo de N3 em AGENTS.md acompanham a árvore atual. `git diff --check`
sem saída. Nenhum teste pediu mudança fora da lista permitida.

**Fim da Fase 1: o humano decide se segue ou corta.** Tarefa 5 não iniciada.


### Tarefa 5 — portas e fechamento da Fase 2 (2026-11-01)

- `portas/` dividido nos 11 módulos da árvore aprovada. Movimento inicial
  com `git mv`, seguido de extração mecânica; `__init__.py` só reexporta.
- `Catalogo` soma `CatalogoRepositorios`, `CatalogoInventario`,
  `CatalogoProjetos` e `RegistroConsultas`, preservando os 15 métodos.
- Imports e anotações ajustados por script em 15 módulos da aplicação;
  `EscopoDoProjeto` só usa repositórios. `Perguntar` precisa de projetos e
  repositórios: `CatalogoDaConversa`, declarado no consumidor, soma essas
  duas portas conforme R11. Não muda parâmetro, construtor nem fake.
- API: as 26 definições anteriores continuam importáveis pela raiz.
  `CadeiaModelos`, `ProvedorIndisponivel` e `Feedbacks` também entram no
  `__all__`, para a coerência das reexportações exigida pela R9.
- Três exceções retiradas de `portas/__init__.py`: `modulos`, `init`, `all`.
  Nenhuma exceção adicionada, nenhum contrato novo ou teste novo.
- READMEs de portas e aplicação, linha de portas na visão geral, memória e
  retrato depois da Fase 2 atualizados. Sem desvio de escopo ou pendência nova.

Verificação inicial, na branch correta, árvore limpa e tarefas 1 a 4 conferidas:

```text
uv run pytest -q
1512 passed, 4 deselected, 5 warnings in 80.54s (0:01:20)
uv run lint-imports
Analyzed 163 files, 634 dependencies.
Contracts: 14 kept, 0 broken.
```

Verificação depois:

```text
uv run pytest tests/arquitetura tests/test_fronteiras.py tests/test_portas.py -q
69 passed in 6.07s
uv run pytest tests/arquitetura -v
14 passed in 1.51s
uv run pytest -q
1512 passed, 4 deselected, 5 warnings in 80.16s (0:01:20)
uv run lint-imports
Analyzed 174 files, 676 dependencies.
Contracts: 14 kept, 0 broken.
uv run python scripts/medir_arquitetura.py
Total: 15134 linhas em 131 módulos; 242 classes; 790 funções e métodos.
Grafo: 131 módulos, 396 imports internos diretos; 0 componentes cíclicas.
```

Saída integral da medição no relatório. O aviso de `VIRTUAL_ENV` herdado foi
emitido pelo uv; ele usou a `.venv` do projeto. Os cinco avisos do pytest são
as depreciações já conhecidas do Chroma, também presentes antes da mudança.

Auditoria do AST: 24 classes extraídas intactas, 15 métodos do catálogo
idênticos e aplicação idêntica ao retirar apenas imports, anotações dos
argumentos e a declaração do protocolo composto. `get_type_hints` resolveu
29 classes e 134 métodos/propriedades das portas. Fakes e adaptador mantêm
conformidade com `Catalogo`. Nenhum hash, prompt, SQL, GraphQL, mensagem ou
dependência mudou.

`git diff -M HEAD -- tests/` lido linha a linha: apenas os dois caminhos de
definição previstos na tabela da tarefa 5 (`portas/fila.py` e
`portas/indice.py`), além da retirada das três exceções. Conteúdo do teste
conferido como idêntico após normalizar somente esses dois caminhos.
`git diff --check` e `git diff --cached --check` sem saída. Após stage,
`git diff --stat` e `git diff -M -- tests/` sem saída; o diff completo foi
conferido também com `--cached` e contra `HEAD`.

Busca do local antigo em src, testes e documentos vivos: só o histórico da
spec e dos retratos do relatório; o inicializador continua existindo como
API, sem definições. Busca de `Catalogo` amplo na aplicação sem ocorrências.

**Fim da Fase 2: o humano decide se segue ou corta.** Tarefa 6 não iniciada.


Saída real de `git diff --stat HEAD`, antes de acrescentar este bloco:

```text
 docs/arquitetura/revisao-2026.md             | 371 ++++++++++++++++
 docs/arquitetura/visao-geral.md              |   2 +-
 docs/memoria/estado.md                       |  14 +
 docs/specs/ativas/034-revisao-arquitetura.md |  75 +++-
 src/rag_fabrica/aplicacao/README.md          |   2 +-
 src/rag_fabrica/aplicacao/catalogo.py        |   4 +-
 src/rag_fabrica/aplicacao/conversas.py       |  15 +-
 src/rag_fabrica/aplicacao/documentos.py      |  10 +-
 src/rag_fabrica/aplicacao/execucao.py        |   4 +-
 src/rag_fabrica/aplicacao/ingerir.py         |   4 +-
 src/rag_fabrica/aplicacao/inventario.py      |   8 +-
 src/rag_fabrica/aplicacao/jobs.py            |   4 +-
 src/rag_fabrica/aplicacao/levantamento.py    |   4 +-
 src/rag_fabrica/aplicacao/painel.py          |   4 +-
 src/rag_fabrica/aplicacao/projetos.py        |  16 +-
 src/rag_fabrica/aplicacao/reindexacao.py     |   4 +-
 src/rag_fabrica/aplicacao/remocao.py         |   4 +-
 src/rag_fabrica/aplicacao/repositorios.py    |  10 +-
 src/rag_fabrica/aplicacao/responder.py       |   4 +-
 src/rag_fabrica/aplicacao/sincronizacao.py   |   8 +-
 src/rag_fabrica/portas/README.md             |  31 +-
 src/rag_fabrica/portas/__init__.py           | 623 ++-------------------------
 src/rag_fabrica/portas/agenda.py             |  23 +
 src/rag_fabrica/portas/catalogo.py           |  97 +++++
 src/rag_fabrica/portas/coleta.py             |  70 +++
 src/rag_fabrica/portas/conversas.py          |  58 +++
 src/rag_fabrica/portas/documentos.py         |  98 +++++
 src/rag_fabrica/portas/fila.py               |  57 +++
 src/rag_fabrica/portas/geracao.py            |  82 ++++
 src/rag_fabrica/portas/indice.py             | 111 +++++
 src/rag_fabrica/portas/perfis.py             |  30 ++
 src/rag_fabrica/portas/relogio.py            |  13 +
 src/rag_fabrica/portas/usuarios.py           |  33 ++
 tests/arquitetura/catraca.py                 |   3 -
 tests/test_fronteiras.py                     |   4 +-
 35 files changed, 1252 insertions(+), 648 deletions(-)
```

Saída real de `git diff --cached -M -- tests/`:

```diff
diff --git a/tests/arquitetura/catraca.py b/tests/arquitetura/catraca.py
index 61971f5..16990f9 100644
--- a/tests/arquitetura/catraca.py
+++ b/tests/arquitetura/catraca.py
@@ -4,7 +4,6 @@ EXCECOES = {
     "modulos": {
         "adaptadores/sqlite/__init__.py": (1211, "Dividir por agregado na tarefa 6."),
         "composicao.py": (655, "Dividir configuração e montagens na tarefa 16."),
-        "portas/__init__.py": (608, "Separar portas por área na tarefa 5."),
         "aplicacao/ativos.py": (412, "Separar a camada prata na tarefa 14."),
         "app/tabelas.py": (401, "Separar formatters na tarefa 17."),
     },
@@ -24,11 +23,9 @@ EXCECOES = {
         "aplicacao": (29, "Mover para contextos na tarefa 9; sem contar __init__."),
     },
     "init": {
-        "portas/__init__.py": "Definições serão extraídas na tarefa 5.",
         "adaptadores/sqlite/__init__.py": "Implementações serão extraídas na tarefa 6.",
     },
     "all": {
-        "portas/__init__.py": "Mistura definições e imports; tarefa 5.",
         "adaptadores/sqlite/__init__.py": "Ainda contém implementações; tarefa 6.",
     },
     "privados": {
diff --git a/tests/test_fronteiras.py b/tests/test_fronteiras.py
index 9ac1293..162c539 100644
--- a/tests/test_fronteiras.py
+++ b/tests/test_fronteiras.py
@@ -96,7 +96,7 @@ def test_interface_nao_chama_o_responder_dos_servicos():
 def test_so_o_worker_escreve_o_progresso_do_job():
     """SPEC-029: fora da porta e do adaptador, só a execução do worker grava o progresso."""
     pacote = RAIZ / "src" / "rag_fabrica"
-    definem = {pacote / "portas" / "__init__.py", pacote / "adaptadores" / "sqlite" / "__init__.py"}
+    definem = {pacote / "portas" / "fila.py", pacote / "adaptadores" / "sqlite" / "__init__.py"}
     chamam = {
         caminho.relative_to(pacote).as_posix()
         for caminho in pacote.rglob("*.py")
@@ -108,7 +108,7 @@ def test_so_o_worker_escreve_o_progresso_do_job():
 def test_so_o_worker_grava_documento_no_indice():
     """SPEC-016: fora da porta, dos adaptadores e do fake, só a indexação do worker grava documento."""
     pacote = RAIZ / "src" / "rag_fabrica"
-    definem = {pacote / "portas" / "__init__.py", pacote / "adaptadores" / "chroma.py"}
+    definem = {pacote / "portas" / "indice.py", pacote / "adaptadores" / "chroma.py"}
     chamam = {
         caminho.relative_to(pacote).as_posix()
         for caminho in pacote.rglob("*.py")
```


### Tarefa 6 — SQLite por agregado (2026-11-01)

- `__init__.py` movido com `git mv` para `database.py` antes da extração;
  a raiz volta a reexportar as oito classes anteriores. `Banco` mantém
  conexão por operação, WAL e migrações no mesmo pacote e diretório.
- `catalogo/` segue a decisão humana em `5a79a0c`: quatro agregados
  sobre `Banco`, somados por herança em `completo.CatalogoSqlite`, com
  o mesmo construtor. Nove módulos na raiz, cinco no catálogo, sem exceção nova.
- Conversões em `mappers.py`; perfis, agenda, usuários, fila, conversas,
  feedback e documentos em módulos próprios. Auxiliares compartilhados
  perdem `_`; `Banco.conectar` também perde o prefixo por ser chamado nos agregados;
  a migração continua privada na classe base.
- `registrar_consulta` prepara ativos e fontes, insere a consulta e grava
  as etapas na mesma transação e ordem. Auditoria do AST: 79 funções e
  métodos preservados após normalizar nomes e referências aos mappers;
  orquestração idêntica após expandir passos; todos os literais SQL idênticos.
- Testes existentes: só o import dos serializadores em
  `test_em_andamento_resposta.py`, com aliases para manter as chamadas, as chamadas de `conectar` em `test_sqlite_permissao.py` (auxiliar
  que perdeu `_`), e o caminho de definição `sqlite/fila.py` em `test_fronteiras.py`.
  Diff lido linha a linha, sem mudança de asserção de comportamento.
- Cinco exceções retiradas da catraca: módulo, classe, função, inicializador
  e `__all__` do SQLite. Nenhuma acrescentada; nenhuma dependência ou hash mudou.

Verificação inicial da retomada: árvore limpa na branch prevista,
`1512 passed, 4 deselected, 5 warnings in 79.74s (0:01:19)` e
`Contracts: 14 kept, 0 broken.`

Na primeira verificação dirigida, `3 failed, 165 passed in 6.17s`:
`TypeError: 'sqlite3.Row' object is not callable` em `ramo(ramo)`.
Corrigida a colisão de nome introduzida pela retirada do prefixo, com
`mappers.ramo(ramo)`, sem mudar o teste. Verificação depois:

```text
uv run pytest tests/arquitetura tests/adaptadores/test_sqlite* tests/adaptadores/test_fila_limites.py tests/aplicacao/test_em_andamento_resposta.py tests/test_fronteiras.py -q
168 passed in 6.46s
uv run pytest -q
1512 passed, 4 deselected, 5 warnings in 80.49s (0:01:20)
uv run lint-imports
Analyzed 189 files, 764 dependencies.
Contracts: 14 kept, 0 broken.
uv run python scripts/medir_arquitetura.py
Total: 15282 linhas em 146 módulos; 246 classes; 794 funções e métodos.
```

Guardas de arquitetura: 14 passaram (execução com `-v`). Medição com código
0; sem ciclos. `git diff --check` sem saída. Busca dos imports privados
antigos e do caminho de definição antigo em src e testes sem ocorrências.
Os inicializadores continuam como API; spec e relatório guardam os caminhos
históricos. Fase 3 ainda aberta; tarefas 7 e 8 não iniciadas neste commit.

Conferência final da R8: `Banco.conectar` perde `_` por ser compartilhado
pelos módulos; duas chamadas do auxiliar em `test_sqlite_permissao.py`
acompanham o nome, sem mudança das asserções. Depois desse ajuste, a suíte
foi repetida junto da árvore do GitHub em preparação:
`1512 passed, 4 deselected, 5 warnings in 79.01s (0:01:19)`;
14 guardas e 14 contratos passaram. `git diff --cached -M -- tests/` lido.
Resumo real do diff staged contra a tarefa 5, antes deste parágrafo:
`26 files changed, 1457 insertions(+), 1223 deletions(-)`.


### Tarefa 7 — GitHub por responsabilidade (2026-11-01)

- `github.py` movido com `git mv` antes da extração para `github/client.py`;
  cliente, consultas, conversões, organização, rastreador e identidades
  separados nos seis módulos previstos, com README e API raiz reexportada.
- `ClienteGraphQL`, `consultar`, `paginar`, `comentarios_do_pr`, `issue` e
  `pr` perdem o prefixo privado porque agora são compartilhados. Os demais
  auxiliares permanecem locais. Auditoria do AST das 27 definições e
  atribuições originais confirmou corpos, constantes, GraphQL e mensagens
  idênticos após normalizar apenas esses seis nomes.
- Composição usa `github.client.URL_GRAPHQL`; em teste existente só muda
  o alvo do `monkeypatch` dessa URL, como previsto na tabela. Diff lido
  linha a linha; nenhuma asserção de comportamento mudou. Sem teste novo.
- Nenhuma exceção retirada ou acrescentada nesta tarefa. `independence`
  e `protected`, já escritos com o curinga e o pacote, cobrem a nova árvore
  sem mudar configuração. Nenhuma dependência ou hash mudou.

```text
uv run pytest tests/arquitetura tests/adaptadores/test_github.py tests/adaptadores/test_rastreador.py tests/adaptadores/test_identidades.py tests/test_composicao.py tests/test_fronteiras.py -q
146 passed, 1 warning in 18.46s
uv run pytest tests/arquitetura -v
14 passed in 1.54s
uv run pytest -q
1512 passed, 4 deselected, 5 warnings in 79.01s (0:01:19)
uv run lint-imports
Analyzed 195 files, 786 dependencies.
Contracts: 14 kept, 0 broken.
uv run python scripts/medir_arquitetura.py
Total: 15333 linhas em 152 módulos; 246 classes; 794 funções e métodos.
```

A suíte completa também passou antes da conferência final da R8:
`1512 passed, 4 deselected, 5 warnings in 78.41s (0:01:18)`.
Medição executada com código 0, sem ciclos. `git diff --check` sem saída.
Busca de `github.py`, `github.URL_GRAPHQL` e imports privados antigos em src,
testes e documentos vivos sem referências de código obsoletas. Specs e
relatório conservam o histórico; nomes de arquivos de teste não mudam.
READMEs, visão geral e memória atualizados. Fase 3 aberta, tarefa 8 a seguir.


### Tarefa 8 e fechamento da Fase 3 (2026-11-01)

- `documentos.py` movido com `git mv` e separado em `documentos/extrator.py`
  e `armazem.py`; API raiz e constante pública preservadas. Pacotes novos
  `documentos/` e `sistema/` com inicializadores e READMEs.
- `memoria.py`, `pseudonimo.py` e `relogio.py` movidos para `sistema/`;
  `local.py` renomeado para `embedder_local.py`, `modelos.py` para
  `provedores.py`. Os cinco movimentos preservam o conteúdo byte a byte.
  As 14 definições e constantes dos documentos também são idênticas.
- Imports atualizados por script. Testes existentes só mudam imports,
  caminhos dos infratores e das mensagens de fronteira, o alvo de
  `documentos.extrator.MAXIMO_XML` e os dois filtros de caminho de
  `test_composicao.py` previstos para adaptadores agora aninhados.
  Nenhuma asserção de comportamento mudou; nenhum teste novo.
- Retirada a exceção de nome `adaptadores/modelos.py`. Na fase inteira,
  seis exceções retiradas e nenhuma adicionada. `independence` e
  `protected` mantidos sem alteração: curinga e pacote já alcançam as pastas.
- READMEs, visão geral, apontamento de provedores em `modelos.md`, exemplos
  vivos de AGENTS.md, referência de arquitetura da skill, memória e
  relatório com o retrato depois da fase atualizados no mesmo commit.
  O único ajuste da árvore foi o catálogo SQLite decidido pelo humano.

```text
uv run pytest tests/arquitetura tests/adaptadores/test_documentos.py tests/adaptadores/test_memoria.py tests/adaptadores/test_pseudonimo.py tests/adaptadores/test_local.py tests/adaptadores/test_modelos.py tests/test_composicao.py tests/test_fronteiras.py -q
153 passed, 2 deselected, 1 warning in 8.54s
uv run pytest tests/arquitetura -v
14 passed in 1.56s
uv run pytest -q
1512 passed, 4 deselected, 5 warnings in 78.73s (0:01:18)
uv run lint-imports
Analyzed 198 files, 789 dependencies.
Contracts: 14 kept, 0 broken.
uv run python scripts/medir_arquitetura.py
Total: 15344 linhas em 155 módulos; 246 classes; 794 funções e métodos.
Grafo: 155 módulos, 463 imports internos diretos; 0 componentes cíclicas.
```

Os cinco avisos são as depreciações conhecidas do Chroma; os testes de
integração continuam desmarcados. Medição com código 0 e saída integral
no relatório. Os quatro agregados SQLite cumprem as portas estreitas;
as anotações de 129 funções e métodos dos pacotes divididos resolvem.

`git diff -M -- tests/` e a versão staged lidos linha a linha. Auditoria
textual integral dos dez arquivos de teste alterados desde `5a79a0c`:
idênticos depois de aplicar apenas as substituições permitidas e retirar
as seis exceções da catraca. Nenhuma asserção de comportamento mudou.
`git diff --check` sem saída; `pyproject.toml` e `uv.lock` intactos.
Busca dos sete caminhos antigos em src, testes e documentos vivos sem
ocorrências; specs, ADRs, contexto e retratos históricos foram excluídos.
Nenhum prompt, mensagem, SQL, GraphQL, hash, construtor ou dependência mudou.

**Fim da Fase 3: o humano decide se segue ou corta.** Tarefa 9 não iniciada.

Resumo real de `git diff --stat HEAD`, antes deste registro:
`29 files changed, 564 insertions(+), 67 deletions(-)`.
Diff staged de testes idêntico ao diff já lido; `git diff --stat` e
`git diff -M -- tests/` sem saída após stage. Evidência de push conferida
no encerramento, sem merge ou início de outra tarefa.

### Auditoria das tarefas 6 a 8 no `/implementar` (2026-11-01)

O pedido de implementar as tarefas 6, 7 e 8 chegou com as três já commitadas
e marcadas (`4a7a993`, `382bbb7`, `84a1a35`); nada foi reimplementado. A
auditoria não achou defeito de código. Verificação na retomada:

```text
uv run pytest -q
1512 passed, 4 deselected, 5 warnings in 76.97s (0:01:16)
uv run pytest tests/arquitetura -q
14 passed in 1.30s
uv run lint-imports
Contracts: 14 kept, 0 broken.
```

Conferidos: árvore de `adaptadores/` igual à "Estrutura esperada" (com
`sqlite/catalogo/`), README em cada pacote, `git diff 5a79a0c..HEAD -M -- tests/`
só com imports, alvos de `monkeypatch`, caminhos e exceções retiradas, e
nenhum caminho antigo fora de specs e retratos históricos. Única
inconsistência, de processo: o passo "Comece" do `/implementar` não fora
feito. O Status passou a `Em andamento` e a linha do roadmap acompanhou
(`9e22c8d`). O PR já estava preenchido (#53).


### Tarefa 9 — aplicação em contextos (2026-11-01)

Retomada na branch correta, árvore limpa; as tarefas 1 a 8 conferidas em
`git log dev..HEAD`. Verificação inicial: `1512 passed, 4 deselected, 5 warnings
in 81.18s`; `Contracts: 14 kept, 0 broken.` Nenhuma inconsistência de código
achada nas tarefas anteriores do Codex.

- 28 movimentos com `git mv` para os seis contextos (`ingestao/`, `resposta/`,
  `chat/`, `gestao/`, `contas/`, `perfil/`), imports reescritos por script em 78
  arquivos de `src/`, `tests/` e `scripts/`. `acesso.py` e `segredos.py` ficam na
  raiz. Nenhum corpo de módulo mudou. `ativos.py` e `documentos.py` seguem como
  módulos até as tarefas 14 e 15; o `multiagente/` foi inteiro para `resposta/`.
- **Desvio:** `perfil.py` e `modelos.py` foram direto para `perfil/parametros.py`
  e `perfil/modelos.py`. Um módulo `perfil.py` não convive com a pasta `perfil/`,
  então o movimento da primeira metade da tarefa 10 foi feito aqui. A tarefa 10
  fica só com `conversa_da_pessoa` e `colecoes.py`.
- **Contratos:** o de ordem da aplicação (`chat` acima; `resposta`, `ingestao`,
  `gestao`, `contas` e `perfil` independentes) passou de primeira, sem camada
  extra. Os dois contratos da interface (RF02 e ADR-0016) passam a vetar
  `aplicacao.ingestao` e `aplicacao.resposta` inteiros, para a interface e as
  CLIs (R4); hoje a interface só importa `aplicacao.gestao.documentos`.
  Quinze contratos mantidos; testes de quebra novos: seis violações de ordem
  da aplicação e quatro importações proibidas pelas entradas.
- **Teste novo de arquitetura:** `test_contextos_espelhados` (R16). Catraca: a
  exceção `pastas: aplicacao` saiu; os caminhos das outras acompanham os módulos.
- **Mudanças em testes existentes**, só as permitidas: imports e `monkeypatch`
  por caminho de módulo; em `test_fronteiras.py`, os dois conjuntos de caminhos
  esperados e o caminho do infrator do multiagente. Nas duas asserções que
  comparam `infratora -> aplicacao.<contexto>.<módulo>`, o caminho novo é mais
  longo e o `lint-imports` quebra a linha no meio; a comparação passou a ser
  feita sobre o texto com os espaços normalizados (`" ".join(stdout.split())`),
  sem mudar o que se afirma.
- Documentos: `aplicacao/README.md` e um README por contexto (novos),
  `multiagente/README.md`, `portas/README.md`, `visao-geral.md` (linha de
  `aplicacao/` e os caminhos), `rag-agentico.md`, `modelos.md`, `capacidade.md`,
  `pendencias.md` (um caminho) e `references/arquitetura.md` da skill.

### Tarefa 10 — acoplamento pequeno (2026-11-01)

- `_da_pessoa` saiu de `chat/conversas.py` para `acesso.conversa_da_pessoa`
  (R8), usado por `conversas.py` e `feedback.py`; o corpo é o mesmo. A
  exceção `privados` da catraca saiu, e a lista ficou vazia.
- `identificacao` e `nome_colecao` saíram de `ingestao/ingerir.py` para
  `ingestao/colecoes.py`; `indexacao_documentos.py` deixa de importar do
  `ingerir`. `nome_colecao_documentos` fica onde está: é do índice de documentos.
- Teste existente: só o import de `nome_colecao` em `test_ingerir.py`.
- A outra metade da tarefa (`perfil.py` → `perfil/parametros.py`) foi feita na 9.
- Verificação: `1523 passed, 4 deselected, 5 warnings in 79.04s`;
  `Contracts: 15 kept, 0 broken.`

### Tarefa 11 — o `simples` deixa de ser a biblioteca do multiagente (2026-11-01)

- `simples.py` (392 linhas) dividido em quatro módulos: `estrategia.py`
  (`Pedido`, `Registro`), `recuperacao.py` (busca, ramo, mapa, limiar, junção e
  ordem cronológica), `saida.py` (citações, abstenção do modelo e recusa da
  política, com `RECUSA_DA_POLITICA` e `RESPOSTA_SEM_TRECHOS`) e `simples.py`
  (`hash_simples` e `EstrategiaSimples`, 140 linhas). As 19 definições têm a
  mesma AST de antes (conferido com `ast.dump`); `recuperar` e `mapas` seguem
  métodos da `EstrategiaSimples`.
- `ferramentas.py` importa de `recuperacao`; o `fluxo.py` importa de
  `estrategia`, `recuperacao` e `saida`, e do `simples` só a `EstrategiaSimples`,
  para a queda. O `responder.py` mantém o `__all__` com os nomes que os testes
  importam dele.
- Contrato novo "Multiagente sem o modo simples, salvo o fluxo", com
  `ignore_imports` só para `fluxo -> simples`, e um teste de quebra com três
  módulos infratores. Dezesseis contratos mantidos.
- Testes existentes: só quatro linhas de import (`RECUSA_DA_POLITICA`,
  `com_fontes` e `recusa_da_politica` agora vêm de `saida`). O pyflakes, rodado
  por `uv run --with pyflakes`, sem dependência nova no projeto, só aponta um
  import sem uso que já existia em `ingestao/execucao.py` (`StatusJob`).
- `visao-geral.md` (`recuperacao.buscar_nos_repositorios` e o caminho do simples)
  e `resposta/README.md` atualizados.
- Verificação: `1526 passed, 4 deselected, 5 warnings in 78.29s`;
  `Contracts: 16 kept, 0 broken.`

### Tarefa 12 — `Responder` em passos (2026-11-01)

- `Responder.__call__` (105 linhas) virou 34, com os passos `_perfil_da_pergunta`,
  `_abrir_registro`, `_pedido` (com `_reescrever`), `_resposta` e o fechamento.
  Mesma ordem de hoje: perfil, relógio, registro, modelos do perfil, reescrita,
  ramo, estratégia, nota de ramo em andamento, aviso do ramo, sugestão, registro.
  A classe passou de 256 para 193 linhas; saíram da catraca a classe e a função.
- `registro_consulta.py` (novo): `montar_consulta`, que monta a `Consulta` com os
  segredos mascarados, e o `Registrador`, que grava a consulta e avisa o fim ao
  observador, com sucesso ou com erro. O `Responder` o cria no construtor com as
  mesmas dependências, então o construtor, os fakes e `_catalogo` (usado em
  `tests/app/test_chat.py`) continuam iguais. A ordem das leituras do relógio e
  do pseudônimo no registro é a de antes.
- `_com_aviso_do_ramo` virou `ramos.com_aviso_do_ramo`, função do núcleo sem LLM;
  a busca sem filtro entra como o parâmetro `recuperar` (o método da
  `EstrategiaSimples`), para o `ramos.py` não importar o `simples`.
- **Nota:** o ramo padrão por repositório (`_ramos_padrao`, pura) passou a ser
  calculado dentro de `_pedido`, e não antes do `try`; não há como falhar.
- Nenhum teste existente mudou nesta tarefa. A catraca perdeu duas exceções.
- Verificação: `1526 passed, 4 deselected, 5 warnings in 79.30s`;
  `Contracts: 16 kept, 0 broken.` Pyflakes sem aviso novo.

### Tarefa 13 — fluxo multiagente em passos e prompts por papel (2026-11-01)

- `EstrategiaMultiagente.__call__` (131 linhas) virou 38, com os passos `_planejar`,
  `_buscar`, `_ler_contexto`, `_analisar`, `_compor` e `_verificar`; o registro do
  veredito saiu para a função `_registrar_veredito`. A ordem das chamadas ao
  LLM, dos avisos ao depurador e das mudanças no `Registro` é a de antes. A
  classe tem 194 linhas. A exceção do fluxo saiu da catraca.
- `multiagente/prompts.py` (332 linhas) virou o pacote `prompts/`: `orquestrador`,
  `especialistas`, `compositor`, `verificador` e `trechos`, com o `__init__.py`
  só reexportando a API que os papéis usam (as 14 importações de antes continuam
  valendo). Os textos foram movidos por script, sem editar. Conferência: todas as
  constantes de texto idênticas (só mudam as docstrings dos módulos) e as 21
  definições com a mesma AST, a menos dos três nomes que perderam o `_` (R8):
  `_rotulo` → `trechos.rotulo` (usado pelo compositor) e `_REGRAS_FIXAS` e
  `_REGRAS_ORIGEM` → `compositor.REGRAS_FIXAS` e `REGRAS_ORIGEM` (o verificador
  os reaproveita na revalidação). Os hashes dos testes de instruções não mudaram.
- Nenhum teste existente mudou.
- Verificação: `1526 passed, 4 deselected, 5 warnings in 79.36s`; `Contracts: 16 kept, 0 broken.`

### Tarefa 14 — camada prata em pacote e `Ingerir` em passos (2026-11-01)

- `ativos.py` (412 linhas) virou o pacote `ingestao/ativos/`: `montagem.py`
  (`montar_ativos`, ativos de arquivo, discussão e commit), `autoria.py`, `mapa.py`,
  `linha_do_tempo.py` e, **fora da árvore da spec**, `mascara.py` e `utils.py`. O
  `__init__.py` só reexporta `montar_ativos` e os 16 tetos públicos de antes
  (`from rag_fabrica.aplicacao.ingestao.ativos import ...` continua valendo).
- **Desvio 1:** a árvore pôs `Mascara` em `montagem.py`, mas `mapa.py` e
  `linha_do_tempo.py` a usam e `montagem.py` os chama, o que faria um ciclo entre
  irmãos (R5). `Mascara` ganhou o `mascara.py`, abaixo dos outros.
- **Desvio 2:** `_contagem` (a frase "N coisa(s)") é usada pelo mapa e pela linha
  do tempo. Virou `utils.contagem`, que é o caso da R17 (dentro de um pacote, genérica,
  sem importar o núcleo, usada por dois módulos); `test_utils_com_escopo` a confere.
- Sete nomes perdem o `_` por serem compartilhados (R8): `Mascara`, `contagem`
  e `de_autoria`, `de_mapa`, `de_linha_do_tempo`, que a `montagem` chama. Auditoria
  do AST: as 33 definições e constantes são idênticas depois de normalizar esses
  nomes; os textos e os tetos não mudaram.
- `Ingerir.__call__` (66 linhas, mais a explicação) virou 22, com `_embeddar`,
  `_gravar`, `_registrar` e `_resultado`, na mesma ordem: preparo, collection,
  diferença, embedding, índice, leitura do catálogo, registro e resultado. Para a
  classe caber nos 200 (chegou a 222), `_chunks` virou `chunking.chunks_do_ativo`
  (a descrição do módulo na árvore já era "Ativo → chunks") e `_logins` virou
  função do módulo. A classe tem 184 linhas. Duas exceções saíram da catraca (o módulo
  `ativos.py` e a função).
- Nenhum teste existente mudou. Verificação: `1526 passed, 4 deselected, 5 warnings
  in 79.13s`; `Contracts: 16 kept, 0 broken.`

### Tarefa 15 e fechamento da Fase 4 (2026-11-01)

- `gestao/documentos.py` (336 linhas) virou o pacote `gestao/documentos/`: `formato`,
  `regras`, `envio`, `edicao` e `leitura`, com o `__init__.py` só reexportando as 15
  classes e constantes de antes (as importações da composição, do app e dos testes não mudam).
- Cinco auxiliares privados e compartilhados perdem o `_` (R8). Quatro viram o nome sem
  o `_`: `exigir_documento`, `exigir_projeto`, `enfileirar` e `exigir_sem_remocao`. Dois
  ganham um nome descritivo: `_descricao` → `conferir_descricao`, porque `descricao` é
  o parâmetro dos casos de uso e o esconderia, e `_nome` → `nome_do_arquivo`. As 23
  definições e constantes têm a mesma AST depois de normalizar esses seis nomes.
- Nenhum teste existente mudou. A catraca não tinha exceção para este módulo (336 linhas).
- Fim da Fase 4: contextos, acoplamento, `simples`, `Responder`, fluxo e prompts, prata,
  `Ingerir` e documentos. A catraca perdeu, na fase, a pasta `aplicacao`, o `privados`, a
  classe `Responder`, três funções (`Responder.__call__`, `EstrategiaMultiagente.__call__`,
  `Ingerir.__call__`) e o módulo `ativos.py`. Sobram `composicao.py`, `app/tabelas.py`,
  `composicao.py:montar_app` e `painel_ingestao`, das Fases 5 e 6.

### Evidência do fechamento da Fase 4

```text
uv run pytest tests/arquitetura -v
15 passed
uv run pytest -q
1526 passed, 4 deselected, 5 warnings in 78.18s (0:01:18)
uv run lint-imports
Analyzed 225 files, 887 dependencies.
Contracts: 16 kept, 0 broken.
uv run python scripts/medir_arquitetura.py
Total: 15755 linhas em 182 módulos; 247 classes; 815 funções e métodos.
Grafo: 182 módulos, 543 imports internos diretos; 0 componentes cíclicas.
```

`git diff -M 61b5aec -- tests`, lido linha a linha: as linhas removidas de testes
existentes são só imports, `monkeypatch` por caminho, os dois conjuntos de caminhos
e o caminho do infrator do multiagente em `test_fronteiras.py`, e as duas asserções de
fronteira com a saída normalizada; os testes novos são `test_contextos_espelhados`
e os quatro de contrato (ordem da aplicação, entradas sem `ingestao`/`resposta`,
multiagente sem o `simples`). O relatório ganhou a seção "Depois da Fase 4".
Nenhum hash, prompt, SQL, mensagem, construtor ou dependência mudou.

**Fim da Fase 4: o humano decide se segue ou corta.** A Fase 5 (composição, tarefa 16)
é a próxima.

### Tarefa 16: composição em pacote (2026-11-01)

- `composicao.py` (655 linhas) virou o pacote `composicao/`: `settings.py` (movido com
  `git mv`, o único que lê `.env` e ambiente), `login.py`, `factories.py`,
  `servicos_worker.py` e `servicos_app.py`. O `__init__.py` só reexporta a API de antes
  (`CHAVES`, `FUSO`, `ID_LOCAL`, `MODELOS_LOCAIS`, `Configuracao`, `ModoLogin`,
  `ServicosApp`, `ServicosWorker`, `carregar_configuracao`, `montar_app`, `montar_worker`,
  `segredos_do_login`, `usuario_local` e os demais públicos), mais o módulo `factories`.
  Nada mudou para o app, o worker e as CLIs, que chamam `composicao.montar_app(...)`
  pelo atributo do pacote.
- **Desvio 1:** a árvore pôs `ModoLogin` em `login.py`, mas `Configuracao.modo_login` e
  `carregar_configuracao` o usam, e `segredos_do_login` usa `Configuracao`: ficaria um ciclo
  `settings` ↔ `login` (R5). `ModoLogin` fica em `settings.py`, com `Provedor` e `TipoEmbedder`.
- **Desvio 2:** a tabela de testes previa `composicao._fila` → `composicao.servicos_worker.fila`.
  A fila é usada também pelo app, e o app importar do módulo do worker diria o contrário do
  que a pasta conta. As fábricas do SQLite (`catalogo`, `fila`, `documentos`) e do
  armazém ficam em `factories.py`, e o teste usa `composicao.factories.fila`.
- Os auxiliares compartilhados perdem o `_` (R8): `factories.catalogo`, `fila`, `documentos`,
  `armazem`, `embedder`, `provedores` e `login.validar_login`. `factories.gerador_gemini` é
  novo, só para o `servicos_app` não montar o cliente da Gemini por conta própria.
- `montar_app` (91 linhas) virou 14, com `_montar_base` (os adaptadores, na ordem de antes:
  perfil e admins semeiam o banco ali), `_montar_responder` e seis montagens por área
  (`_projetos`, `_ingestao`, `_perfil`, `_chat`, `_contas`, `_documentos`), cada uma com o
  dicionário dos campos do `ServicosApp` que ela monta. As chaves se somam por `**`: um campo
  duplicado ou ausente falha na construção do dataclass, e a suíte o cobre. A ordem dos
  erros de configuração é a de antes (sal do pseudônimo, perfil, login, admins).
  `ServicosApp` não mudou. A maior função do pacote é `carregar_configuracao`, com 55
  linhas (não mudou); `servicos_app.py` tem 343 linhas, acima do alvo de 300 e abaixo do teto.
- Testes existentes que mudaram, todos da tabela de mudanças previstas: `test_composicao.py`
  (`composicao._embedder` → `composicao.factories.embedder`, `composicao._fila` →
  `composicao.factories.fila`, o `monkeypatch` do embedder e os dois filtros de nome de
  modelo, que agora excluem a pasta `composicao/` e usam a raiz do pacote do projeto) e
  `test_segredos.py` (só `composicao/settings.py` lê o ambiente). Duas exceções saíram da
  catraca (o módulo `composicao.py` e `montar_app`).
- Verificação: `1526 passed, 4 deselected, 5 warnings in 80.32s`; `Contracts: 16 kept,
  0 broken.`; `uv run pytest tests/arquitetura`: 15 passed.

**Fim da Fase 5: o humano decide se segue ou corta.** A Fase 6 (interface, tarefa 17) é a próxima.

### Tarefa 17: interface em `components/`, `formatters/` e `utils.py` (2026-11-01)

- `interface.py` (235 linhas) virou `app/components/`: `icones`, `campos`, `navegacao`, `tabela`
  e `estados`. `tabelas.py` (401) virou `app/formatters/`: `rotulos`, `jobs`, `repositorios`,
  `documentos`, `projetos`, `painel`, `usuarios`, `conversas` e, **fora da árvore da spec**,
  `provedores`. As definições foram movidas por script, sem editar: todas têm a mesma AST
  (só mudam três nomes que perdem o `_`, R8: `_TIPO_JOB` → `TIPO_JOB`, `_STATUS_JOB` →
  `STATUS_JOB`, `_sem_acento` → `sem_acento`). Os `__init__.py` só reexportam a API de antes
  (`from rag_fabrica.app.components import ...` e `from rag_fabrica.app.formatters import ...`
  substituem os 14 e os 17 imports). `formatters/` e `utils.py` não importam Streamlit.
- **Desvio 1:** `tabela_provedores` não cabia em nenhum módulo da lista (provedor de geração
  não é usuário nem painel). Ganhou o `formatters/provedores.py`.
- **Desvio 2:** `FUSO` deixou de passar pela interface. A página Sincronização o importa de
  `rag_fabrica.composicao`, como o chat já fazia. O `DISPONIVEL` e o `FORA_DO_INDICE` seguem
  duplicados em `components/tabela.py` e `formatters/repositorios.py`, como antes (o
  `test_cores.py` confere que são iguais); unificá-los faria o componente importar o formatter
  e mudaria o teste.
- **Desvio 3 (exceção permanente da R17):** `duracao`, `faixa_de_data` e `sem_acento` vão para
  `app/utils.py`, como manda o critério, mas cada uma tem um só chamador (a página Repositórios,
  a página do chat e `formatters/conversas.py`), e a R17 pede 2 ou mais. Duas mudanças na guarda
  `test_utils_com_escopo`: o pacote do utilitário passa a incluir os subpacotes (em `app/`, as
  páginas e os formatters, que antes não contavam), e as violações vão para a categoria `utils`
  da catraca, com motivo. Entram três exceções, que saem sozinhas quando um segundo módulo usar
  a função. **O humano decide:** manter assim, ou tirar as três funções de `utils.py` e pô-las
  ao lado do chamador (a `duracao` e a `faixa_de_data` caberiam em `formatters/`), o que muda o
  critério e o import dos testes.
- `painel_ingestao` (72 linhas) virou 13, com `_metricas`, `_avisos_de_capacidade` e
  `_job_em_execucao` no mesmo arquivo, na ordem de antes: métricas, avisos de RAM e de fila,
  legenda de ocioso, jobs em execução e fila parada. O que a página desenha não mudou.
- Testes existentes que mudaram, todos da tabela de mudanças previstas: só os imports de
  `app.interface` e `app.tabelas` (`test_interface.py`, `test_cores.py`, `test_chat.py`,
  `test_duracao.py`, `test_sessao.py`, `test_painel.py`, `test_repositorios.py`,
  `test_usuarios.py`, `test_admin.py`). Nenhuma asserção mudou. `test_dependencias.py` e a
  catraca mudaram como no desvio 3; saíram as exceções de `app/tabelas.py` e `painel_ingestao`,
  e a catraca de tamanho ficou **vazia**.
- Armadilha: `components.tabela` é a função, não o módulo (o `from ... import tabela` do
  `__init__` cobre o nome do submódulo). O README da pasta avisa.
- Verificação: `1526 passed, 4 deselected, 5 warnings in 79.16s`; `Contracts: 16 kept, 0 broken.`;
  `uv run pytest tests/arquitetura`: 15 passed; `grep streamlit app/formatters app/utils.py`: vazio.
- Sugestão, fora do escopo: uma guarda que proíba `streamlit` em `app/formatters/` (hoje só o
  `grep` da verificação confere), por contrato do import-linter.

**Fim da Fase 6: o humano decide se segue ou corta.** A Fase 7 (tarefas 18 a 20) é a última.

### Tarefa 18: espelho dos testes (2026-11-01)

- 64 arquivos movidos com `git mv` para `tests/dominio/<contexto>/` e `tests/aplicacao/<contexto>/`
  (o `multiagente/` foi para `tests/aplicacao/resposta/multiagente/`), mais 12 `__init__.py`
  vazios. `tests/aplicacao/test_segredos.py` fica na raiz, como `aplicacao/segredos.py`.
- Única mudança dentro de arquivo: 22 linhas de import (`tests.aplicacao.multiagente` →
  `tests.aplicacao.resposta.multiagente` e `tests.aplicacao.test_X` → `tests.aplicacao.<contexto>.test_X`),
  em 16 arquivos, dos testes que importam o `mundo` ou fixtures de outro teste. Nenhuma asserção mudou.
- Critério de escolha do contexto: o de `src/` que o teste mais importa; os que cruzam contextos
  ficam com o do caso de uso que dá nome ao teste. Tabela em `revisao-2026.md`.
- Sugestão, fora do escopo: uma guarda `tests/arquitetura/` que exija a pasta do contexto para todo
  teste de domínio e de aplicação (hoje só `src/` é conferido).
- Verificação: `1526 passed, 4 deselected, 5 warnings in 79.94s`; `Contracts: 16 kept, 0 broken.`

### Tarefa 19: dependências (2026-11-01)

- Auditoria dos imports de `src/` contra o `pyproject.toml`: toda dependência declarada tem uso
  (o `torchvision` é o caso sem import direto, já comentado), então **nenhuma saiu**.
- `altair>=6.3.0` e `pandas>=3.0.6` declaradas, com o piso das versões do lock. O `uv lock` só
  acrescentou quatro linhas em `uv.lock`; nenhuma versão, hash de pacote ou de modelo mudou.
- Verificação: `uv sync --locked` sem erro; `chromadb`, `google.genai`, `pypdf`, `dotenv`,
  `sentence_transformers`, `torch`, `torchvision`, `streamlit`, `authlib`, `pandas` e `altair`
  importam (`torch 2.14.1+cpu`). O `Dockerfile` usa `uv sync --locked`, então o lock novo basta.
- O aviso `VIRTUAL_ENV=/home/galves/tcc/.venv does not match` é do shell do humano, não do projeto.

### Tarefa 20: relatório final e conferência dos documentos (2026-11-01)

- `revisao-2026.md` ganhou "Depois da Fase 7": antes e depois (módulos, funções, tetos, pastas,
  ciclos, imports, contratos, testes, dependências), a decisão de cada ponto do "antes", as
  exceções permanentes, a conferência dos caminhos antigos e o que a entrega rende para o texto.
- `visao-geral.md`: a seção "Contextos do domínio" virou "Contextos" (domínio e aplicação), com a
  figura da ordem entre eles e a de pacotes por camada, e "Regras de arquitetura" ganhou a tabela
  R1 a R17 com o que confere cada regra. Saiu a frase "passa a espelhar na tarefa 9", que ficou velha.
- `references/arquitetura.md` da skill: 16 contratos (eram 9), contextos, guardas da catraca e o
  espelho dos testes.
- `grep` dos 62 módulos que saíram (com barra e com ponto) nos documentos vivos: cinco menções
  corrigidas (`.claude/commands/revisar.md`, `capacidade.md` ×2, `modelos.md`, `aprendizados.md`).
  Specs finalizadas e abandonadas, ADRs, `docs/contexto/`, o histórico do `estado.md` e as saídas reais do
  relatório ficam com os caminhos da época.
- **Exceção da R17 mantida:** as três funções de `app/utils.py` seguem na catraca (categoria `utils`)
  e no relatório como exceções permanentes. A decisão entre mantê-las ou pô-las ao lado do chamador
  é do humano e continua em aberto; não foi tomada nesta sessão.
- `AGENTS.md` não mudou nesta tarefa: já cita `composicao/settings.py`, `tests/arquitetura/` e
  `scripts/medir_arquitetura.py` desde as tarefas 1, 2 e 16.

### Tarefa 22: R17 sem exceção (2026-11-02)

Decisão do humano no `/revisar`: as três funções de `app/utils.py` com um só chamador foram para
junto dele, e `app/utils.py` saiu. A "Estrutura esperada" e o critério da Fase 6 citam
`app/utils.py`; ficam como registro do plano. `duracao` foi para `formatters/jobs.py`,
`faixa_de_data` para `formatters/conversas.py` (as duas reexportadas por `formatters`), e
`sem_acento` voltou a ser privada em `formatters/conversas.py`, onde está o único uso. Os corpos não
mudaram. Nos testes, só mudou o import de `duracao` (`test_duracao.py`) e de `faixa_de_data`
(`test_chat.py`). A catraca ficou sem nenhuma exceção. A N2 e a R17 continuam permitindo `utils.py`
com escopo; o único hoje é `aplicacao/ingestao/ativos/utils.py`.

```text
uv run pytest -q
1526 passed, 4 deselected, 5 warnings
uv run lint-imports
Contracts: 16 kept, 0 broken.
```
