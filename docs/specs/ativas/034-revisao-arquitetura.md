# SPEC-034: Revisão da arquitetura: módulos por responsabilidade, acoplamento e dependências

- **Status:** Aprovada (2026-11-01)
- **Tipo:** refactor
- **Requisitos:** RNF01, RNF08
- **CBBs (KM):** A4
- **ADRs relacionados:** ADR-0005, ADR-0016, ADR-0021, ADR-0023, ADR-0025
- **Depende de:** nenhuma; antecipada pelo humano em 2026-11-01, antes da SPEC-004 (era SPEC-011)
- **Marco:** Complementos (indispensável para o humano; antecipada para antes da rodada)
- **Branch:** `refactor/034-revisao-arquitetura`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O código fica mais fácil de ler, de manter e de descrever no Cap. 4, sem mudar o comportamento. A entrega fixa regras de projeto, conferidas por teste, e leva o código até elas, numa ordem de execução que deixa a suíte verde a cada passo. Pedido do humano no roadmap de 2026-10-21, confirmado como indispensável no de 2026-10-30 (segundo) e antecipado e ampliado no `/plano` de 2026-11-01.

1. **Regras de projeto escritas e conferidas.** Tamanho de módulo, classe e função; responsabilidade e nome de módulo; forma dos pacotes; símbolo privado; ciclos; direção das dependências. Cada regra tem um teste ou um contrato do import-linter, e as exceções ficam numa lista que só pode encolher (catraca).
2. **Módulos por responsabilidade.** Os módulos extensos são divididos dentro das camadas de portas e adaptadores: o domínio por etapa do dado, as portas por área, o adaptador SQLite por agregado, o GitHub por consulta, a aplicação por caso de uso e por papel, a composição por processo.
3. **Menos acoplamento.** Somem os dois ciclos do domínio. O modo multiagente deixa de importar auxiliares do modo simples, que passa a ser só a queda. Nenhum módulo importa símbolo privado de outro. Os casos de uso dependem da porta mais estreita que usam.
4. **Funções legíveis.** As orquestrações longas (`Responder`, `EstrategiaMultiagente`, `Ingerir`, `registrar_consulta`, `montar_app`, o painel de ingestão) viram passos nomeados, na mesma ordem de hoje.
5. **Dependências revisadas.** Cada dependência do `pyproject.toml` tem o uso conferido, e a importada direto pelo código, mas só presente como dependência de outra, passa a ser declarada.
6. **Documentação acompanha o código.** Cada tarefa atualiza os documentos que citam o que ela mexe, no mesmo commit, e um teste confere que o README de cada pacote cita cada módulo dele.

O que mudou no `/plano` (2026-11-01), com a liberdade dada pelo humano para refletir a arquitetura nova e o pedido de um plano mais completo que o padrão:

- O levantamento mostrou dois ciclos no domínio, o multiagente preso ao `simples.py` por seis auxiliares, um símbolo privado importado por outro caso de uso, seis funções acima de 60 linhas e duas bibliotecas importadas direto sem estar declaradas (`pandas`, `altair`).
- A spec passou a ter regras de projeto, testes de arquitetura com catraca, fases de execução, estrutura esperada de `src/` e documentação por tarefa.
- O escopo cresceu: GitHub, documentos, `Responder`, fluxo multiagente, `Ingerir`, tabelas da interface e a segregação da porta `Catalogo` em portas estreitas, sem mudar construtor nem fake.
- O `dominio/modelos.py` sai, em vez de só encolher: o nome "modelos" colide com os modelos de LLM (`aplicacao/modelos.py`, `adaptadores/modelos.py`, Admin › Modelos).
- A spec passou de dez critérios. A nota que mandava dividir em duas foi trocada por fases dentro de uma spec só, com corte possível no fim de qualquer fase.

## Fora do escopo

- Mudar comportamento, interface, layout, esquema do SQLite, collections, prompts, `INSTRUCOES` ou hashes. Um defeito achado vira sugestão nesta spec ou um `/hotfix`.
- Trocar a arquitetura de portas e adaptadores, a stack ou o banco (exigiriam ADR).
- Mudar construtor de caso de uso, de adaptador ou de serviço, ou os fakes dos testes. A segregação da porta `Catalogo` é só de tipo: o `Catalogo` continua existindo como a soma das portas estreitas.
- Renomear casos de uso, portas, entidades ou funções públicas usadas fora do módulo. Só módulos mudam de lugar; símbolo privado que passa a ser compartilhado perde o `_`.
- Mover arquivos de teste ou reorganizar `tests/`. Os testes de SQLite já estão por agregado; o espelho completo de `src/` em `tests/` fica como sugestão.
- Dividir as páginas de `app/app_pages/` em vários arquivos; nelas, só extração de função no mesmo arquivo.
- Expor o núcleo por API (SPEC-035).
- Otimização de desempenho (os dados da SPEC-049 viram sugestão).
- Ferramenta de análise nova como dependência. A medida e os testes de arquitetura usam `ast` e o `grimp`, que já vem com o import-linter.

## Pronto quando

Agrupados pela fase que os fecha.

**Fase 0, guardas**

- [ ] O relatório `docs/arquitetura/revisao-2026.md` traz, antes e depois, as linhas por módulo, as funções e classes acima do limite, as importações entre pacotes, os ciclos e as dependências do `pyproject.toml`, com a decisão de cada ponto. Os números saem de `scripts/medir_arquitetura.py`.
- [ ] `tests/arquitetura/` confere as regras de projeto: tamanho de módulo, classe e função; `__init__.py` que só reexporta, com `__all__` coerente; nenhum símbolo privado importado de outro módulo em `src/`; nenhum `TYPE_CHECKING` no núcleo; README de cada pacote citando cada módulo. As exceções ficam numa lista com motivo, que cada fase encolhe; um teste falha se uma exceção listada já não é necessária. No fim, a lista só tem exceções permanentes justificadas no relatório.

**Fases 1 e 2, núcleo**

- [ ] O `dominio/modelos.py` (439 linhas) fica dividido em `repositorio`, `fontes`, `captura`, `indice` e `resposta`, sem ciclo e sem `TYPE_CHECKING`, e `from rag_fabrica.dominio import X` continua valendo.
- [ ] As portas (`portas/__init__.py`, 608) ficam em módulos por área. O `Catalogo` passa a ser a soma de quatro portas estreitas (`CatalogoRepositorios`, `CatalogoInventario`, `CatalogoProjetos`, `RegistroConsultas`), e cada caso de uso anota a porta mais estreita que usa. `from rag_fabrica.portas import X` continua valendo.

**Fase 3, adaptadores**

- [ ] O adaptador SQLite (`adaptadores/sqlite/__init__.py`, 1.211) fica dividido por agregado: banco e migrações, repositórios, inventário, projetos, consultas, perfis, agenda, usuários, fila, conversas, feedback e documentos. O `CatalogoSqlite` é a composição das quatro partes que implementam as portas estreitas, e `registrar_consulta` (95 linhas) vira passos.
- [ ] O adaptador GitHub (`adaptadores/github.py`, 398) vira pacote: cliente, textos GraphQL, organização, rastreador, identidades e conversão dos nós.

**Fase 4, aplicação**

- [ ] Os auxiliares comuns aos dois modos saem de `aplicacao/simples.py`: busca e junção dos trechos para `recuperacao.py`, citações e marcadores da saída para `saida.py`, `Pedido` e `Registro` para `estrategia.py`. No multiagente, só `fluxo.py` importa `simples`, para a queda. `_da_pessoa` vira `acesso.conversa_da_pessoa`; `identificacao` e `nome_colecao` vão para `colecoes.py`.
- [ ] A camada prata (`aplicacao/ativos.py`, 412) e os documentos (`aplicacao/documentos.py`, 336) viram pacotes. O `Responder`, a `EstrategiaMultiagente` e o `Ingerir` ficam com a orquestração em passos nomeados, cada passo abaixo do teto de função, e o registro da consulta sai do `Responder` para `registro_consulta.py`.

**Fases 5 e 6, composição e borda**

- [ ] A composição (`composicao.py`, 655) vira pacote (configuração, login, provedores, serviços do app, serviços do worker), e `montar_app` vira montagens por área. `composicao.montar_app`, `carregar_configuracao`, `montar_worker` e os demais nomes usados pelo app e pela CLI continuam valendo.
- [ ] Na interface, `app/tabelas.py` (401) fica dividido entre rótulos e tabelas, e `painel_ingestao` (71 linhas) vira funções no mesmo arquivo, sem mudar o que a página desenha.

**Fase 7, fronteiras e dependências**

- [ ] Contratos novos do import-linter (RNF01): sem ciclos entre módulos irmãos (`acyclic_siblings`); adaptadores independentes entre si (`independence`) e importados só pela composição (`protected`); interface e CLIs sem importar portas; multiagente sem o modo simples, salvo o `fluxo`. `uv run lint-imports` passa, e cada contrato novo tem em `tests/test_fronteiras.py` um teste que planta um infrator e espera a quebra.
- [ ] Dependências: o relatório confere o uso de cada uma; a sem uso sai; `pandas` e `altair` passam a ser declaradas com o piso da versão do lock. O `uv.lock` é atualizado, `uv sync --locked` passa e as bibliotecas críticas continuam importando (RNF08).

**Em toda a entrega**

- [ ] `uv run pytest` e `uv run lint-imports` passam no fim de cada tarefa. No diff dos testes que já existiam, só mudam import, caminho de arquivo nos testes de fronteira e o alvo de `monkeypatch` ou de chamada (módulo e nome) de um símbolo que mudou de lugar ou perdeu o `_`; nenhuma asserção muda. Os testes novos são só os de `tests/arquitetura/` e os dos contratos novos. O `/verificar` lê o diff de `tests/` linha a linha.
- [ ] Cada tarefa atualiza, no mesmo commit, os documentos que citam o que ela mexe (tabela "Documentação por tarefa"). No fim, um `grep` dos caminhos antigos não acha nada nos documentos vivos: `visao-geral.md`, `rag-agentico.md`, `modelos.md`, os READMEs dos pacotes, o `AGENTS.md` e `references/arquitetura.md` da skill.
- [ ] Passo manual: o app e o `rag-worker` sobem pelo Compose e respondem uma pergunta com fonte clicável, nos dois modos.

## Plano

### Rastreio

| Parte | Requisito | CBB (KM) | Métrica |
| --- | --- | --- | --- |
| Regras de projeto, divisão dos módulos e contratos | RNF01 (portas e adaptadores conferidos pelo import-linter) | KM A4 (o artefato como plataforma de KM, mantida e descrita) | Linhas por módulo, funções e classes acima do teto, ciclos e contratos, antes e depois |
| Revisão das dependências | RNF08 (stack declarada e reprodutível) | KM A4 | Dependências com uso conferido; `uv sync --locked` |
| Sem mudança de comportamento | RF19 e RNF03 (a rodada usa o mesmo `responder`) | — | Suíte inteira sem mudança de asserção; hashes das `INSTRUCOES` iguais |

A entrega não mexe em métrica da avaliação. Antecipada, ela entra antes da rodada: o commit avaliado já é o código revisado.

### Regras de projeto

Valem para esta entrega e para todo código novo depois dela. O relatório as registra, e a seção "Regras de arquitetura" de `visao-geral.md` passa a citá-las.

| # | Regra | Por quê | Conferida por |
| --- | --- | --- | --- |
| R1 | Dependências apontam para o núcleo: `app` e `cli` → `composicao` → `adaptadores` → `aplicacao` → `portas` → `dominio` (ADR-0005) | Trocar tecnologia é trocar adaptador (RNF01) | Contrato de camadas (já existe) |
| R2 | A composição é o único ponto que conhece adaptador concreto e o único que lê `.env` e ambiente | Raiz de composição única; segredos não saem dali (RNF05) | Contrato `protected` (novo); `test_segredos.py` |
| R3 | Adaptadores não se importam entre si | Um adaptador cai sem levar outro | Contrato `independence` (novo) |
| R4 | Interface e CLIs importam só aplicação, domínio e composição | Elas chamam casos de uso, não portas (RNF01) | Contrato `forbidden` (novo) |
| R5 | Sem ciclo entre módulos irmãos, nem disfarçado por `TYPE_CHECKING` no núcleo | Ciclo é responsabilidade mal cortada | Contrato `acyclic_siblings` (novo); `tests/arquitetura/` |
| R6 | Um módulo, uma responsabilidade: um agregado, uma família de casos de uso, uma área de portas ou um papel. O nome do módulo diz qual; nada de `modelos`, `utils`, `comum` ou `helpers` | O leitor acha o código pelo nome | Revisão no `/verificar`; relatório |
| R7 | Módulo com alvo de 300 linhas e teto de 400; classe com teto de 200; função ou método com alvo de 40 e teto de 60 | Cabe numa tela de leitura; o teto de 400 é o do roadmap de 2026-10-30 | `tests/arquitetura/`, com catraca |
| R8 | Símbolo com `_` não sai do módulo. O que é compartilhado é público, sem `_`, no módulo da sua responsabilidade | O privado pode mudar sem aviso | `tests/arquitetura/` (só `src/`; o teste de um módulo pode ler o privado dele) |
| R9 | `__init__.py` de pacote só tem docstring, imports e `__all__`; o `__all__` lista exatamente o que ele reexporta | API pública num lugar só; lógica nunca escondida no `__init__` | `tests/arquitetura/` |
| R10 | Todo pacote tem `__init__.py` | O import-linter só confere pacotes com `__init__.py` (aprendizados, 2026-10-18) | `tests/arquitetura/` |
| R11 | Portas são `Protocol`s estreitos, por papel; quem usa várias recebe a soma. Entidades são `dataclass`; caso de uso recebe dependências pelo construtor | Segregação de interface; teste com fake | Revisão; tipo anotado nos casos de uso |
| R12 | O README de cada pacote tem uma linha por módulo e subpacote | A documentação acompanha a divisão | `tests/arquitetura/` |
| R13 | Mover não muda comportamento: o texto de prompt, as `INSTRUCOES`, as consultas SQL e GraphQL e as mensagens ao usuário mudam de arquivo sem mudar de conteúdo | A rodada e os hashes registrados continuam valendo (RNF03) | Testes de hash e suíte sem mudança de asserção |

Exceções permanentes previstas: nenhuma de módulo. Se uma aparecer, o motivo vai para a lista da catraca e para o relatório.

### Estado de partida

Medido no `/plano` com `ast` e `grimp` (2026-11-01, `dev` em `964e358`): 14.505 linhas em `src/`, 790 funções, 6 delas acima de 60 linhas, e 1.383 testes no último registro.

| Módulo | Linhas | Problema |
| --- | --- | --- |
| `adaptadores/sqlite/__init__.py` | 1.211 | Nove classes num arquivo; `CatalogoSqlite` com 373 linhas e quatro agregados; `registrar_consulta` com 95 |
| `composicao.py` | 655 | Configuração, login, provedores e montagem dos dois processos juntos; `montar_app` com 91 |
| `portas/__init__.py` | 608 | Todas as portas no `__init__`; `Catalogo` com quatro papéis |
| `dominio/modelos.py` | 439 | Da camada bruta à resposta num arquivo; dois ciclos por `TYPE_CHECKING`; nome confunde com LLM |
| `aplicacao/ativos.py` | 412 | Arquivo, discussão, commit, autoria, mapa e linha do tempo juntos |
| `app/tabelas.py` | 401 | Rótulos e tabelas juntos |
| `adaptadores/github.py` | 398 | Cliente, consultas, três adaptadores e conversão juntos |
| `aplicacao/simples.py` | 392 | Estratégia simples e auxiliares que o multiagente usa |
| `aplicacao/responder.py` | 366 | `Responder` com 256 linhas; `__call__` com 105 |
| `aplicacao/documentos.py` | 336 | Dez casos de uso e a validação do formato |
| `aplicacao/ingerir.py` | 310 | `__call__` com 66 linhas; `identificacao` e `nome_colecao` usados fora |
| `aplicacao/multiagente/fluxo.py` | 264 | `__call__` com 131 linhas |
| `app/app_pages/repositorios.py` | 354 | `painel_ingestao` com 71 linhas |

Acoplamento: ciclos `dominio.modelos` ↔ `agentes` e `modelos` ↔ `inventario`; `multiagente.ferramentas` e `fluxo` importam auxiliares de `simples`; `feedback` importa `conversas._da_pessoa`; `indexacao_documentos` importa do `ingerir`. Já certo: adaptadores não se importam, interface não importa portas, aplicação sem ciclo, e o README de cada pacote cita cada módulo (só `app/app_pages/` não tem README).

Testado no `/plano` contra o código de hoje, com uma cópia do `pyproject.toml` (os nove contratos atuais e quatro dos novos): 12 passam e só o de ciclos quebra, nos dois pontos do domínio. O contrato do multiagente não entrou no teste; quebra hoje por construção.

### Estrutura esperada

Só o que muda; o resto de `src/rag_fabrica/` fica como está. `*` marca pacote cujo `__init__.py` só reexporta.

```text
dominio/
  repositorio.py        Repositorio
  fontes.py             TipoFonte, Fonte (rótulo e link da citação)
  captura.py            Arquivo, Captura, Comentario, Discussao, MensagemCommit (camada bruta)
  indice.py             Ativo, RepositorioIndexado, Chunk, ResultadoIngestao, Estimativa
  resposta.py           Trecho, OrigemAbstencao, Resposta, Geracao, Consulta
  (modelos.py sai; agentes → fontes; inventario → repositorio)
portas/ *
  coleta.py             Coletor, Historico, Organizacao, Rastreador, Identidades
  indice.py             Vetor, Embedder, IndiceVetorial
  geracao.py            Gerador, ModeloEscolhido, ProvedorIndisponivel, CadeiaModelos, ProvedoresGeracao, Observador
  catalogo.py           CatalogoRepositorios, CatalogoInventario, CatalogoProjetos, RegistroConsultas, Catalogo (a soma)
  perfis.py             Perfis
  agenda.py             Agenda
  fila.py               Fila
  conversas.py          Conversas, Feedbacks
  usuarios.py           Usuarios, Pseudonimizador
  documentos.py         Documentos, ArmazemDocumentos, Extrator
  relogio.py            Relogio
adaptadores/
  sqlite/ *
    banco.py            Banco (conexão, WAL, migrações), data e iso, id_repositorio
    repositorios.py     RepositoriosSqlite (repositórios, ramos, pausa, remoção)
    inventario.py       InventarioSqlite
    projetos.py         ProjetosSqlite (projetos, membros, acesso)
    consultas.py        ConsultasSqlite (registrar em passos, listar, consulta registrada)
    catalogo.py         CatalogoSqlite(RepositoriosSqlite, InventarioSqlite, ProjetosSqlite, ConsultasSqlite)
    perfis.py           PerfisSqlite
    agenda.py           AgendaSqlite
    usuarios.py         UsuariosSqlite
    fila.py             FilaSqlite e o JSON do progresso
    conversas.py        ConversasSqlite e o JSON da resposta
    feedback.py         FeedbacksSqlite
    documentos.py       DocumentosSqlite
    migracoes/          sem mudança
  github/ *
    cliente.py          URL_GRAPHQL, ErroGitHub, ClienteGraphQL
    graphql.py          textos das consultas GraphQL, sem mudar o conteúdo (o nome evita confusão com o log `consultas`)
    conversao.py        nós do GraphQL → Discussao, Comentario, datas e login
    organizacao.py      OrganizacaoGitHub
    rastreador.py       RastreadorGitHub e a camada bruta das discussões
    identidades.py      IdentidadesGitHub
aplicacao/
  acesso.py             + conversa_da_pessoa
  colecoes.py           identificacao, nome_colecao
  estrategia.py         Pedido, Registro (o contrato entre o Responder e as estratégias)
  recuperacao.py        buscar_nos_repositorios, no_ramo, com_mapa, abaixo_do_limiar, por_colecao, em_ordem_cronologica, juntar_trechos
  saida.py              citações, com_fontes, abstencao_do_modelo, recusa_da_politica, RECUSA_DA_POLITICA, RESPOSTA_SEM_TRECHOS
  simples.py            EstrategiaSimples, hash_simples, HASH_SIMPLES
  registro_consulta.py  monta a Consulta do registro (sai do Responder)
  responder.py          Responder: perfil, escopo, reescrita, estratégia, sugestão e registro, em passos
  ramos.py              + o aviso do ramo, sem LLM (sai do Responder)
  ingerir.py            Ingerir em passos; selecionar_ramos
  ativos/ *
    montagem.py         montar_ativos, Mascara, ativos de arquivo, discussão e commit
    autoria.py          ativos A5
    mapa.py             mapa do repositório
    linha_do_tempo.py   linha do tempo por período
  documentos/ *
    formato.py          formato_do_arquivo, TAMANHO_MAXIMO, FORMATOS_ACEITOS
    regras.py           exigir_documento, exigir_projeto, enfileirar, descricao, exigir_sem_remocao
    envio.py            Envio, EnviarDocumento, EnviarVersao
    gestao.py           VincularDocumento, DesvincularDocumento, EditarDescricao, SolicitarRemocaoDocumento, ReindexarDocumento
    leitura.py          EstadoDocumento, ListarDocumentos, AbrirDocumento, BaixarOriginal
  multiagente/fluxo.py  EstrategiaMultiagente em passos: planejar, buscar, especialistas, compor, verificar
composicao/ *
  configuracao.py       CHAVES, Configuracao, ConfiguracaoInvalida, TipoEmbedder, Provedor, carregar_configuracao (único que lê .env e ambiente)
  login.py              ModoLogin, ID_LOCAL, usuario_local, segredos_do_login, conferência das credenciais
  provedores.py         MODELOS_LOCAIS, embedder, provedores de geração
  servicos_worker.py    ServicosWorker, montar_worker, fila, catálogo, documentos, armazém
  servicos_app.py       ServicosApp, montar_app em montagens por área, FUSO
app/
  rotulos.py            rótulos de papel, classe, visibilidade, status e duração
  tabelas.py            tabelas das páginas
  app_pages/README.md   novo: uma linha por página
scripts/
  medir_arquitetura.py  medida do relatório
tests/arquitetura/      testes das regras R5, R7 a R10 e R12, com a catraca
```

Detalhes que a árvore não mostra:

- **SQLite.** Cada parte do catálogo implementa uma porta estreita sozinha, sobre o mesmo `Banco`. As migrações continuam achadas por `importlib.resources` sobre o pacote `adaptadores.sqlite`, que não muda.
- **Composição.** `montar_worker` e `montar_app` chamam o embedder pelo módulo (`provedores.embedder(config)`), não por um nome importado, para que o `monkeypatch` dos testes o alcance.
- **Interface.** O app chama `composicao.montar_app(composicao.carregar_configuracao())` pelo atributo do pacote, então o `monkeypatch` das páginas segue igual.
- **Hashes.** `hash_simples` e as `INSTRUCOES` não mudam de texto. Os testes de hash que já existem conferem.

### Ordem de execução

De dentro para fora, depois das guardas. O núcleo vem primeiro porque tudo depende dele: com o `__init__` reexportando, as camadas de fora não precisam mudar de import a cada passo, e cada fase termina com a suíte e os contratos verdes. A catraca da Fase 0 faz de cada fase um número que só cai.

| Fase | Tarefas | Ataca | Por que nesta ordem | Fecha com |
| --- | --- | --- | --- | --- |
| 0. Guardas | 1, 2 | Medida, testes de arquitetura com a catraca, README de `app_pages`, três contratos que já passam | Primeiro trava, depois mexe: nenhum passo seguinte piora o que já está certo | Relatório "antes"; catraca com 6 módulos acima de 400 linhas, 2 classes acima de 200 (`CatalogoSqlite`, `Responder`) e 6 funções acima de 60 |
| 1. Domínio | 3 | `dominio/modelos.py`, ciclos | Base de tudo; libera o contrato de ciclos | Contrato `acyclic_siblings` entra |
| 2. Portas | 4 | `portas/`, `Catalogo` estreito, anotações nos casos de uso | Os adaptadores e a aplicação se dividem contra portas já estreitas | Casos de uso com a porta mais estreita |
| 3. Adaptadores | 5, 6 | SQLite, GitHub | O maior módulo; as partes do SQLite seguem as portas da Fase 2 | Catraca sem `sqlite` e `github` |
| 4. Aplicação | 7 a 12 | Acoplamento pequeno, `simples`, `Responder`, fluxo, prata, documentos, `Ingerir` | Depende das portas e do domínio prontos; o `simples` antes do `Responder` e do fluxo, que importam dele | Contrato do multiagente entra |
| 5. Composição | 13 | `composicao/` | Importa tudo; dividi-la por último evita refazer os imports dela | Catraca sem `composicao` |
| 6. Borda | 14 | `tabelas`, `painel_ingestao` | Só a interface; não afeta o núcleo | Catraca só com exceções permanentes |
| 7. Fechamento | 15, 16 | Dependências, relatório "depois", conferência dos documentos | Mede o resultado de tudo | Todos os critérios |

### Como os testes preservam a arquitetura

Três camadas de proteção, todas no `uv run pytest`:

1. **Contratos do import-linter** (`pyproject.toml`), conferidos por `test_contratos_passam`. Cobrem direção (R1), proteção (R2), independência (R3), borda (R4), ciclos (R5) e o multiagente. Cada contrato novo ganha um teste de quebra em `test_fronteiras.py`, no padrão dos que existem: copia o pacote para `tmp_path`, planta um infrator e espera a falha. Assim também é pego um contrato que deixa de valer por erro de configuração.
2. **Testes de arquitetura** (`tests/arquitetura/`, novos, só com `ast` e `pathlib`):

   | Teste | Regra | Catraca |
   | --- | --- | --- |
   | `test_tamanho_dos_modulos`, `test_tamanho_das_classes`, `test_tamanho_das_funcoes` | R7 | Dicionário `EXCECOES = {caminho: motivo}`. Falha se algo novo passa do teto e se uma exceção listada já cabe no teto, para a lista só encolher |
   | `test_init_so_reexporta`, `test_all_coerente` | R9 | Começa com `portas/__init__.py` e `adaptadores/sqlite/__init__.py` listados |
   | `test_privado_nao_sai_do_modulo` | R8 | Começa com `aplicacao/feedback.py → conversas._da_pessoa` |
   | `test_sem_type_checking_no_nucleo` | R5 | Começa com `dominio/modelos.py` |
   | `test_todo_pacote_tem_init` | R10 | Sem exceção |
   | `test_readme_cita_cada_modulo` | R12 | Sem exceção, depois do README de `app_pages` |

3. **A suíte de comportamento**, sem mudança de asserção. É ela que prova que a divisão não mudou o que o sistema faz: o `responder`, a ingestão, o SQLite, a interface pelo `AppTest` e os hashes das instruções. O que pode mudar num teste existente está no critério "Em toda a entrega". Os casos já mapeados:

   | Teste | Muda | Tarefa |
   | --- | --- | --- |
   | `test_fronteiras.py` (`test_so_o_worker_escreve_o_progresso_do_job`, `test_so_o_worker_grava_documento_no_indice`) | Caminho de quem define o método: `portas/fila.py`, `portas/indice.py`, `adaptadores/sqlite/fila.py` | 4, 5 |
   | `test_segredos.py`, `test_composicao.py` (filtros de nome de modelo) | `composicao.py` vira `composicao/configuracao.py` ou o pacote `composicao/` | 13 |
   | `test_composicao.py` | `composicao._embedder` → `composicao.provedores.embedder`; `composicao._fila` → `composicao.servicos_worker.fila` | 13 |
   | Testes do GitHub | `monkeypatch` de `github.URL_GRAPHQL` → `github.cliente.URL_GRAPHQL` | 6 |
   | `test_em_andamento_resposta.py` | `_resposta`, `_resposta_json` de `adaptadores.sqlite` → `adaptadores.sqlite.conversas` | 5 |
   | Imports de `dominio.modelos`, `aplicacao.simples`, `aplicacao.responder` (`juntar_trechos`, `em_ordem_cronologica`) e `aplicacao.ingerir` (`nome_colecao`) | Módulo novo | 3, 8, 7 |

Cada tarefa roda `uv run pytest` e `uv run lint-imports` antes do commit. Se um teste existente pedir mudança fora dessa lista, a tarefa para e a mudança vai para "Desvios e notas" antes de seguir.

### Documentação por tarefa

A documentação muda junto com o código, no mesmo commit, e o `test_readme_cita_cada_modulo` impede o README do pacote de ficar para trás. O relatório ganha, a cada fase, a linha "depois" dela.

| Tarefa | Documentos |
| --- | --- |
| 1, 2 | `revisao-2026.md` (antes, regras), `app/app_pages/README.md` (novo), `AGENTS.md` (comando da medida e de `tests/arquitetura/`) |
| 3 | `dominio/README.md`; `visao-geral.md` (linha `dominio/`) |
| 4 | `portas/README.md`; `visao-geral.md` (linha `portas/`) |
| 5, 6 | `adaptadores/README.md`, `adaptadores/sqlite/README.md`, `adaptadores/github/README.md` (novo); `visao-geral.md` (linha `adaptadores/`) |
| 7 a 12 | `aplicacao/README.md`, `aplicacao/multiagente/README.md`, `aplicacao/ativos/README.md` e `aplicacao/documentos/README.md` (novos); `visao-geral.md` (linha `aplicacao/`, "Fluxo de uma pergunta", "Modo multiagente"); `rag-agentico.md` e `modelos.md` (apontamentos de código) |
| 13 | `composicao/README.md` (novo); `src/rag_fabrica/README.md`; `visao-geral.md` (linha `composicao.py`); `AGENTS.md` ("Só o módulo de composição lê o `.env`" passa a citar `composicao/configuracao.py`) |
| 14 | `app/README.md`; `docs/arquitetura/interface.md`, se citar `tabelas.py` |
| 15 | `revisao-2026.md` (dependências) |
| 16 | `revisao-2026.md` (depois, decisões, exceções); `visao-geral.md` ("Regras de arquitetura" com R1 a R13); `references/arquitetura.md` da skill; `grep` final dos caminhos antigos; `docs/memoria/aprendizados.md`, se surgir armadilha |

Specs finalizadas e abandonadas, ADRs e `docs/contexto/` não se reescrevem: citam os caminhos da época.

### Dependências

| Dependência | Uso | Decisão prevista |
| --- | --- | --- |
| `chromadb` | `adaptadores/chroma.py` | Fica |
| `google-genai` | `adaptadores/gemini.py` (geração e `RAG_EMBEDDER=gemini`) | Fica |
| `pypdf` | `adaptadores/documentos.py` | Fica |
| `python-dotenv` | composição | Fica |
| `sentence-transformers`, `torch` | `adaptadores/local.py` | Ficam |
| `torchvision` | Sem import direto; o processador do EmbeddingGemma 2 o exige | Fica, com o comentário que já existe |
| `streamlit[auth]` | Interface; o extra traz o `authlib` do `st.login` | Fica |
| `pandas`, `altair` | Importadas direto em `app/interface.py` e `app_pages/painel.py`, mas só presentes como dependência do Streamlit | Passam a ser declaradas, com o piso do lock (`pandas>=3.0.6`, `altair>=6.3.0`). Não entram no ambiente, porque já estão nele; declarar evita que uma versão nova do Streamlit as tire sem aviso |
| `import-linter`, `pytest` (dev) | CI | Ficam; o `grimp` da medida vem com o import-linter |

Se a medida achar uma dependência sem uso, ela sai e o relatório diz por quê.

### Verificação de cada critério

| Critério | Como |
| --- | --- |
| Relatório | `uv run python scripts/medir_arquitetura.py` antes e depois, com a saída no relatório |
| Regras de projeto | `uv run pytest tests/arquitetura -v`; a lista de exceções no fim |
| Domínio, portas, adaptadores, aplicação, composição, borda | Árvore de `src/`; `grep` de `dominio.modelos`, `_da_pessoa`, `TYPE_CHECKING` e de `simples` em `multiagente/`; a suíte |
| Contratos | `uv run lint-imports`; os testes de quebra |
| Dependências | `uv lock`; `uv sync --locked`; um `python -c` que importa `chromadb`, `google.genai`, `pypdf`, `dotenv`, `sentence_transformers`, `torch`, `torchvision`, `streamlit`, `authlib`, `pandas` e `altair` |
| Testes | `uv run pytest`; `git diff dev -- tests/` lido linha a linha contra a tabela de mudanças previstas |
| Documentação | `grep` dos caminhos antigos nos documentos vivos; `test_readme_cita_cada_modulo` |
| Passo manual | `docker compose -f docker/compose.yaml up --build -d` e uma pergunta no chat com `MODO_MULTIAGENTE` ligado e desligado |

### Riscos

| Risco | Mitigação |
| --- | --- |
| Tempo: cerca de 9 h, a maior parte das cerca de 12 h de desenvolvimento que restam, antes do golden e da rodada | Corte no fim de qualquer fase: o que fica pronto é coerente (suíte verde, documentos em dia, catraca com o que sobrou). As fases que faltarem viram sugestão. Mínimo útil: Fases 0 a 3 (cerca de 4 h) |
| Extrair passos do `Responder` e do fluxo multiagente muda comportamento sem querer | Só extração de método, na mesma ordem de hoje e com os mesmos argumentos; a suíte do `responder` e do multiagente roda a cada passo; nenhuma regra fixa muda de texto |
| `monkeypatch` num nome reexportado não alcança quem chama pelo módulo novo, e o teste carrega o embedder real | Chamada pelo módulo (`provedores.embedder`); o teste falha alto se o alvo errar (sem rede, sem pesos) |
| Import circular em tempo de execução ao dividir o domínio e as portas | Ordem dos imports no `__init__`; contrato de ciclos; suíte a cada tarefa |
| As migrações deixam de ser achadas | `importlib.resources` sobre o pacote, que não muda; os testes de SQLite migram um banco novo |
| A anotação estreita num caso de uso esconde um método que ele usa | O tipo é só anotação; o fake e o `CatalogoSqlite` continuam completos; a revisão confere cada anotação contra os métodos chamados |
| A entrega toca quase todos os arquivos e conflita com outra branch | Nenhuma branch nem PR aberto em 2026-11-01; a 048 e a 052 começam depois do merge |
| Teste novo de arquitetura frágil, que quebra por motivo bobo | Só `ast` e caminhos; mensagens que dizem a regra e o arquivo; a catraca aceita motivo escrito |

## Tarefas

Cada tarefa é um commit, com o código, os testes que mudam de caminho e os documentos da tabela "Documentação por tarefa". Antes de cada commit, `uv run pytest` e `uv run lint-imports` passam, e a catraca perde as exceções que a tarefa resolveu.

**Fase 0, guardas**

- [ ] 1. Medida: `scripts/medir_arquitetura.py` e `docs/arquitetura/revisao-2026.md` com as regras R1 a R13 e o retrato de antes
- [ ] 2. Testes de arquitetura em `tests/arquitetura/` com a catraca do estado de hoje; `app/app_pages/README.md`; contratos `independence`, `protected` e interface sem portas, com os testes de quebra

**Fase 1, domínio**

- [ ] 3. `dominio/modelos.py` dividido em `repositorio`, `fontes`, `captura`, `indice` e `resposta`, sem ciclo nem `TYPE_CHECKING`; contrato `acyclic_siblings` com o teste de quebra

**Fase 2, portas**

- [ ] 4. `portas/` em módulos por área; `Catalogo` como soma de quatro portas estreitas; casos de uso anotados com a porta mais estreita

**Fase 3, adaptadores**

- [ ] 5. Adaptador SQLite por agregado, com o `CatalogoSqlite` composto e `registrar_consulta` em passos
- [ ] 6. Adaptador GitHub em pacote

**Fase 4, aplicação**

- [ ] 7. Acoplamento pequeno: `acesso.conversa_da_pessoa` e `colecoes.py`
- [ ] 8. `recuperacao.py`, `saida.py` e `estrategia.py` saem do `simples`; contrato do multiagente com o teste de quebra
- [ ] 9. `Responder` em passos; `registro_consulta.py`; o aviso do ramo para `ramos.py`
- [ ] 10. `EstrategiaMultiagente.__call__` em passos
- [ ] 11. Camada prata em `aplicacao/ativos/`
- [ ] 12. Documentos em `aplicacao/documentos/`; `Ingerir.__call__` em passos

**Fase 5, composição**

- [ ] 13. `composicao/` em pacote; `montar_app` em montagens por área

**Fase 6, borda**

- [ ] 14. `app/rotulos.py` sai de `tabelas.py`; `painel_ingestao` em funções

**Fase 7, fechamento**

- [ ] 15. Dependências: `pandas` e `altair` declaradas, o que estiver sem uso sai, `uv.lock` atualizado e importação das bibliotecas críticas conferida
- [ ] 16. Relatório final (depois, decisão de cada ponto, exceções permanentes), regras em `visao-geral.md`, `references/arquitetura.md` da skill e `grep` final dos caminhos antigos

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- A entrega mexe em quase todos os arquivos. Rodar sem outra branch aberta.
- Roadmap de 2026-10-30 (segundo): vinha depois da rodada e das métricas, para o commit avaliado não mudar no meio e para não conflitar com as SPEC-031, 012 e 011. A ordem era dinâmica: se o golden atrasasse, ela podia subir para antes da SPEC-004. O limite passou de 300 para cerca de 400 linhas.
- **`/plano` de 2026-11-01:** antecipada pelo humano para antes da SPEC-004, com a dependência da SPEC-011 dispensada. Como não muda comportamento, a rodada roda sobre o código revisado. O humano liberou mudar o plano para refletir a arquitetura nova e pediu um plano mais completo que o padrão: regras de projeto, ordem de execução, estrutura esperada, testes que preservam a arquitetura e documentação ao longo da execução.
- A nota antiga "se passar de dez critérios, dividir em duas" foi trocada por fases numa spec só, com corte no fim de qualquer fase (aprovado pelo humano em 2026-11-01).
- Na ordem de corte, o mínimo são as Fases 0 a 3; depois, a Fase 5 (composição) vem antes da 4.
- Sugestões, fora do escopo: espelhar `src/` em `tests/`; a versão do `pyproject.toml` (`0.1.0`) não acompanha as tags (`v0.2.0`).
