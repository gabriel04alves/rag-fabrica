# Revisão da arquitetura — SPEC-034

Retrato de antes em 2026-11-01, fonte `46f73c4`, na branch
`refactor/034-revisao-arquitetura`. Rastreio: RNF01, RNF08 e KM A4,
que o artefato instrumenta como ferramenta de KM. Nenhum comportamento muda.

## Decisão de estrutura


O humano pediu uma estrutura por padrões de projeto (components, domain, infra, view). Três foram comparadas no `/plano`, com os números do código:

| Opção | Estrutura | Custo | Por que não, ou por que sim |
| --- | --- | --- | --- |
| **A. Híbrida (escolhida)** | Camadas como hoje; dentro delas, padrões em inglês | O do plano | As camadas já são o padrão Ports & Adapters (ADR-0005) em português e batem 1:1 com o texto do TCC e com os ADRs. O papel de cada camada no vocabulário comum: `dominio` (domain), `portas` (ports), `aplicacao` (application), `adaptadores` (adapters, a infraestrutura), `composicao` (composition root), `app` (view, com `components/` e `formatters/`) |
| B. Camadas em inglês | `domain/`, `ports/`, `application/`, `adapters/` ou `infra/`, `bootstrap/`, `ui/` | Cerca de 627 linhas de import em 183 arquivos, 29 linhas de contrato, 10 documentos vivos, a skill e o texto | Os 5 ADRs que citam as pastas e o texto deixam de bater com o código; `infra` vem de outra escola (DDD/Clean) e confunde ao lado de `ports` e `adapters`; os contextos dariam caminhos com dois idiomas (`domain/ingestao/`) |
| C. Módulos por funcionalidade | `modulos/<contexto>/{domain, application, infra}` mais `shared/` | Toda a árvore, acima das 12 h, e um ADR (muda a arquitetura) | As portas são compartilhadas entre contextos (`IndiceVetorial`, `Catalogo`, `Gerador`), e o SQLite e o Chroma servem a todos; quase tudo cairia em `shared/`, e o acoplamento só mudaria de nome |

A tabela vai para o relatório como decisão registrada. A figura do Cap. 4 pode mostrar o nome do padrão ao lado de cada camada.


## Convenção de nomes


| # | Regra | Exemplos |
| --- | --- | --- |
| N1 | Camadas, contextos, entidades, casos de uso e agregados em português, no vocabulário da spec, do glossário e dos ADRs | `dominio/`, `ingestao/`, `repositorio.py`, `consultas.py`, `Responder`, `Ingerir` |
| N2 | Papéis técnicos consagrados em inglês, porque são o vocabulário comum de engenharia e o leitor os reconhece sem glossário | `database.py` (conexão e migrações), `client.py` (cliente HTTP ou GraphQL), `queries.py` (texto SQL ou GraphQL), `mappers.py` (linha ou nó ↔ entidade), `settings.py` (leitura da configuração), `factories.py` (fábricas de adaptadores), `components/` (peças reutilizáveis da interface), `formatters/` (dados → texto e linhas de exibição), `utils.py` e `helpers.py` (R17), `prompts/`, `scripts/` |
| N3 | O nome diz a responsabilidade. Proibidos: `comum`, `misc`, `geral`, `modelos` ambíguo (entidade ou LLM?). `utils` e `helpers` só com o escopo da R17 | `dominio/modelos.py` sai; `adaptadores/modelos.py` passa a ser `provedores.py` |
| N4 | Nome existente só muda quando o módulo é dividido, é ambíguo ou não diz a tecnologia. Não se renomeia só por idioma | `migracoes/`, `app_pages/`, `prompt.py` e `servicos.py` ficam; `local.py` passa a ser `embedder_local.py` |
| N5 | Adaptador tem o nome da tecnologia com que fala; quando tem mais de uma peça, vira pasta com o nome dela | `sqlite/`, `github/`, `chroma.py`, `git.py`, `gemini.py`, `openai_compativel.py` |
| N6 | Classes e funções mantêm os nomes de hoje (fora do escopo); as novas seguem o idioma do módulo | `ClienteGraphQL` em `client.py`; `montar_ativos` em `ativos/montagem.py` |


## Regras de projeto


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


## Método da medição

Execute da raiz: `uv run python scripts/medir_arquitetura.py`.
O script usa biblioteca padrão e `grimp`, já trazido pelo import-linter;
não importa o código do artefato, não lê `.env`, não acessa rede e não grava arquivos.
A saída Markdown tem ordem determinística e pode ser guardada a cada fase.

- Universo: todos os `*.py` de `src/rag_fabrica`, inclusive `__init__.py` vazios.
- Linhas físicas: `splitlines()`, incluindo comentários, docstrings e linhas vazias.
- Classes e funções: intervalo inclusivo do primeiro decorador (ou `class`/`def`)
  ao `end_lineno` do AST. Métodos, funções locais e funções assíncronas contam;
  lambdas não contam. O corpo de uma classe inclui seus métodos.
- Pastas: módulos `.py` imediatos sem `__init__`, sem somar descendentes.
- Imports: arestas diretas internas do `grimp`, sem cache e incluindo
  `TYPE_CHECKING`. Uma aresta é um par de módulos, não o número de símbolos.
  As tabelas agregam pares por camada e contexto físico. Os seis contextos
  futuros ainda não existem; a raiz plana aparece explicitamente.
- Ciclos: componentes fortemente conexas, com as arestas internas listadas.
  Os dois ciclos de pares da spec formam uma única componente com três módulos.
- Dependências: declarações do TOML e raízes externas do AST de `src`.
  Import estático não prova uso em execução nem dependência transitiva.

Diferenças de contagem frente ao `/plano`: domínio e aplicação têm 18 e 29
módulos sem `__init__` (19 e 30 com ele). `painel_ingestao` tem 72 linhas com
o decorador, 71 a partir do `def`. A catraca da tarefa 2 deve usar esta convenção.
Os 14.505 registros de linha, 790 funções, seis módulos, duas classes e seis
funções acima dos tetos confirmam o levantamento.

## Antes: saída real

## Medição da arquitetura (SPEC-034)

Total: 14505 linhas em 96 módulos; 237 classes; 790 funções e métodos.

### Linhas por módulo

| Módulo (relativo a src/rag_fabrica) | Linhas |
| --- | --- |
| __init__.py | 1 |
| adaptadores/__init__.py | 0 |
| adaptadores/chroma.py | 214 |
| adaptadores/documentos.py | 161 |
| adaptadores/gemini.py | 157 |
| adaptadores/git.py | 231 |
| adaptadores/github.py | 398 |
| adaptadores/local.py | 124 |
| adaptadores/memoria.py | 23 |
| adaptadores/modelos.py | 37 |
| adaptadores/openai_compativel.py | 124 |
| adaptadores/pseudonimo.py | 23 |
| adaptadores/relogio.py | 10 |
| adaptadores/sqlite/__init__.py | 1211 |
| aplicacao/__init__.py | 0 |
| aplicacao/acesso.py | 18 |
| aplicacao/ativos.py | 412 |
| aplicacao/catalogo.py | 12 |
| aplicacao/chamadas.py | 214 |
| aplicacao/chunking.py | 72 |
| aplicacao/conversas.py | 162 |
| aplicacao/documentos.py | 336 |
| aplicacao/execucao.py | 150 |
| aplicacao/feedback.py | 47 |
| aplicacao/indexacao_documentos.py | 159 |
| aplicacao/ingerir.py | 310 |
| aplicacao/inventario.py | 123 |
| aplicacao/jobs.py | 118 |
| aplicacao/levantamento.py | 129 |
| aplicacao/modelos.py | 93 |
| aplicacao/multiagente/__init__.py | 1 |
| aplicacao/multiagente/compositor.py | 102 |
| aplicacao/multiagente/especialistas.py | 99 |
| aplicacao/multiagente/ferramentas.py | 103 |
| aplicacao/multiagente/fluxo.py | 264 |
| aplicacao/multiagente/orquestrador.py | 44 |
| aplicacao/multiagente/prompts.py | 332 |
| aplicacao/multiagente/verificador.py | 126 |
| aplicacao/painel.py | 98 |
| aplicacao/perfil.py | 113 |
| aplicacao/projetos.py | 110 |
| aplicacao/prompt.py | 165 |
| aplicacao/ramos.py | 98 |
| aplicacao/reindexacao.py | 63 |
| aplicacao/remocao.py | 23 |
| aplicacao/repositorios.py | 116 |
| aplicacao/responder.py | 366 |
| aplicacao/segredos.py | 63 |
| aplicacao/selecao.py | 115 |
| aplicacao/simples.py | 392 |
| aplicacao/sincronizacao.py | 134 |
| aplicacao/usuarios.py | 109 |
| app/__init__.py | 0 |
| app/app_pages/__init__.py | 4 |
| app/app_pages/chat.py | 324 |
| app/app_pages/conta.py | 24 |
| app/app_pages/documento.py | 61 |
| app/app_pages/documentos.py | 208 |
| app/app_pages/modelos.py | 68 |
| app/app_pages/painel.py | 126 |
| app/app_pages/projetos.py | 213 |
| app/app_pages/repositorios.py | 354 |
| app/app_pages/resposta.py | 89 |
| app/app_pages/sincronizacao.py | 122 |
| app/app_pages/usuarios.py | 86 |
| app/copiar.py | 41 |
| app/depurador.py | 184 |
| app/interface.py | 235 |
| app/main.py | 58 |
| app/servicos.py | 10 |
| app/servidor.py | 22 |
| app/sessao.py | 158 |
| app/tabelas.py | 401 |
| cli/__init__.py | 0 |
| cli/worker.py | 173 |
| composicao.py | 655 |
| dominio/__init__.py | 194 |
| dominio/acesso.py | 86 |
| dominio/agentes.py | 241 |
| dominio/autoria.py | 77 |
| dominio/consentimento.py | 25 |
| dominio/conversa.py | 50 |
| dominio/depuracao.py | 33 |
| dominio/diagramas.py | 92 |
| dominio/diferenca.py | 69 |
| dominio/documentos.py | 93 |
| dominio/feedback.py | 29 |
| dominio/inventario.py | 194 |
| dominio/jobs.py | 218 |
| dominio/modelos.py | 439 |
| dominio/painel.py | 49 |
| dominio/perfil.py | 123 |
| dominio/ramos.py | 112 |
| dominio/sincronizacao.py | 37 |
| dominio/taxonomia.py | 15 |
| portas/__init__.py | 608 |

### Módulos acima de 400 linhas

| Módulo | Linhas |
| --- | --- |
| adaptadores/sqlite/__init__.py | 1211 |
| aplicacao/ativos.py | 412 |
| app/tabelas.py | 401 |
| composicao.py | 655 |
| dominio/modelos.py | 439 |
| portas/__init__.py | 608 |

### Classes e funções acima do teto

| Arquivo | Tipo | Símbolo | Início | Linhas | Teto |
| --- | --- | --- | --- | --- | --- |
| adaptadores/sqlite/__init__.py | classe | CatalogoSqlite | 128 | 373 | 200 |
| adaptadores/sqlite/__init__.py | função | CatalogoSqlite.registrar_consulta | 228 | 95 | 60 |
| aplicacao/ingerir.py | função | Ingerir.__call__ | 118 | 66 | 60 |
| aplicacao/multiagente/fluxo.py | função | EstrategiaMultiagente.__call__ | 78 | 131 | 60 |
| aplicacao/responder.py | classe | Responder | 87 | 256 | 200 |
| aplicacao/responder.py | função | Responder.__call__ | 116 | 105 | 60 |
| app/app_pages/repositorios.py | função | painel_ingestao | 75 | 72 | 60 |
| composicao.py | função | montar_app | 565 | 91 | 60 |

### Módulos imediatos por pasta (sem __init__)

| Pasta | Módulos | Acima de 12 |
| --- | --- | --- |
| . | 1 | não |
| adaptadores | 11 | não |
| aplicacao | 29 | sim |
| aplicacao/multiagente | 7 | não |
| app | 8 | não |
| app/app_pages | 11 | não |
| cli | 1 | não |
| dominio | 18 | sim |

### Importações entre camadas

| Origem | Destino | Arestas diretas |
| --- | --- | --- |
| adaptadores | dominio | 8 |
| adaptadores | portas | 3 |
| aplicacao | dominio | 56 |
| aplicacao | portas | 27 |
| app | aplicacao | 2 |
| app | composicao | 6 |
| app | dominio | 20 |
| cli | composicao | 1 |
| cli | dominio | 1 |
| composicao | adaptadores | 12 |
| composicao | aplicacao | 21 |
| composicao | dominio | 2 |
| composicao | portas | 1 |
| portas | dominio | 2 |

### Importações entre contextos físicos

| Origem | Destino | Arestas diretas |
| --- | --- | --- |
| adaptadores | dominio.(raiz sem contexto) | 8 |
| adaptadores | portas | 3 |
| aplicacao.(raiz sem contexto) | aplicacao.multiagente | 2 |
| aplicacao.(raiz sem contexto) | dominio.(raiz sem contexto) | 39 |
| aplicacao.(raiz sem contexto) | portas | 22 |
| aplicacao.multiagente | aplicacao.(raiz sem contexto) | 11 |
| aplicacao.multiagente | dominio.(raiz sem contexto) | 17 |
| aplicacao.multiagente | portas | 5 |
| app | aplicacao.(raiz sem contexto) | 2 |
| app | composicao | 6 |
| app | dominio.(raiz sem contexto) | 20 |
| cli | composicao | 1 |
| cli | dominio.(raiz sem contexto) | 1 |
| composicao | adaptadores | 12 |
| composicao | aplicacao.(raiz sem contexto) | 21 |
| composicao | dominio.(raiz sem contexto) | 2 |
| composicao | portas | 1 |
| portas | dominio.(raiz sem contexto) | 2 |

### Ciclos (componentes fortemente conexas)

| Módulos |
| --- |
| rag_fabrica.dominio.agentes ↔ rag_fabrica.dominio.inventario ↔ rag_fabrica.dominio.modelos |

### Arestas dentro dos ciclos

| Origem | Destino |
| --- | --- |
| rag_fabrica.dominio.agentes | rag_fabrica.dominio.modelos |
| rag_fabrica.dominio.inventario | rag_fabrica.dominio.modelos |
| rag_fabrica.dominio.modelos | rag_fabrica.dominio.agentes |
| rag_fabrica.dominio.modelos | rag_fabrica.dominio.inventario |

Grafo: 96 módulos, 303 imports internos diretos; 1 componentes cíclicas.

### Dependências declaradas

| Grupo | Declaração |
| --- | --- |
| produção | chromadb>=1.5.9 |
| produção | google-genai>=2.31.0 |
| produção | pypdf>=6.21.1 |
| produção | python-dotenv>=1.2.4 |
| produção | sentence-transformers>=6.2 |
| produção | torch>=2.14 |
| produção | torchvision>=0.29 |
| produção | streamlit[auth]>=1.59 |
| dev | import-linter>=2.15 |
| dev | pytest>=9.1.1 |

### Raízes externas importadas em src

| Import |
| --- |
| altair |
| chromadb |
| dotenv |
| google |
| pandas |
| pypdf |
| sentence_transformers |
| streamlit |
| torch |

## Decisões sobre os pontos encontrados

| Ponto | Encaminhamento aprovado |
| --- | --- |
| Seis módulos, duas classes e seis funções acima do teto | Dividir nas tarefas 3, 5, 6, 12, 13, 14, 16 e 17; preservar texto e ordem dos passos |
| Domínio e aplicação planos | Contextos nas tarefas 3 e 9 |
| Dois ciclos por pares no domínio | Tarefa 3; retirar TYPE_CHECKING e conferir ciclos entre irmãos |
| Multiagente importa auxiliares do simples | Tarefa 11; extrair recuperação, saída e estratégia |
| feedback importa conversas._da_pessoa | Tarefa 10; acesso.conversa_da_pessoa |
| indexacao_documentos importa ingerir | Tarefa 10; ingestao/colecoes.py |
| Portas e SQLite têm lógica no __init__ | Tarefas 5 e 6; reexportar a API |
| README ausente em app_pages e docstring do relógio | Tarefa 2 |
| Documentação e catraca | Atualizar a cada tarefa; testes de arquitetura começam na tarefa 2 |

## Dependências: uso e decisão prevista

Nenhuma declaração ou versão muda nesta tarefa. A auditoria final e o lock
ficam na tarefa 19. A medição lista imports de `src`; os usos de teste e desta
ferramenta são descritos abaixo.

| Dependência | Uso atual | Decisão prevista |
| --- | --- | --- |
| chromadb | adaptadores/chroma.py | Manter |
| google-genai | adaptadores/gemini.py (`google.genai`) | Manter |
| pypdf | adaptadores/documentos.py | Manter |
| python-dotenv | composicao.py (`dotenv`) | Manter |
| sentence-transformers | adaptadores/local.py | Manter |
| torch | adaptadores/local.py, import tardio | Manter CPU |
| torchvision | Sem import direto; exigido pelo processador do embedder, conforme pyproject e aprendizados | Manter CPU |
| streamlit[auth] | app/; authlib pelo extra de login | Manter |
| import-linter | Contratos no pyproject; grimp também nesta medição | Manter dev |
| pytest | tests/ | Manter dev |
| pandas e altair | app/interface.py e app/app_pages/painel.py | Declarar na tarefa 19, nos pisos da spec |

## Catraca e retratos depois

A tarefa 1 mede; não cria nem remove exceções de `EXCECOES`.
A tarefa 2 registra o estado inicial em `tests/arquitetura/catraca.py`.
Nenhuma exceção de tamanho foi retirada nesta fase: as divisões começam
na tarefa 3. A catraca exige igualdade entre as infrações encontradas e as
entradas registradas; se uma entrada já não for necessária, o teste falha.
Os tamanhos excepcionados também não podem crescer além do retrato inicial.

## Depois da Fase 0 — guardas (2026-11-01)

| Medida | Antes | Depois |
| --- | --- | --- |
| Linhas em src | 14.505 | 14.511 |
| Módulos / classes / funções | 96 / 237 / 790 | 96 / 237 / 790 |
| Módulos / classes / funções acima do teto | 6 / 2 / 6 | 6 / 2 / 6 |
| Pastas acima de 12 módulos sem __init__ | 2 | 2 |
| Imports internos diretos | 303 | 303 |
| Componentes cíclicas (dois ciclos por pares) | 1 | 1 |
| Contratos mantidos | 9 | 12 |
| Módulos sem docstring, incluindo init vazio | 5 | 0 |
| Pacotes Python sem README | 1 | 0 |

As seis linhas novas são docstrings e uma linha vazia. Além do relógio,
quatro inicializadores estavam vazios (`adaptadores`, `aplicacao`, `app`,
`cli`); receberam apenas docstring para conferir R14 sem dispensar módulos.
A guarda de __all__ achou duplicatas de `JobEmExecucao` e
`SituacaoDaIngestao` no domínio, não listadas no plano. Foram preservadas
como exceção temporária até a tarefa 3, que reorganiza esse inicializador.

Os novos contratos cobrem adaptadores irmãos por wildcard, incluindo futuros
adaptadores; proteção do pacote concreto, permitindo só a composição; e
imports diretos de portas pelas entradas. Os contratos existentes continuam
conferindo os módulos de ingestão e resposta pelos caminhos atuais; serão
atualizados para os contextos na tarefa 9. Cada contrato novo ganhou seu
próprio teste de quebra, com cópia isolada e violação plantada.

As guardas de R5 conferem TYPE_CHECKING; o contrato de ciclos entra na tarefa 3.
R6 e R11 continuam exigindo revisão semântica, e R13 usa os testes existentes.
R17 admite `app/utils.py` previsto na árvore aprovada; nos demais casos o
utilitário precisa estar abaixo da raiz da camada. A guarda confere imports
diretos do núcleo, funções e uso por dois módulos do mesmo pacote; não prova
genericidade semântica. R16 entra na tarefa 9.

### Catraca inicial da Fase 0


**modulos**

| Exceção | Motivo / limite inicial |
| --- | --- |
| `adaptadores/sqlite/__init__.py` | Dividir por agregado na tarefa 6. Limite: 1211. |
| `composicao.py` | Dividir configuração e montagens na tarefa 16. Limite: 655. |
| `portas/__init__.py` | Separar portas por área na tarefa 5. Limite: 608. |
| `dominio/modelos.py` | Separar entidades por contexto na tarefa 3. Limite: 439. |
| `aplicacao/ativos.py` | Separar a camada prata na tarefa 14. Limite: 412. |
| `app/tabelas.py` | Separar formatters na tarefa 17. Limite: 401. |

**classes**

| Exceção | Motivo / limite inicial |
| --- | --- |
| `adaptadores/sqlite/__init__.py:CatalogoSqlite` | Compor agregados na tarefa 6. Limite: 373. |
| `aplicacao/responder.py:Responder` | Extrair passos e registro na tarefa 12. Limite: 256. |

**funcoes**

| Exceção | Motivo / limite inicial |
| --- | --- |
| `adaptadores/sqlite/__init__.py:CatalogoSqlite.registrar_consulta` | Extrair passos na tarefa 6. Limite: 95. |
| `composicao.py:montar_app` | Montagens por área na tarefa 16. Limite: 91. |
| `aplicacao/ingerir.py:Ingerir.__call__` | Extrair passos na tarefa 14. Limite: 66. |
| `aplicacao/responder.py:Responder.__call__` | Extrair passos na tarefa 12. Limite: 105. |
| `aplicacao/multiagente/fluxo.py:EstrategiaMultiagente.__call__` | Extrair passos na tarefa 13. Limite: 131. |
| `app/app_pages/repositorios.py:painel_ingestao` | Extrair funções na tarefa 17. Limite: 72. |

**pastas**

| Exceção | Motivo / limite inicial |
| --- | --- |
| `dominio` | Organizar contextos na tarefa 3; sem contar __init__. Limite: 18. |
| `aplicacao` | Mover para contextos na tarefa 9; sem contar __init__. Limite: 29. |

**init**

| Exceção | Motivo / limite inicial |
| --- | --- |
| `portas/__init__.py` | Definições serão extraídas na tarefa 5. |
| `adaptadores/sqlite/__init__.py` | Implementações serão extraídas na tarefa 6. |

**all**

| Exceção | Motivo / limite inicial |
| --- | --- |
| `dominio/__init__.py` | JobEmExecucao e SituacaoDaIngestao duplicados no __all__; tarefa 3. |
| `portas/__init__.py` | Mistura definições e imports; tarefa 5. |
| `adaptadores/sqlite/__init__.py` | Ainda contém implementações; tarefa 6. |

**privados**

| Exceção | Motivo / limite inicial |
| --- | --- |
| `aplicacao/feedback.py -> rag_fabrica.aplicacao.conversas._da_pessoa` | Mover para acesso na tarefa 10. |

**type_checking**

| Exceção | Motivo / limite inicial |
| --- | --- |
| `dominio/modelos.py` | Remover ciclos de tipos na tarefa 3. |

**nomes**

| Exceção | Motivo / limite inicial |
| --- | --- |
| `dominio/modelos.py` | Entidades misturadas; tarefa 3. |
| `adaptadores/modelos.py` | Renomear para provedores na tarefa 8. |

### Saída integral depois da Fase 0

## Medição da arquitetura (SPEC-034)

Total: 14511 linhas em 96 módulos; 237 classes; 790 funções e métodos.

### Linhas por módulo

| Módulo (relativo a src/rag_fabrica) | Linhas |
| --- | --- |
| __init__.py | 1 |
| adaptadores/__init__.py | 1 |
| adaptadores/chroma.py | 214 |
| adaptadores/documentos.py | 161 |
| adaptadores/gemini.py | 157 |
| adaptadores/git.py | 231 |
| adaptadores/github.py | 398 |
| adaptadores/local.py | 124 |
| adaptadores/memoria.py | 23 |
| adaptadores/modelos.py | 37 |
| adaptadores/openai_compativel.py | 124 |
| adaptadores/pseudonimo.py | 23 |
| adaptadores/relogio.py | 12 |
| adaptadores/sqlite/__init__.py | 1211 |
| aplicacao/__init__.py | 1 |
| aplicacao/acesso.py | 18 |
| aplicacao/ativos.py | 412 |
| aplicacao/catalogo.py | 12 |
| aplicacao/chamadas.py | 214 |
| aplicacao/chunking.py | 72 |
| aplicacao/conversas.py | 162 |
| aplicacao/documentos.py | 336 |
| aplicacao/execucao.py | 150 |
| aplicacao/feedback.py | 47 |
| aplicacao/indexacao_documentos.py | 159 |
| aplicacao/ingerir.py | 310 |
| aplicacao/inventario.py | 123 |
| aplicacao/jobs.py | 118 |
| aplicacao/levantamento.py | 129 |
| aplicacao/modelos.py | 93 |
| aplicacao/multiagente/__init__.py | 1 |
| aplicacao/multiagente/compositor.py | 102 |
| aplicacao/multiagente/especialistas.py | 99 |
| aplicacao/multiagente/ferramentas.py | 103 |
| aplicacao/multiagente/fluxo.py | 264 |
| aplicacao/multiagente/orquestrador.py | 44 |
| aplicacao/multiagente/prompts.py | 332 |
| aplicacao/multiagente/verificador.py | 126 |
| aplicacao/painel.py | 98 |
| aplicacao/perfil.py | 113 |
| aplicacao/projetos.py | 110 |
| aplicacao/prompt.py | 165 |
| aplicacao/ramos.py | 98 |
| aplicacao/reindexacao.py | 63 |
| aplicacao/remocao.py | 23 |
| aplicacao/repositorios.py | 116 |
| aplicacao/responder.py | 366 |
| aplicacao/segredos.py | 63 |
| aplicacao/selecao.py | 115 |
| aplicacao/simples.py | 392 |
| aplicacao/sincronizacao.py | 134 |
| aplicacao/usuarios.py | 109 |
| app/__init__.py | 1 |
| app/app_pages/__init__.py | 4 |
| app/app_pages/chat.py | 324 |
| app/app_pages/conta.py | 24 |
| app/app_pages/documento.py | 61 |
| app/app_pages/documentos.py | 208 |
| app/app_pages/modelos.py | 68 |
| app/app_pages/painel.py | 126 |
| app/app_pages/projetos.py | 213 |
| app/app_pages/repositorios.py | 354 |
| app/app_pages/resposta.py | 89 |
| app/app_pages/sincronizacao.py | 122 |
| app/app_pages/usuarios.py | 86 |
| app/copiar.py | 41 |
| app/depurador.py | 184 |
| app/interface.py | 235 |
| app/main.py | 58 |
| app/servicos.py | 10 |
| app/servidor.py | 22 |
| app/sessao.py | 158 |
| app/tabelas.py | 401 |
| cli/__init__.py | 1 |
| cli/worker.py | 173 |
| composicao.py | 655 |
| dominio/__init__.py | 194 |
| dominio/acesso.py | 86 |
| dominio/agentes.py | 241 |
| dominio/autoria.py | 77 |
| dominio/consentimento.py | 25 |
| dominio/conversa.py | 50 |
| dominio/depuracao.py | 33 |
| dominio/diagramas.py | 92 |
| dominio/diferenca.py | 69 |
| dominio/documentos.py | 93 |
| dominio/feedback.py | 29 |
| dominio/inventario.py | 194 |
| dominio/jobs.py | 218 |
| dominio/modelos.py | 439 |
| dominio/painel.py | 49 |
| dominio/perfil.py | 123 |
| dominio/ramos.py | 112 |
| dominio/sincronizacao.py | 37 |
| dominio/taxonomia.py | 15 |
| portas/__init__.py | 608 |

### Módulos acima de 400 linhas

| Módulo | Linhas |
| --- | --- |
| adaptadores/sqlite/__init__.py | 1211 |
| aplicacao/ativos.py | 412 |
| app/tabelas.py | 401 |
| composicao.py | 655 |
| dominio/modelos.py | 439 |
| portas/__init__.py | 608 |

### Classes e funções acima do teto

| Arquivo | Tipo | Símbolo | Início | Linhas | Teto |
| --- | --- | --- | --- | --- | --- |
| adaptadores/sqlite/__init__.py | classe | CatalogoSqlite | 128 | 373 | 200 |
| adaptadores/sqlite/__init__.py | função | CatalogoSqlite.registrar_consulta | 228 | 95 | 60 |
| aplicacao/ingerir.py | função | Ingerir.__call__ | 118 | 66 | 60 |
| aplicacao/multiagente/fluxo.py | função | EstrategiaMultiagente.__call__ | 78 | 131 | 60 |
| aplicacao/responder.py | classe | Responder | 87 | 256 | 200 |
| aplicacao/responder.py | função | Responder.__call__ | 116 | 105 | 60 |
| app/app_pages/repositorios.py | função | painel_ingestao | 75 | 72 | 60 |
| composicao.py | função | montar_app | 565 | 91 | 60 |

### Módulos imediatos por pasta (sem __init__)

| Pasta | Módulos | Acima de 12 |
| --- | --- | --- |
| . | 1 | não |
| adaptadores | 11 | não |
| aplicacao | 29 | sim |
| aplicacao/multiagente | 7 | não |
| app | 8 | não |
| app/app_pages | 11 | não |
| cli | 1 | não |
| dominio | 18 | sim |

### Importações entre camadas

| Origem | Destino | Arestas diretas |
| --- | --- | --- |
| adaptadores | dominio | 8 |
| adaptadores | portas | 3 |
| aplicacao | dominio | 56 |
| aplicacao | portas | 27 |
| app | aplicacao | 2 |
| app | composicao | 6 |
| app | dominio | 20 |
| cli | composicao | 1 |
| cli | dominio | 1 |
| composicao | adaptadores | 12 |
| composicao | aplicacao | 21 |
| composicao | dominio | 2 |
| composicao | portas | 1 |
| portas | dominio | 2 |

### Importações entre contextos físicos

| Origem | Destino | Arestas diretas |
| --- | --- | --- |
| adaptadores | dominio.(raiz sem contexto) | 8 |
| adaptadores | portas | 3 |
| aplicacao.(raiz sem contexto) | aplicacao.multiagente | 2 |
| aplicacao.(raiz sem contexto) | dominio.(raiz sem contexto) | 39 |
| aplicacao.(raiz sem contexto) | portas | 22 |
| aplicacao.multiagente | aplicacao.(raiz sem contexto) | 11 |
| aplicacao.multiagente | dominio.(raiz sem contexto) | 17 |
| aplicacao.multiagente | portas | 5 |
| app | aplicacao.(raiz sem contexto) | 2 |
| app | composicao | 6 |
| app | dominio.(raiz sem contexto) | 20 |
| cli | composicao | 1 |
| cli | dominio.(raiz sem contexto) | 1 |
| composicao | adaptadores | 12 |
| composicao | aplicacao.(raiz sem contexto) | 21 |
| composicao | dominio.(raiz sem contexto) | 2 |
| composicao | portas | 1 |
| portas | dominio.(raiz sem contexto) | 2 |

### Ciclos (componentes fortemente conexas)

| Módulos |
| --- |
| rag_fabrica.dominio.agentes ↔ rag_fabrica.dominio.inventario ↔ rag_fabrica.dominio.modelos |

### Arestas dentro dos ciclos

| Origem | Destino |
| --- | --- |
| rag_fabrica.dominio.agentes | rag_fabrica.dominio.modelos |
| rag_fabrica.dominio.inventario | rag_fabrica.dominio.modelos |
| rag_fabrica.dominio.modelos | rag_fabrica.dominio.agentes |
| rag_fabrica.dominio.modelos | rag_fabrica.dominio.inventario |

Grafo: 96 módulos, 303 imports internos diretos; 1 componentes cíclicas.

### Dependências declaradas

| Grupo | Declaração |
| --- | --- |
| produção | chromadb>=1.5.9 |
| produção | google-genai>=2.31.0 |
| produção | pypdf>=6.21.1 |
| produção | python-dotenv>=1.2.4 |
| produção | sentence-transformers>=6.2 |
| produção | torch>=2.14 |
| produção | torchvision>=0.29 |
| produção | streamlit[auth]>=1.59 |
| dev | import-linter>=2.15 |
| dev | pytest>=9.1.1 |

### Raízes externas importadas em src

| Import |
| --- |
| altair |
| chromadb |
| dotenv |
| google |
| pandas |
| pypdf |
| sentence_transformers |
| streamlit |
| torch |


### Verificação do fechamento da Fase 0

```text
uv run pytest tests/arquitetura -v
14 passed in 1.23s

uv run pytest -q
1501 passed, 4 deselected, 5 warnings in 76.42s (0:01:16)

uv run lint-imports
Analyzed 139 files, 537 dependencies.
Contracts: 12 kept, 0 broken.
```

Diff dos testes existentes: só acréscimo de três testes de quebra em
`test_fronteiras.py`. Guardas novas detectaram também seis infrações sintéticas
sem alterar src; a catraca recusou exceções resolvidas. Sem exceções removidas.
Nenhuma fase posterior foi iniciada. O humano decide se segue ou corta.
