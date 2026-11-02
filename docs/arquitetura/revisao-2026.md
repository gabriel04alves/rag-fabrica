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

Exceções permanentes previstas: nenhuma. Se uma aparecer, o motivo vai para a catraca e para o relatório. (Apareceram três, da R17; ver "Relatório final", no fim.)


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

## Depois da Fase 1 — domínio (2026-11-01)

Fonte: tarefas 3 e 4, após `178a924` (movimentos) e `c95153f` (divisão).
A medição abaixo inclui o pacote dos agentes, antes do commit da tarefa 4.

| Medida | Depois da Fase 0 | Depois da Fase 1 |
| --- | --- | --- |
| Linhas em src | 14.511 | 15.000 |
| Módulos / classes / funções | 96 / 237 / 790 | 120 / 237 / 790 |
| Módulos / classes / funções acima do teto | 6 / 2 / 6 | 5 / 2 / 6 |
| Pastas acima de 12 módulos sem __init__ | 2 | 1 |
| Imports internos diretos | 303 | 376 |
| Componentes cíclicas | 1 | 0 |
| Contratos mantidos | 12 | 14 |
| Contextos físicos no domínio | 0 | 6 |
| Módulos sem docstring / pacotes sem README | 0 / 0 | 0 / 0 |

A contagem de classes e funções permaneceu igual. As linhas adicionais são
imports, docstrings e reexportações dos novos módulos e pacotes. Os imports
internos cresceram com a divisão dos agregados e suas APIs; as dependências
entre contextos seguem a ordem aprovada, sem exceções no contrato.

### Decisões e correspondência dos arquivos

| Origem | Destino / decisão |
| --- | --- |
| Entidades centrais planas | `ingestao/repositorio.py`, `captura.py`, `fontes.py`, `ativo.py`, `chunk.py`; `resposta/trecho.py`, `resposta.py`, `consulta.py` |
| Projetos, jobs e progresso juntos | `gestao/projetos.py`, `jobs.py`, `progresso.py`, `situacao.py` e `estado.py` |
| Perfil e mapa juntos | `perfil/parametros.py` e `perfil/modelos.py` |
| Agentes juntos | `resposta/agentes/`: `papeis.py`, `leitura.py`, `plano.py`, `veredito.py`, `etapa.py`, `marcas.py` |
| Demais módulos planos do domínio | Movidos com `git mv` para os seis contextos; `taxonomia.py` permanece na raiz |
| API pública | Reexportações de `rag_fabrica.dominio` preservam o conjunto anterior, retirando apenas duplicatas; cada contexto tem sua API |
| Auxiliares compartilhados dos agentes | `leitura.ler_json` e `leitura.especialista` perdem somente o prefixo privado, conforme R8 |
| Ciclos antigos | Tipos `Ramo` e `Etapa` importados diretamente nos módulos que os usam; sem TYPE_CHECKING |

**Ajuste aprovado por Gabriel:** a árvore original punha os tipos do painel
junto de `ProgressoIngestao`. Isso criaria `jobs ↔ progresso`, porque o job
contém progresso e a situação contém jobs. O humano escolheu criar
`gestao/situacao.py` para `JobEmExecucao` e `SituacaoDaIngestao`.
A direção final é `situacao` → `jobs` → `progresso`; `estado` também lê `jobs`.
A pendência foi fechada, e a árvore da spec acompanha a decisão.

O contrato `acyclic_siblings` confere recursivamente `dominio`, `portas`,
`aplicacao`, `adaptadores` e `app`. O contrato `layers`, com o domínio como
container, confere `gestao` → `chat | perfil | contas` → `resposta` →
`ingestao` → `taxonomia`. Cada contrato ganhou um teste de quebra:
cinco locais para ciclos e seis violações de ordem ou independência.
A aplicação só ganha os contextos e o espelho dos testes nas tarefas futuras.

### Catraca depois da Fase 1

Cinco exceções retiradas, todas na tarefa 3:

- `modulos:dominio/modelos.py`;
- `pastas:dominio`;
- `all:dominio/__init__.py`;
- `type_checking:dominio/modelos.py`;
- `nomes:dominio/modelos.py`.

A tarefa 4 não remove outras exceções: o módulo dos agentes já cabia nos
limites e foi dividido por responsabilidade. Nenhuma exceção foi acrescentada.
Continuam as previstas para portas, adaptadores, aplicação, composição e
interface; a lista completa é `tests/arquitetura/catraca.py`.

### Saída integral depois da Fase 1

## Medição da arquitetura (SPEC-034)

Total: 15000 linhas em 120 módulos; 237 classes; 790 funções e métodos.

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
| dominio/__init__.py | 187 |
| dominio/chat/__init__.py | 23 |
| dominio/chat/conversa.py | 51 |
| dominio/chat/feedback.py | 29 |
| dominio/contas/__init__.py | 39 |
| dominio/contas/acesso.py | 86 |
| dominio/contas/consentimento.py | 25 |
| dominio/gestao/__init__.py | 63 |
| dominio/gestao/estado.py | 26 |
| dominio/gestao/jobs.py | 76 |
| dominio/gestao/painel.py | 49 |
| dominio/gestao/progresso.py | 61 |
| dominio/gestao/projetos.py | 49 |
| dominio/gestao/sincronizacao.py | 37 |
| dominio/gestao/situacao.py | 29 |
| dominio/ingestao/__init__.py | 117 |
| dominio/ingestao/ativo.py | 26 |
| dominio/ingestao/autoria.py | 77 |
| dominio/ingestao/captura.py | 94 |
| dominio/ingestao/chunk.py | 127 |
| dominio/ingestao/diferenca.py | 69 |
| dominio/ingestao/documentos.py | 93 |
| dominio/ingestao/fontes.py | 117 |
| dominio/ingestao/inventario.py | 194 |
| dominio/ingestao/repositorio.py | 24 |
| dominio/perfil/__init__.py | 21 |
| dominio/perfil/modelos.py | 74 |
| dominio/perfil/parametros.py | 51 |
| dominio/resposta/__init__.py | 89 |
| dominio/resposta/agentes/__init__.py | 51 |
| dominio/resposta/agentes/etapa.py | 31 |
| dominio/resposta/agentes/leitura.py | 22 |
| dominio/resposta/agentes/marcas.py | 14 |
| dominio/resposta/agentes/papeis.py | 70 |
| dominio/resposta/agentes/plano.py | 65 |
| dominio/resposta/agentes/veredito.py | 63 |
| dominio/resposta/consulta.py | 45 |
| dominio/resposta/depuracao.py | 33 |
| dominio/resposta/diagramas.py | 92 |
| dominio/resposta/ramos.py | 112 |
| dominio/resposta/resposta.py | 35 |
| dominio/resposta/trecho.py | 14 |
| dominio/taxonomia.py | 15 |
| portas/__init__.py | 608 |

### Módulos acima de 400 linhas

| Módulo | Linhas |
| --- | --- |
| adaptadores/sqlite/__init__.py | 1211 |
| aplicacao/ativos.py | 412 |
| app/tabelas.py | 401 |
| composicao.py | 655 |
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
| dominio | 1 | não |
| dominio/chat | 2 | não |
| dominio/contas | 2 | não |
| dominio/gestao | 7 | não |
| dominio/ingestao | 9 | não |
| dominio/perfil | 2 | não |
| dominio/resposta | 6 | não |
| dominio/resposta/agentes | 6 | não |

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
| aplicacao.(raiz sem contexto) | dominio.(raiz sem contexto) | 26 |
| aplicacao.(raiz sem contexto) | dominio.contas | 1 |
| aplicacao.(raiz sem contexto) | dominio.ingestao | 2 |
| aplicacao.(raiz sem contexto) | dominio.resposta | 10 |
| aplicacao.(raiz sem contexto) | portas | 22 |
| aplicacao.multiagente | aplicacao.(raiz sem contexto) | 11 |
| aplicacao.multiagente | dominio.(raiz sem contexto) | 7 |
| aplicacao.multiagente | dominio.ingestao | 1 |
| aplicacao.multiagente | dominio.resposta | 9 |
| aplicacao.multiagente | portas | 5 |
| app | aplicacao.(raiz sem contexto) | 2 |
| app | composicao | 6 |
| app | dominio.(raiz sem contexto) | 13 |
| app | dominio.contas | 2 |
| app | dominio.perfil | 1 |
| app | dominio.resposta | 4 |
| cli | composicao | 1 |
| cli | dominio.(raiz sem contexto) | 1 |
| composicao | adaptadores | 12 |
| composicao | aplicacao.(raiz sem contexto) | 21 |
| composicao | dominio.(raiz sem contexto) | 1 |
| composicao | dominio.resposta | 1 |
| composicao | portas | 1 |
| dominio.(raiz sem contexto) | dominio.chat | 4 |
| dominio.(raiz sem contexto) | dominio.contas | 3 |
| dominio.(raiz sem contexto) | dominio.gestao | 14 |
| dominio.(raiz sem contexto) | dominio.ingestao | 17 |
| dominio.(raiz sem contexto) | dominio.perfil | 4 |
| dominio.(raiz sem contexto) | dominio.resposta | 11 |
| dominio.chat | dominio.ingestao | 1 |
| dominio.chat | dominio.resposta | 1 |
| dominio.gestao | dominio.(raiz sem contexto) | 1 |
| dominio.gestao | dominio.chat | 1 |
| dominio.gestao | dominio.contas | 1 |
| dominio.gestao | dominio.ingestao | 3 |
| dominio.gestao | dominio.resposta | 1 |
| dominio.ingestao | dominio.(raiz sem contexto) | 4 |
| dominio.perfil | dominio.resposta | 1 |
| dominio.resposta | dominio.ingestao | 3 |
| portas | dominio.(raiz sem contexto) | 1 |
| portas | dominio.resposta | 1 |

### Ciclos (componentes fortemente conexas)

| Módulos |
| --- |

### Arestas dentro dos ciclos

| Origem | Destino |
| --- | --- |

Grafo: 120 módulos, 376 imports internos diretos; 0 componentes cíclicas.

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

### Verificação do fechamento da Fase 1

```text
uv run pytest tests/arquitetura -v
14 passed in 1.51s
uv run pytest -q
1512 passed, 4 deselected, 5 warnings in 79.34s (0:01:19)
uv run lint-imports
Contracts: 14 kept, 0 broken.
```

Os testes existentes mudaram apenas de caminho de import (36 arquivos).
Dois testes novos de contrato, parametrizados em 11 casos, preservam ciclos
e ordem. Nenhuma asserção existente mudou. A tarefa 4 não alterou testes.
Auditoria de AST confirmou as 162 definições e constantes e a API raiz,
salvo o prefixo dos dois auxiliares compartilhados. Tipos `Ramo` e `Etapa`
resolvem sem TYPE_CHECKING. Hashes conferidos pela suíte sem alteração.
`git diff --check` sem saída. Nenhuma dependência nova.

Fim da Fase 1: o humano decide se segue ou corta.


## Depois da Fase 2 — portas (2026-11-01)

Tarefa 5, após `fffdbc6`. Os 11 módulos previstos separam as portas por área;
o inicializador só reexporta a API. `Catalogo` herda as quatro portas estreitas,
com os mesmos 15 métodos. O movimento inicial usou `git mv`; a divisão fica
num único commit da tarefa, como previsto na linha 5.

| Medida | Depois da Fase 1 | Depois da Fase 2 |
| --- | --- | --- |
| Linhas em src | 15.000 | 15.134 |
| Módulos / classes / funções | 120 / 237 / 790 | 131 / 242 / 790 |
| Módulos / classes / funções acima do teto | 5 / 2 / 6 | 4 / 2 / 6 |
| Pastas acima de 12 módulos sem __init__ | 1 | 1 |
| Imports internos diretos | 376 | 396 |
| Componentes cíclicas | 0 | 0 |
| Contratos mantidos | 14 | 14 |
| Linhas do inicializador de portas | 608 | 65 |
| Maior módulo de portas | 608 | 111 |

As cinco classes adicionais são as quatro portas estreitas e a soma usada
pelo chat. Não há método novo nem mudança de comportamento.

### Anotações por responsabilidade (R11)

| Porta | Consumidores |
| --- | --- |
| `CatalogoRepositorios` | `ListarRepositorios`, `Ingerir`, `ExecutarProximoJob`, `ReindexarTudo`, `RemoverRepositorio`, `SolicitarIngestao`, ações e estado dos repositórios, sincronização e `EscopoDoProjeto` |
| `CatalogoInventario` | `LevantarInventario`, `ListarInventario`, exportações de inventário e ramos |
| `CatalogoProjetos` | Criar, associar, renomear, remover, definir acesso e listar projetos; `IniciarConversa`, `AbrirConversa`, envio, vínculo e abertura de documentos |
| `RegistroConsultas` | `Responder` e `PainelDeUso` |
| Soma de projetos e repositórios | `Perguntar`, por `CatalogoDaConversa` declarado em `aplicacao/conversas.py` |

`Perguntar` precisa das duas áreas para conferir o projeto e resolver o escopo
indexado; o protocolo local só soma essas portas, conforme R11. O construtor
recebe o mesmo objeto. `CatalogoSqlite`, composição e fakes ficam intactos;
a divisão do adaptador é a tarefa 6. Nenhum contrato novo nesta fase.
A API reexporta as 26 definições anteriores; `CadeiaModelos`,
`ProvedorIndisponivel` e `Feedbacks`, antes disponíveis por import direto,
agora também constam do `__all__` coerente (R9).

### Catraca depois da Fase 2

Três exceções retiradas de `portas/__init__.py`: `modulos`, `init` e `all`.
Nenhuma exceção acrescentada. Cada módulo novo tem docstring e linha no README.
Os casos de uso só mudam imports e anotações; o chat ganha o protocolo composto.
Auditoria do AST: 24 classes extraídas idênticas e os 15 métodos do catálogo
preservados integralmente; aplicação idêntica após normalizar imports,
anotações de argumentos e a declaração do protocolo composto.

### Saída integral depois da Fase 2

## Medição da arquitetura (SPEC-034)

Total: 15134 linhas em 131 módulos; 242 classes; 790 funções e métodos.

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
| aplicacao/conversas.py | 167 |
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
| dominio/__init__.py | 187 |
| dominio/chat/__init__.py | 23 |
| dominio/chat/conversa.py | 51 |
| dominio/chat/feedback.py | 29 |
| dominio/contas/__init__.py | 39 |
| dominio/contas/acesso.py | 86 |
| dominio/contas/consentimento.py | 25 |
| dominio/gestao/__init__.py | 63 |
| dominio/gestao/estado.py | 26 |
| dominio/gestao/jobs.py | 76 |
| dominio/gestao/painel.py | 49 |
| dominio/gestao/progresso.py | 61 |
| dominio/gestao/projetos.py | 49 |
| dominio/gestao/sincronizacao.py | 37 |
| dominio/gestao/situacao.py | 29 |
| dominio/ingestao/__init__.py | 117 |
| dominio/ingestao/ativo.py | 26 |
| dominio/ingestao/autoria.py | 77 |
| dominio/ingestao/captura.py | 94 |
| dominio/ingestao/chunk.py | 127 |
| dominio/ingestao/diferenca.py | 69 |
| dominio/ingestao/documentos.py | 93 |
| dominio/ingestao/fontes.py | 117 |
| dominio/ingestao/inventario.py | 194 |
| dominio/ingestao/repositorio.py | 24 |
| dominio/perfil/__init__.py | 21 |
| dominio/perfil/modelos.py | 74 |
| dominio/perfil/parametros.py | 51 |
| dominio/resposta/__init__.py | 89 |
| dominio/resposta/agentes/__init__.py | 51 |
| dominio/resposta/agentes/etapa.py | 31 |
| dominio/resposta/agentes/leitura.py | 22 |
| dominio/resposta/agentes/marcas.py | 14 |
| dominio/resposta/agentes/papeis.py | 70 |
| dominio/resposta/agentes/plano.py | 65 |
| dominio/resposta/agentes/veredito.py | 63 |
| dominio/resposta/consulta.py | 45 |
| dominio/resposta/depuracao.py | 33 |
| dominio/resposta/diagramas.py | 92 |
| dominio/resposta/ramos.py | 112 |
| dominio/resposta/resposta.py | 35 |
| dominio/resposta/trecho.py | 14 |
| dominio/taxonomia.py | 15 |
| portas/__init__.py | 65 |
| portas/agenda.py | 23 |
| portas/catalogo.py | 97 |
| portas/coleta.py | 70 |
| portas/conversas.py | 58 |
| portas/documentos.py | 98 |
| portas/fila.py | 57 |
| portas/geracao.py | 82 |
| portas/indice.py | 111 |
| portas/perfis.py | 30 |
| portas/relogio.py | 13 |
| portas/usuarios.py | 33 |

### Módulos acima de 400 linhas

| Módulo | Linhas |
| --- | --- |
| adaptadores/sqlite/__init__.py | 1211 |
| aplicacao/ativos.py | 412 |
| app/tabelas.py | 401 |
| composicao.py | 655 |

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
| dominio | 1 | não |
| dominio/chat | 2 | não |
| dominio/contas | 2 | não |
| dominio/gestao | 7 | não |
| dominio/ingestao | 9 | não |
| dominio/perfil | 2 | não |
| dominio/resposta | 6 | não |
| dominio/resposta/agentes | 6 | não |
| portas | 11 | não |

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
| portas | dominio | 11 |

### Importações entre contextos físicos

| Origem | Destino | Arestas diretas |
| --- | --- | --- |
| adaptadores | dominio.(raiz sem contexto) | 8 |
| adaptadores | portas | 3 |
| aplicacao.(raiz sem contexto) | aplicacao.multiagente | 2 |
| aplicacao.(raiz sem contexto) | dominio.(raiz sem contexto) | 26 |
| aplicacao.(raiz sem contexto) | dominio.contas | 1 |
| aplicacao.(raiz sem contexto) | dominio.ingestao | 2 |
| aplicacao.(raiz sem contexto) | dominio.resposta | 10 |
| aplicacao.(raiz sem contexto) | portas | 22 |
| aplicacao.multiagente | aplicacao.(raiz sem contexto) | 11 |
| aplicacao.multiagente | dominio.(raiz sem contexto) | 7 |
| aplicacao.multiagente | dominio.ingestao | 1 |
| aplicacao.multiagente | dominio.resposta | 9 |
| aplicacao.multiagente | portas | 5 |
| app | aplicacao.(raiz sem contexto) | 2 |
| app | composicao | 6 |
| app | dominio.(raiz sem contexto) | 13 |
| app | dominio.contas | 2 |
| app | dominio.perfil | 1 |
| app | dominio.resposta | 4 |
| cli | composicao | 1 |
| cli | dominio.(raiz sem contexto) | 1 |
| composicao | adaptadores | 12 |
| composicao | aplicacao.(raiz sem contexto) | 21 |
| composicao | dominio.(raiz sem contexto) | 1 |
| composicao | dominio.resposta | 1 |
| composicao | portas | 1 |
| dominio.(raiz sem contexto) | dominio.chat | 4 |
| dominio.(raiz sem contexto) | dominio.contas | 3 |
| dominio.(raiz sem contexto) | dominio.gestao | 14 |
| dominio.(raiz sem contexto) | dominio.ingestao | 17 |
| dominio.(raiz sem contexto) | dominio.perfil | 4 |
| dominio.(raiz sem contexto) | dominio.resposta | 11 |
| dominio.chat | dominio.ingestao | 1 |
| dominio.chat | dominio.resposta | 1 |
| dominio.gestao | dominio.(raiz sem contexto) | 1 |
| dominio.gestao | dominio.chat | 1 |
| dominio.gestao | dominio.contas | 1 |
| dominio.gestao | dominio.ingestao | 3 |
| dominio.gestao | dominio.resposta | 1 |
| dominio.ingestao | dominio.(raiz sem contexto) | 4 |
| dominio.perfil | dominio.resposta | 1 |
| dominio.resposta | dominio.ingestao | 3 |
| portas | dominio.(raiz sem contexto) | 10 |
| portas | dominio.resposta | 1 |

### Ciclos (componentes fortemente conexas)

| Módulos |
| --- |

### Arestas dentro dos ciclos

| Origem | Destino |
| --- | --- |

Grafo: 131 módulos, 396 imports internos diretos; 0 componentes cíclicas.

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


### Verificação do fechamento da Fase 2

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
```

Nos testes existentes, apenas dois caminhos de definição mudam em
`test_fronteiras.py`: o progresso fica em `portas/fila.py`, e as operações
do índice em `portas/indice.py`. As asserções e os infratores são os mesmos;
a catraca só perde as três exceções. Nenhum teste novo nesta tarefa.
`get_type_hints` resolveu as 29 classes e os 134 métodos/propriedades das
portas. Nenhum hash, prompt, SQL, GraphQL, mensagem, fake ou dependência mudou.
A busca do local antigo só encontra o histórico da spec e dos retratos do
relatório, além do inicializador atual, que existe e só reexporta.
`git diff --check` e a versão `--cached --check` sem saída.

Fim da Fase 2: o humano decide se segue ou corta.


## Depois da Fase 3 — adaptadores (2026-11-01)

Tarefas 6, 7 e 8, após `5a79a0c`. SQLite por agregado, GitHub por
responsabilidade e documentos e sistema em pacotes. Comportamento, bancos,
construtores, prompts, mensagens, SQL, GraphQL e hashes preservados.

| Medida | Depois da Fase 2 | Depois da Fase 3 |
| --- | --- | --- |
| Linhas em src | 15.134 | 15.344 |
| Módulos / classes / funções | 131 / 242 / 790 | 155 / 246 / 794 |
| Módulos / classes / funções acima do teto | 4 / 2 / 6 | 3 / 1 / 5 |
| Pastas acima de 12 módulos sem __init__ | 1 | 1 |
| Imports internos diretos | 396 | 463 |
| Componentes cíclicas | 0 | 0 |
| Contratos mantidos | 14 | 14 |
| Linhas do inicializador SQLite | 1.211 | 12 |
| Maior módulo dos adaptadores | 1.211 | 237 |
| Linhas de CatalogoSqlite | 373 | 2 |
| Linhas de registrar_consulta | 95 | 8 |

### Decisões e preservação

- A árvore inicial do SQLite tinha 14 módulos imediatos contra o teto de
  12. Decisão humana em `5a79a0c`: subpacote `sqlite/catalogo/` com cinco
  módulos; a raiz tem nove. Nenhuma exceção permanente necessária.
- Cada uma das quatro partes do catálogo cumpre a porta estreita sobre
  `Banco`; `completo.py` soma as partes por herança e mantém o construtor.
  As migrações continuam em `sqlite/migracoes/`, encontradas pelo mesmo
  pacote. Consultas e etapas continuam numa transação só.
- `mappers.py` concentra conversões de linhas e JSON. Auxiliares
  compartilhados perdem `_`, inclusive `Banco.conectar` e o cliente
  GraphQL com `consultar` e `paginar`. Métodos de uso local ficam privados.
- GitHub mantém as três classes concretas e as constantes públicas na API
  raiz. A URL usada pela composição e o alvo do teste ficam em `client`.
  Os textos estáticos e suas derivações estão em `queries.py`; a montagem
  da consulta em lotes dos autores continua no adaptador de identidades.
- Documentos mantém a API raiz de extrator e armazém. Relógio, memória e
  pseudônimo ficam em `sistema/`; embedding local em `embedder_local.py`
  e provedores em `provedores.py`.
- Contratos `independence` e `protected` já cobrem as pastas novas com
  o curinga e o pacote. Testes de quebra acompanham o caminho de relógio.
  Não foi necessário mudar os contratos ou acrescentar testes.

Auditorias: 79 funções e métodos do SQLite preservados após normalizar
nomes e referências; `registrar_consulta` idêntico após expandir os passos;
SQL idêntico, incluindo os espaços dos literais. As 27 definições e
atribuições do GitHub permanecem iguais, normalizando seis nomes
compartilhados. Documentos mantém suas 14 definições e constantes, e os
cinco módulos movidos são idênticos byte a byte. Os quatro agregados cumprem
as portas em execução, e `get_type_hints` resolve 129 funções e métodos dos
pacotes divididos. Nenhum teste de comportamento foi adicionado ou alterado.

### Catraca depois da Fase 3

Seis exceções retiradas: cinco do SQLite (`modulos`, `classes`, `funcoes`,
`init` e `all`) e o nome `adaptadores/modelos.py`. Nenhuma acrescentada.
Restam as exceções das fases seguintes: aplicação (pasta, camada prata,
Responder, Ingerir, fluxo e import privado), composição e interface.

### Saída integral depois da Fase 3

## Medição da arquitetura (SPEC-034)

Total: 15344 linhas em 155 módulos; 246 classes; 794 funções e métodos.

### Linhas por módulo

| Módulo (relativo a src/rag_fabrica) | Linhas |
| --- | --- |
| __init__.py | 1 |
| adaptadores/__init__.py | 1 |
| adaptadores/chroma.py | 214 |
| adaptadores/documentos/__init__.py | 6 |
| adaptadores/documentos/armazem.py | 38 |
| adaptadores/documentos/extrator.py | 127 |
| adaptadores/embedder_local.py | 124 |
| adaptadores/gemini.py | 157 |
| adaptadores/git.py | 231 |
| adaptadores/github/__init__.py | 16 |
| adaptadores/github/client.py | 63 |
| adaptadores/github/identidades.py | 62 |
| adaptadores/github/mappers.py | 84 |
| adaptadores/github/organizacao.py | 36 |
| adaptadores/github/queries.py | 91 |
| adaptadores/github/rastreador.py | 97 |
| adaptadores/openai_compativel.py | 124 |
| adaptadores/provedores.py | 37 |
| adaptadores/sistema/__init__.py | 1 |
| adaptadores/sistema/memoria.py | 23 |
| adaptadores/sistema/pseudonimo.py | 23 |
| adaptadores/sistema/relogio.py | 12 |
| adaptadores/sqlite/__init__.py | 12 |
| adaptadores/sqlite/agenda.py | 43 |
| adaptadores/sqlite/catalogo/__init__.py | 9 |
| adaptadores/sqlite/catalogo/completo.py | 10 |
| adaptadores/sqlite/catalogo/consultas.py | 151 |
| adaptadores/sqlite/catalogo/inventario.py | 98 |
| adaptadores/sqlite/catalogo/projetos.py | 86 |
| adaptadores/sqlite/catalogo/repositorios.py | 111 |
| adaptadores/sqlite/conversas.py | 85 |
| adaptadores/sqlite/database.py | 49 |
| adaptadores/sqlite/documentos.py | 163 |
| adaptadores/sqlite/feedback.py | 60 |
| adaptadores/sqlite/fila.py | 153 |
| adaptadores/sqlite/mappers.py | 237 |
| adaptadores/sqlite/perfis.py | 47 |
| adaptadores/sqlite/usuarios.py | 45 |
| aplicacao/__init__.py | 1 |
| aplicacao/acesso.py | 18 |
| aplicacao/ativos.py | 412 |
| aplicacao/catalogo.py | 12 |
| aplicacao/chamadas.py | 214 |
| aplicacao/chunking.py | 72 |
| aplicacao/conversas.py | 167 |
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
| dominio/__init__.py | 187 |
| dominio/chat/__init__.py | 23 |
| dominio/chat/conversa.py | 51 |
| dominio/chat/feedback.py | 29 |
| dominio/contas/__init__.py | 39 |
| dominio/contas/acesso.py | 86 |
| dominio/contas/consentimento.py | 25 |
| dominio/gestao/__init__.py | 63 |
| dominio/gestao/estado.py | 26 |
| dominio/gestao/jobs.py | 76 |
| dominio/gestao/painel.py | 49 |
| dominio/gestao/progresso.py | 61 |
| dominio/gestao/projetos.py | 49 |
| dominio/gestao/sincronizacao.py | 37 |
| dominio/gestao/situacao.py | 29 |
| dominio/ingestao/__init__.py | 117 |
| dominio/ingestao/ativo.py | 26 |
| dominio/ingestao/autoria.py | 77 |
| dominio/ingestao/captura.py | 94 |
| dominio/ingestao/chunk.py | 127 |
| dominio/ingestao/diferenca.py | 69 |
| dominio/ingestao/documentos.py | 93 |
| dominio/ingestao/fontes.py | 117 |
| dominio/ingestao/inventario.py | 194 |
| dominio/ingestao/repositorio.py | 24 |
| dominio/perfil/__init__.py | 21 |
| dominio/perfil/modelos.py | 74 |
| dominio/perfil/parametros.py | 51 |
| dominio/resposta/__init__.py | 89 |
| dominio/resposta/agentes/__init__.py | 51 |
| dominio/resposta/agentes/etapa.py | 31 |
| dominio/resposta/agentes/leitura.py | 22 |
| dominio/resposta/agentes/marcas.py | 14 |
| dominio/resposta/agentes/papeis.py | 70 |
| dominio/resposta/agentes/plano.py | 65 |
| dominio/resposta/agentes/veredito.py | 63 |
| dominio/resposta/consulta.py | 45 |
| dominio/resposta/depuracao.py | 33 |
| dominio/resposta/diagramas.py | 92 |
| dominio/resposta/ramos.py | 112 |
| dominio/resposta/resposta.py | 35 |
| dominio/resposta/trecho.py | 14 |
| dominio/taxonomia.py | 15 |
| portas/__init__.py | 65 |
| portas/agenda.py | 23 |
| portas/catalogo.py | 97 |
| portas/coleta.py | 70 |
| portas/conversas.py | 58 |
| portas/documentos.py | 98 |
| portas/fila.py | 57 |
| portas/geracao.py | 82 |
| portas/indice.py | 111 |
| portas/perfis.py | 30 |
| portas/relogio.py | 13 |
| portas/usuarios.py | 33 |

### Módulos acima de 400 linhas

| Módulo | Linhas |
| --- | --- |
| aplicacao/ativos.py | 412 |
| app/tabelas.py | 401 |
| composicao.py | 655 |

### Classes e funções acima do teto

| Arquivo | Tipo | Símbolo | Início | Linhas | Teto |
| --- | --- | --- | --- | --- | --- |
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
| adaptadores | 6 | não |
| adaptadores/documentos | 2 | não |
| adaptadores/github | 6 | não |
| adaptadores/sistema | 3 | não |
| adaptadores/sqlite | 9 | não |
| adaptadores/sqlite/catalogo | 5 | não |
| aplicacao | 29 | sim |
| aplicacao/multiagente | 7 | não |
| app | 8 | não |
| app/app_pages | 11 | não |
| cli | 1 | não |
| dominio | 1 | não |
| dominio/chat | 2 | não |
| dominio/contas | 2 | não |
| dominio/gestao | 7 | não |
| dominio/ingestao | 9 | não |
| dominio/perfil | 2 | não |
| dominio/resposta | 6 | não |
| dominio/resposta/agentes | 6 | não |
| portas | 11 | não |

### Importações entre camadas

| Origem | Destino | Arestas diretas |
| --- | --- | --- |
| adaptadores | dominio | 24 |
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
| portas | dominio | 11 |

### Importações entre contextos físicos

| Origem | Destino | Arestas diretas |
| --- | --- | --- |
| adaptadores | dominio.(raiz sem contexto) | 24 |
| adaptadores | portas | 3 |
| aplicacao.(raiz sem contexto) | aplicacao.multiagente | 2 |
| aplicacao.(raiz sem contexto) | dominio.(raiz sem contexto) | 26 |
| aplicacao.(raiz sem contexto) | dominio.contas | 1 |
| aplicacao.(raiz sem contexto) | dominio.ingestao | 2 |
| aplicacao.(raiz sem contexto) | dominio.resposta | 10 |
| aplicacao.(raiz sem contexto) | portas | 22 |
| aplicacao.multiagente | aplicacao.(raiz sem contexto) | 11 |
| aplicacao.multiagente | dominio.(raiz sem contexto) | 7 |
| aplicacao.multiagente | dominio.ingestao | 1 |
| aplicacao.multiagente | dominio.resposta | 9 |
| aplicacao.multiagente | portas | 5 |
| app | aplicacao.(raiz sem contexto) | 2 |
| app | composicao | 6 |
| app | dominio.(raiz sem contexto) | 13 |
| app | dominio.contas | 2 |
| app | dominio.perfil | 1 |
| app | dominio.resposta | 4 |
| cli | composicao | 1 |
| cli | dominio.(raiz sem contexto) | 1 |
| composicao | adaptadores | 12 |
| composicao | aplicacao.(raiz sem contexto) | 21 |
| composicao | dominio.(raiz sem contexto) | 1 |
| composicao | dominio.resposta | 1 |
| composicao | portas | 1 |
| dominio.(raiz sem contexto) | dominio.chat | 4 |
| dominio.(raiz sem contexto) | dominio.contas | 3 |
| dominio.(raiz sem contexto) | dominio.gestao | 14 |
| dominio.(raiz sem contexto) | dominio.ingestao | 17 |
| dominio.(raiz sem contexto) | dominio.perfil | 4 |
| dominio.(raiz sem contexto) | dominio.resposta | 11 |
| dominio.chat | dominio.ingestao | 1 |
| dominio.chat | dominio.resposta | 1 |
| dominio.gestao | dominio.(raiz sem contexto) | 1 |
| dominio.gestao | dominio.chat | 1 |
| dominio.gestao | dominio.contas | 1 |
| dominio.gestao | dominio.ingestao | 3 |
| dominio.gestao | dominio.resposta | 1 |
| dominio.ingestao | dominio.(raiz sem contexto) | 4 |
| dominio.perfil | dominio.resposta | 1 |
| dominio.resposta | dominio.ingestao | 3 |
| portas | dominio.(raiz sem contexto) | 10 |
| portas | dominio.resposta | 1 |

### Ciclos (componentes fortemente conexas)

| Módulos |
| --- |

### Arestas dentro dos ciclos

| Origem | Destino |
| --- | --- |

Grafo: 155 módulos, 463 imports internos diretos; 0 componentes cíclicas.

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


### Verificação do fechamento da Fase 3

```text
uv run pytest tests/arquitetura -v
14 passed in 1.56s
uv run pytest -q
1512 passed, 4 deselected, 5 warnings in 78.73s (0:01:18)
uv run lint-imports
Analyzed 198 files, 789 dependencies.
Contracts: 14 kept, 0 broken.
```

Dez arquivos de teste existentes mudam apenas imports, caminhos, alvos de
monkeypatch, chamadas de auxiliar que perdeu `_`, filtros de localização
previstos e a retirada das seis exceções. Auditoria textual confirmou essas
substituições; nenhuma asserção de comportamento mudou. Sem teste novo.
Os avisos são os mesmos de antes. `git diff --check` sem saída, dependências
e hashes intactos. Os apontamentos vivos acompanham os caminhos novos;
specs, ADRs, contexto e retratos anteriores mantêm o histórico.

Fim da Fase 3: o humano decide se segue ou corta.

## Depois da Fase 4 — aplicação (2026-11-01)

Tarefas 9 a 15, após `61b5aec`. Os módulos da aplicação passam aos seis contextos,
os auxiliares comuns saem do `simples`, o `Responder`, o fluxo multiagente e o
`Ingerir` viram passos, e a camada prata, os prompts e os documentos viram pacotes.
Comportamento, construtores, prompts, hashes, SQL e mensagens preservados.

| Medida | Depois da Fase 3 | Depois da Fase 4 |
| --- | --- | --- |
| Linhas em src | 15.344 | 15.755 |
| Módulos / classes / funções | 155 / 246 / 794 | 182 / 247 / 815 |
| Módulos / classes / funções acima do teto | 3 / 1 / 5 | 2 / 0 / 2 |
| Pastas acima de 12 módulos sem __init__ | 1 | 0 |
| Imports internos diretos | 463 | 543 |
| Componentes cíclicas | 0 | 0 |
| Contratos mantidos | 14 | 16 |
| Módulos soltos na raiz de `aplicacao/` (sem __init__) | 29 | 2 |
| Maior módulo da aplicação | 412 (`ativos.py`) | 307 (`multiagente/fluxo.py`) |
| `Responder` (classe) / `__call__` | 256 / 105 | 193 / 34 |
| `EstrategiaMultiagente.__call__` | 131 | 38 |
| `Ingerir.__call__` | 66 | 22 |
| `simples.py` | 392 | 140 |

### Decisões e preservação

- A ordem da aplicação (`chat` acima; `resposta`, `ingestao`, `gestao`, `contas` e
  `perfil` independentes) passou no contrato sem camada extra. Na medida dos
  contextos, `chat` importa só de `resposta` e da raiz, e nenhum dos outros
  contextos importa outro. A interface e as CLIs só importam `aplicacao.gestao`
  (documentos) e a composição.
- O `perfil.py` e o `modelos.py` foram direto para `perfil/parametros.py` e
  `perfil/modelos.py` na tarefa 9: um módulo `perfil.py` não convive com a pasta `perfil/`.
- `simples.py` dividiu-se em `estrategia`, `recuperacao`, `saida` e `simples`; o
  multiagente só importa o `simples` no `fluxo`, para a queda, e um contrato com
  `ignore_imports` de uma única aresta o confere.
- O `Responder` fecha a pergunta pelo `Registrador` (`registro_consulta.py`), que
  monta e grava a `Consulta` e avisa o fim ao observador; o aviso do ramo nomeado
  é `ramos.com_aviso_do_ramo`, que recebe a busca sem filtro como parâmetro.
- Fora da árvore aprovada, para respeitar a R5 e a R17: `ingestao/ativos/mascara.py`
  (a `Mascara` não pode ficar na `montagem`, que chama quem a usa) e
  `ingestao/ativos/utils.py` (`contagem`, usada pelo mapa e pela linha do tempo). Para
  a classe `Ingerir` caber nos 200, `_chunks` virou `chunking.chunks_do_ativo` e
  `_logins`, função do módulo.
- Nomes que perdem o `_` por serem compartilhados (R8), todos com a mesma AST de
  antes: `conversa_da_pessoa`, `identificacao`/`nome_colecao` (já públicos, só
  mudam de módulo), `rotulo`, `REGRAS_FIXAS`, `REGRAS_ORIGEM`, `Mascara`,
  `de_autoria`, `de_mapa`, `de_linha_do_tempo`, `contagem`, `exigir_documento`,
  `exigir_projeto`, `enfileirar`, `exigir_sem_remocao`, `conferir_descricao`
  (o `descricao` esconderia o parâmetro dos casos de uso) e `nome_do_arquivo`.

Auditorias: as 19 definições do `simples.py`, as 21 dos prompts, as 33 de `ativos.py`
e as 23 de `documentos.py` têm a mesma AST depois de normalizar os nomes acima; todas
as constantes de texto dos prompts são idênticas; o hash do modo simples e os do
multiagente seguem os dos testes. O restante (`Responder`, fluxo e `Ingerir`) foi
conferido pela suíte de comportamento, que não mudou.

### Catraca depois da Fase 4

Saíram: a pasta `aplicacao`, o import privado `conversa_da_pessoa`, o módulo
`ativos.py`, a classe `Responder` e as funções `Responder.__call__`,
`EstrategiaMultiagente.__call__` e `Ingerir.__call__`. Nenhuma acrescentada. Restam, das
Fases 5 e 6: `composicao.py` (módulo e `montar_app`), `app/tabelas.py` e
`painel_ingestao`.

### Saída integral depois da Fase 4

## Medição da arquitetura (SPEC-034)

Total: 15755 linhas em 182 módulos; 247 classes; 815 funções e métodos.

### Linhas por módulo

| Módulo (relativo a src/rag_fabrica) | Linhas |
| --- | --- |
| __init__.py | 1 |
| adaptadores/__init__.py | 1 |
| adaptadores/chroma.py | 214 |
| adaptadores/documentos/__init__.py | 6 |
| adaptadores/documentos/armazem.py | 38 |
| adaptadores/documentos/extrator.py | 127 |
| adaptadores/embedder_local.py | 124 |
| adaptadores/gemini.py | 157 |
| adaptadores/git.py | 231 |
| adaptadores/github/__init__.py | 16 |
| adaptadores/github/client.py | 63 |
| adaptadores/github/identidades.py | 62 |
| adaptadores/github/mappers.py | 84 |
| adaptadores/github/organizacao.py | 36 |
| adaptadores/github/queries.py | 91 |
| adaptadores/github/rastreador.py | 97 |
| adaptadores/openai_compativel.py | 124 |
| adaptadores/provedores.py | 37 |
| adaptadores/sistema/__init__.py | 1 |
| adaptadores/sistema/memoria.py | 23 |
| adaptadores/sistema/pseudonimo.py | 23 |
| adaptadores/sistema/relogio.py | 12 |
| adaptadores/sqlite/__init__.py | 12 |
| adaptadores/sqlite/agenda.py | 43 |
| adaptadores/sqlite/catalogo/__init__.py | 9 |
| adaptadores/sqlite/catalogo/completo.py | 10 |
| adaptadores/sqlite/catalogo/consultas.py | 151 |
| adaptadores/sqlite/catalogo/inventario.py | 98 |
| adaptadores/sqlite/catalogo/projetos.py | 86 |
| adaptadores/sqlite/catalogo/repositorios.py | 111 |
| adaptadores/sqlite/conversas.py | 85 |
| adaptadores/sqlite/database.py | 49 |
| adaptadores/sqlite/documentos.py | 163 |
| adaptadores/sqlite/feedback.py | 60 |
| adaptadores/sqlite/fila.py | 153 |
| adaptadores/sqlite/mappers.py | 237 |
| adaptadores/sqlite/perfis.py | 47 |
| adaptadores/sqlite/usuarios.py | 45 |
| aplicacao/__init__.py | 1 |
| aplicacao/acesso.py | 31 |
| aplicacao/chat/__init__.py | 1 |
| aplicacao/chat/conversas.py | 155 |
| aplicacao/chat/feedback.py | 47 |
| aplicacao/contas/__init__.py | 1 |
| aplicacao/contas/usuarios.py | 109 |
| aplicacao/gestao/__init__.py | 1 |
| aplicacao/gestao/catalogo.py | 12 |
| aplicacao/gestao/documentos/__init__.py | 35 |
| aplicacao/gestao/documentos/edicao.py | 95 |
| aplicacao/gestao/documentos/envio.py | 92 |
| aplicacao/gestao/documentos/formato.py | 60 |
| aplicacao/gestao/documentos/leitura.py | 74 |
| aplicacao/gestao/documentos/regras.py | 39 |
| aplicacao/gestao/inventario.py | 123 |
| aplicacao/gestao/jobs.py | 118 |
| aplicacao/gestao/painel.py | 98 |
| aplicacao/gestao/projetos.py | 110 |
| aplicacao/gestao/repositorios.py | 116 |
| aplicacao/gestao/sincronizacao.py | 134 |
| aplicacao/ingestao/__init__.py | 1 |
| aplicacao/ingestao/ativos/__init__.py | 40 |
| aplicacao/ingestao/ativos/autoria.py | 60 |
| aplicacao/ingestao/ativos/linha_do_tempo.py | 120 |
| aplicacao/ingestao/ativos/mapa.py | 122 |
| aplicacao/ingestao/ativos/mascara.py | 15 |
| aplicacao/ingestao/ativos/montagem.py | 135 |
| aplicacao/ingestao/ativos/utils.py | 4 |
| aplicacao/ingestao/chunking.py | 100 |
| aplicacao/ingestao/colecoes.py | 22 |
| aplicacao/ingestao/execucao.py | 150 |
| aplicacao/ingestao/indexacao_documentos.py | 159 |
| aplicacao/ingestao/ingerir.py | 298 |
| aplicacao/ingestao/levantamento.py | 129 |
| aplicacao/ingestao/reindexacao.py | 63 |
| aplicacao/ingestao/remocao.py | 23 |
| aplicacao/ingestao/selecao.py | 115 |
| aplicacao/perfil/__init__.py | 1 |
| aplicacao/perfil/modelos.py | 93 |
| aplicacao/perfil/parametros.py | 113 |
| aplicacao/resposta/__init__.py | 1 |
| aplicacao/resposta/chamadas.py | 214 |
| aplicacao/resposta/estrategia.py | 59 |
| aplicacao/resposta/multiagente/__init__.py | 1 |
| aplicacao/resposta/multiagente/compositor.py | 102 |
| aplicacao/resposta/multiagente/especialistas.py | 99 |
| aplicacao/resposta/multiagente/ferramentas.py | 103 |
| aplicacao/resposta/multiagente/fluxo.py | 307 |
| aplicacao/resposta/multiagente/orquestrador.py | 44 |
| aplicacao/resposta/multiagente/prompts/__init__.py | 30 |
| aplicacao/resposta/multiagente/prompts/compositor.py | 130 |
| aplicacao/resposta/multiagente/prompts/especialistas.py | 89 |
| aplicacao/resposta/multiagente/prompts/orquestrador.py | 58 |
| aplicacao/resposta/multiagente/prompts/trechos.py | 11 |
| aplicacao/resposta/multiagente/prompts/verificador.py | 74 |
| aplicacao/resposta/multiagente/verificador.py | 126 |
| aplicacao/resposta/prompt.py | 165 |
| aplicacao/resposta/ramos.py | 141 |
| aplicacao/resposta/recuperacao.py | 123 |
| aplicacao/resposta/registro_consulta.py | 134 |
| aplicacao/resposta/responder.py | 287 |
| aplicacao/resposta/saida.py | 92 |
| aplicacao/resposta/simples.py | 140 |
| aplicacao/segredos.py | 63 |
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
| dominio/__init__.py | 187 |
| dominio/chat/__init__.py | 23 |
| dominio/chat/conversa.py | 51 |
| dominio/chat/feedback.py | 29 |
| dominio/contas/__init__.py | 39 |
| dominio/contas/acesso.py | 86 |
| dominio/contas/consentimento.py | 25 |
| dominio/gestao/__init__.py | 63 |
| dominio/gestao/estado.py | 26 |
| dominio/gestao/jobs.py | 76 |
| dominio/gestao/painel.py | 49 |
| dominio/gestao/progresso.py | 61 |
| dominio/gestao/projetos.py | 49 |
| dominio/gestao/sincronizacao.py | 37 |
| dominio/gestao/situacao.py | 29 |
| dominio/ingestao/__init__.py | 117 |
| dominio/ingestao/ativo.py | 26 |
| dominio/ingestao/autoria.py | 77 |
| dominio/ingestao/captura.py | 94 |
| dominio/ingestao/chunk.py | 127 |
| dominio/ingestao/diferenca.py | 69 |
| dominio/ingestao/documentos.py | 93 |
| dominio/ingestao/fontes.py | 117 |
| dominio/ingestao/inventario.py | 194 |
| dominio/ingestao/repositorio.py | 24 |
| dominio/perfil/__init__.py | 21 |
| dominio/perfil/modelos.py | 74 |
| dominio/perfil/parametros.py | 51 |
| dominio/resposta/__init__.py | 89 |
| dominio/resposta/agentes/__init__.py | 51 |
| dominio/resposta/agentes/etapa.py | 31 |
| dominio/resposta/agentes/leitura.py | 22 |
| dominio/resposta/agentes/marcas.py | 14 |
| dominio/resposta/agentes/papeis.py | 70 |
| dominio/resposta/agentes/plano.py | 65 |
| dominio/resposta/agentes/veredito.py | 63 |
| dominio/resposta/consulta.py | 45 |
| dominio/resposta/depuracao.py | 33 |
| dominio/resposta/diagramas.py | 92 |
| dominio/resposta/ramos.py | 112 |
| dominio/resposta/resposta.py | 35 |
| dominio/resposta/trecho.py | 14 |
| dominio/taxonomia.py | 15 |
| portas/__init__.py | 65 |
| portas/agenda.py | 23 |
| portas/catalogo.py | 97 |
| portas/coleta.py | 70 |
| portas/conversas.py | 58 |
| portas/documentos.py | 98 |
| portas/fila.py | 57 |
| portas/geracao.py | 82 |
| portas/indice.py | 111 |
| portas/perfis.py | 30 |
| portas/relogio.py | 13 |
| portas/usuarios.py | 33 |

### Módulos acima de 400 linhas

| Módulo | Linhas |
| --- | --- |
| app/tabelas.py | 401 |
| composicao.py | 655 |

### Classes e funções acima do teto

| Arquivo | Tipo | Símbolo | Início | Linhas | Teto |
| --- | --- | --- | --- | --- | --- |
| app/app_pages/repositorios.py | função | painel_ingestao | 75 | 72 | 60 |
| composicao.py | função | montar_app | 565 | 91 | 60 |

### Módulos imediatos por pasta (sem __init__)

| Pasta | Módulos | Acima de 12 |
| --- | --- | --- |
| . | 1 | não |
| adaptadores | 6 | não |
| adaptadores/documentos | 2 | não |
| adaptadores/github | 6 | não |
| adaptadores/sistema | 3 | não |
| adaptadores/sqlite | 9 | não |
| adaptadores/sqlite/catalogo | 5 | não |
| aplicacao | 2 | não |
| aplicacao/chat | 2 | não |
| aplicacao/contas | 1 | não |
| aplicacao/gestao | 7 | não |
| aplicacao/gestao/documentos | 5 | não |
| aplicacao/ingestao | 9 | não |
| aplicacao/ingestao/ativos | 6 | não |
| aplicacao/perfil | 2 | não |
| aplicacao/resposta | 9 | não |
| aplicacao/resposta/multiagente | 6 | não |
| aplicacao/resposta/multiagente/prompts | 5 | não |
| app | 8 | não |
| app/app_pages | 11 | não |
| cli | 1 | não |
| dominio | 1 | não |
| dominio/chat | 2 | não |
| dominio/contas | 2 | não |
| dominio/gestao | 7 | não |
| dominio/ingestao | 9 | não |
| dominio/perfil | 2 | não |
| dominio/resposta | 6 | não |
| dominio/resposta/agentes | 6 | não |
| portas | 11 | não |

### Importações entre camadas

| Origem | Destino | Arestas diretas |
| --- | --- | --- |
| adaptadores | dominio | 24 |
| adaptadores | portas | 3 |
| aplicacao | dominio | 80 |
| aplicacao | portas | 35 |
| app | aplicacao | 2 |
| app | composicao | 6 |
| app | dominio | 20 |
| cli | composicao | 1 |
| cli | dominio | 1 |
| composicao | adaptadores | 12 |
| composicao | aplicacao | 21 |
| composicao | dominio | 2 |
| composicao | portas | 1 |
| portas | dominio | 11 |

### Importações entre contextos físicos

| Origem | Destino | Arestas diretas |
| --- | --- | --- |
| adaptadores | dominio.(raiz sem contexto) | 24 |
| adaptadores | portas | 3 |
| aplicacao.(raiz sem contexto) | dominio.(raiz sem contexto) | 1 |
| aplicacao.(raiz sem contexto) | portas | 1 |
| aplicacao.chat | aplicacao.(raiz sem contexto) | 4 |
| aplicacao.chat | aplicacao.resposta | 1 |
| aplicacao.chat | dominio.(raiz sem contexto) | 2 |
| aplicacao.chat | portas | 2 |
| aplicacao.contas | aplicacao.(raiz sem contexto) | 1 |
| aplicacao.contas | dominio.(raiz sem contexto) | 1 |
| aplicacao.contas | dominio.contas | 1 |
| aplicacao.contas | portas | 1 |
| aplicacao.gestao | aplicacao.(raiz sem contexto) | 10 |
| aplicacao.gestao | dominio.(raiz sem contexto) | 12 |
| aplicacao.gestao | portas | 11 |
| aplicacao.ingestao | aplicacao.(raiz sem contexto) | 3 |
| aplicacao.ingestao | dominio.(raiz sem contexto) | 12 |
| aplicacao.ingestao | dominio.ingestao | 2 |
| aplicacao.ingestao | portas | 7 |
| aplicacao.perfil | aplicacao.(raiz sem contexto) | 3 |
| aplicacao.perfil | dominio.(raiz sem contexto) | 2 |
| aplicacao.perfil | dominio.resposta | 1 |
| aplicacao.perfil | portas | 2 |
| aplicacao.resposta | aplicacao.(raiz sem contexto) | 4 |
| aplicacao.resposta | dominio.(raiz sem contexto) | 20 |
| aplicacao.resposta | dominio.ingestao | 2 |
| aplicacao.resposta | dominio.resposta | 24 |
| aplicacao.resposta | portas | 11 |
| app | aplicacao.gestao | 2 |
| app | composicao | 6 |
| app | dominio.(raiz sem contexto) | 13 |
| app | dominio.contas | 2 |
| app | dominio.perfil | 1 |
| app | dominio.resposta | 4 |
| cli | composicao | 1 |
| cli | dominio.(raiz sem contexto) | 1 |
| composicao | adaptadores | 12 |
| composicao | aplicacao.chat | 2 |
| composicao | aplicacao.contas | 1 |
| composicao | aplicacao.gestao | 8 |
| composicao | aplicacao.ingestao | 7 |
| composicao | aplicacao.perfil | 2 |
| composicao | aplicacao.resposta | 1 |
| composicao | dominio.(raiz sem contexto) | 1 |
| composicao | dominio.resposta | 1 |
| composicao | portas | 1 |
| dominio.(raiz sem contexto) | dominio.chat | 4 |
| dominio.(raiz sem contexto) | dominio.contas | 3 |
| dominio.(raiz sem contexto) | dominio.gestao | 14 |
| dominio.(raiz sem contexto) | dominio.ingestao | 17 |
| dominio.(raiz sem contexto) | dominio.perfil | 4 |
| dominio.(raiz sem contexto) | dominio.resposta | 11 |
| dominio.chat | dominio.ingestao | 1 |
| dominio.chat | dominio.resposta | 1 |
| dominio.gestao | dominio.(raiz sem contexto) | 1 |
| dominio.gestao | dominio.chat | 1 |
| dominio.gestao | dominio.contas | 1 |
| dominio.gestao | dominio.ingestao | 3 |
| dominio.gestao | dominio.resposta | 1 |
| dominio.ingestao | dominio.(raiz sem contexto) | 4 |
| dominio.perfil | dominio.resposta | 1 |
| dominio.resposta | dominio.ingestao | 3 |
| portas | dominio.(raiz sem contexto) | 10 |
| portas | dominio.resposta | 1 |

### Ciclos (componentes fortemente conexas)

| Módulos |
| --- |

### Arestas dentro dos ciclos

| Origem | Destino |
| --- | --- |

Grafo: 182 módulos, 543 imports internos diretos; 0 componentes cíclicas.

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

### Verificação do fechamento da Fase 4

```text
uv run pytest tests/arquitetura -v
15 passed
uv run pytest -q
1526 passed, 4 deselected, 5 warnings in 78.18s (0:01:18)
uv run lint-imports
Contracts: 16 kept, 0 broken.
```

Os testes existentes só mudam imports, `monkeypatch` por caminho de módulo, os
caminhos de `test_fronteiras.py` e a catraca; cinco arquivos mudam o import de símbolos
que saíram do `simples` e do `ingerir`, e duas asserções de fronteira comparam
o texto com os espaços normalizados, porque o caminho novo, mais longo, quebra a linha
na saída do `lint-imports`. Testes novos: o espelho dos contextos, a ordem dos
contextos da aplicação (6 violações), as entradas sem `ingestao` e `resposta` (4
importações) e o multiagente sem o `simples` (3 módulos). Nenhuma asserção de
comportamento mudou.

Fim da Fase 4: o humano decide se segue ou corta.

## Depois da Fase 5 — composição (2026-11-01)

Tarefa 16, após `8f77c1c`. O `composicao.py` virou o pacote `composicao/`, e o `montar_app`
virou montagens por área. Comportamento, construtores, mensagens de erro e a ordem das
verificações de configuração preservados.

| Medida | Depois da Fase 4 | Depois da Fase 5 |
| --- | --- | --- |
| Linhas em src | 15.755 | 15.925 |
| Módulos / classes / funções | 182 / 247 / 815 | 187 / 248 / 824 |
| Módulos / classes / funções acima do teto | 2 / 0 / 2 | 1 / 0 / 1 |
| Imports internos diretos | 543 | 568 |
| Componentes cíclicas | 0 | 0 |
| Contratos mantidos | 16 | 16 |
| Maior módulo da composição | 655 (`composicao.py`) | 343 (`servicos_app.py`) |
| `montar_app` | 91 | 14 |

### Decisões e preservação

- `ModoLogin` ficou em `settings.py`, e não em `login.py`, como a árvore previa: a
  `Configuracao` o usa, e o `login.py` usa a `Configuracao` (R5).
- As fábricas do catálogo, da fila, dos documentos e do armazém ficam em `factories.py`,
  porque o app e o worker as usam; o teste de limites da fila chama `composicao.factories.fila`.
- Só `composicao/settings.py` lê `.env` e ambiente (R2), conferido por `test_segredos.py`.
  Os filtros de nome de modelo e de provedor em `test_composicao.py` excluem a pasta
  `composicao/` inteira, como excluíam o arquivo.
- As seis montagens por área devolvem dicionários que se somam por `**` no `ServicosApp`,
  que não mudou; um campo duplicado ou ausente falha na construção.
- As definições de `CHAVES`, dos embedders locais e das fábricas têm o mesmo texto e as
  mesmas revisões de pesos de antes.

### Catraca depois da Fase 5

Saíram `composicao.py` (módulo) e `composicao.py:montar_app` (função). Restam `app/tabelas.py`
e `painel_ingestao`, da Fase 6.

### Verificação do fechamento da Fase 5

```text
uv run pytest tests/arquitetura -v
15 passed
uv run pytest -q
1526 passed, 4 deselected, 5 warnings in 80.32s (0:01:20)
uv run lint-imports
Contracts: 16 kept, 0 broken.
```

Fim da Fase 5: o humano decide se segue ou corta.

## Depois da Fase 6 — interface (2026-11-01)

Tarefa 17, após `f06b075`. O `interface.py` virou `app/components/`, o `tabelas.py` virou
`app/formatters/` (sem Streamlit), as funções genéricas foram para `app/utils.py`, e o
`painel_ingestao` virou funções no mesmo arquivo. O que as páginas desenham não mudou.

| Medida | Depois da Fase 5 | Depois da Fase 6 |
| --- | --- | --- |
| Linhas em src | 15.925 | 16.142 |
| Módulos / classes / funções | 187 / 248 / 824 | 202 / 248 / 827 |
| Módulos / classes / funções acima do teto | 1 / 0 / 1 | 0 / 0 / 0 |
| Imports internos diretos | 568 | 612 |
| Componentes cíclicas | 0 | 0 |
| Contratos mantidos | 16 | 16 |
| `interface.py` / `tabelas.py` | 235 / 401 | 0 / 0 (substituídos) |
| Maior módulo de `components/` e `formatters/` | 401 (`tabelas.py`) | 112 (`formatters/repositorios.py`) |
| `painel_ingestao` | 72 | 13 |

### Decisões e preservação

- Todas as definições movidas têm a mesma AST das originais, a menos de três nomes que perdem o
  `_` (R8): `TIPO_JOB`, `STATUS_JOB` e `sem_acento`. Nenhum rótulo, cor, ícone ou texto mudou.
- `formatters/provedores.py` está fora da árvore aprovada: a tabela de provedores de geração
  não cabia em nenhum módulo da lista.
- `FUSO` não passa mais pela interface; a página Sincronização o importa da composição.
- **Exceção permanente da R17 (a decidir pelo humano):** `app/utils.py` guarda `duracao`,
  `faixa_de_data` e `sem_acento`, como o critério manda, mas cada uma tem um só chamador. A guarda
  passou a contar os usuários no pacote inteiro (subpacotes incluídos), e as três violações ficam
  na categoria `utils` da catraca, com motivo.

### Catraca depois da Fase 6

Saíram `app/tabelas.py` e `painel_ingestao`. A catraca de tamanho, de pastas, de `__init__`, de
privados, de `TYPE_CHECKING` e de nomes ficou vazia. Resta a categoria `utils`, com três
exceções permanentes justificadas acima.

### Verificação do fechamento da Fase 6

```text
uv run pytest tests/arquitetura -v
15 passed
uv run pytest -q
1526 passed, 4 deselected, 5 warnings in 79.16s (0:01:19)
uv run lint-imports
Contracts: 16 kept, 0 broken.
```

Fim da Fase 6: o humano decide se segue ou corta.

## Depois da Fase 7 — fechamento (2026-11-01)

### Tarefa 18: espelho dos testes

Os testes de domínio e de aplicação ficam na pasta do contexto do módulo que cobrem, com os
mesmos seis nomes das pastas de `src/` (R16). Foi só `git mv` (64 arquivos, todos com o
histórico seguido por `git log --follow`), mais 12 `__init__.py` vazios, um por pasta nova, e a
troca dos 22 imports `tests.aplicacao.*` e `tests.dominio.*` dos testes que importam o `mundo`
do multiagente ou as fixtures de outro teste.

| Pasta de testes | Cobre |
| --- | --- |
| `tests/dominio/ingestao/` | Entidades, autoria, classe do ramo, diferença do índice, documentos, inventário, ramos |
| `tests/dominio/resposta/` | Agentes, diagramas, ramo nomeado |
| `tests/dominio/chat/`, `gestao/`, `contas/`, `perfil/` | Conversa e feedback; jobs e agenda; acesso; perfil |
| `tests/aplicacao/ingestao/` | Prata, chunking, `Ingerir`, indexação de documentos, reindexação, remoção, seleção |
| `tests/aplicacao/resposta/` | `Responder`, prompt, recuperação, chamadas, depuração e `multiagente/` |
| `tests/aplicacao/gestao/` | Fila de jobs, painel, projetos, repositórios, inventário, sincronização, documentos |
| `tests/aplicacao/chat/`, `contas/`, `perfil/` | Conversas e feedback; usuários; modelos e parâmetros |
| `tests/aplicacao/test_segredos.py` | Fica na raiz, como `aplicacao/segredos.py` |

Critério de escolha: o contexto do módulo de `src/` que o teste mais importa. Os testes que
cruzam contextos (`test_responder_documentos.py`, `test_projetos.py`) ficam com o contexto do caso
de uso que dá nome ao teste.

### Tarefa 19: dependências

Auditoria do `src/` (todos os `import` de raiz externa) contra o `pyproject.toml`. A saída foi a da
tabela "Dependências: uso e decisão prevista", agora com a decisão tomada:

| Dependência | Uso no `src/` | Decisão |
| --- | --- | --- |
| `altair>=6.3.0` | `app/app_pages/painel.py` (gráfico de consultas por dia) | **Declarada.** Vinha só como dependência do Streamlit |
| `pandas>=3.0.6` | `app/app_pages/painel.py` e `app/components/tabela.py` | **Declarada.** Idem |
| `chromadb`, `google-genai`, `pypdf`, `python-dotenv`, `sentence-transformers`, `torch`, `streamlit[auth]` | Um adaptador ou a interface cada | Ficam |
| `torchvision` | Sem import direto; o processador do EmbeddingGemma 2 o exige (comentário no `pyproject.toml`) | Fica |
| `import-linter`, `pytest` (dev) | Contratos e testes | Ficam |

Nenhuma dependência saiu: todas as declaradas têm uso. Os pisos de `pandas` e `altair` são as
versões que o `uv.lock` já resolvia (3.0.6 e 6.3.0), então o `uv lock` só acrescentou quatro linhas
(duas em `dependencies` e duas em `requires-dist` do próprio projeto) e **nenhuma versão mudou**:
os hashes dos pacotes, dos modelos e do RAGAS seguem iguais (a comparação de avaliações vale).
Motivo da declaração: uma versão nova do Streamlit poderia tirar as duas do ambiente sem aviso, e
o painel deixaria de abrir (RNF08).

```text
uv lock
Resolved 135 packages in 4.42s
uv sync --locked
(sem erro)
uv run python -c "import chromadb, google.genai, pypdf, dotenv, sentence_transformers, torch, torchvision, streamlit, authlib, pandas, altair"
chromadb 1.5.9 | torch 2.14.1+cpu | streamlit 1.66.0 | pandas 3.0.6 | altair 6.3.0
```

### Tarefa 20: relatório final

Medida de fechamento: `uv run python scripts/medir_arquitetura.py` depois da tarefa 19, com a
mesma convenção de contagem do "antes" (fonte `46f73c4`).

#### Antes e depois

| Medida | Antes | Depois |
| --- | --- | --- |
| Linhas em `src/` | 14.505 | 16.142 |
| Módulos / classes / funções e métodos | 96 / 237 / 790 | 202 / 248 / 827 |
| Maior módulo (linhas) | 1.211 (`adaptadores/sqlite/__init__.py`) | 369 (`app/app_pages/repositorios.py`) |
| Módulos acima do alvo de 300 | 14 | 4 (369, 343, 325 e 307) |
| Módulos / classes / funções acima do teto | 6 / 2 / 6 | 0 / 0 / 0 |
| Pastas acima de 12 módulos | 2 (`aplicacao` 29, `dominio` 18) | 0 (a maior tem 11: `portas/`, `app/app_pages/`) |
| Componentes cíclicas | 1 (`agentes` ↔ `inventario` ↔ `modelos`) | 0 |
| Imports internos diretos | 303 | 612 |
| Contratos do import-linter | 9 | 16 |
| Guardas de `tests/arquitetura/` | 0 | 15 |
| Testes | 1.484 passed | 1.526 passed (os 42 a mais são as guardas e os testes de quebra dos contratos) |
| Dependências declaradas (sem as de desenvolvimento) | 8 | 10 (`altair` e `pandas`) |

O número de imports diretos dobra porque os módulos maiores viraram vários menores: o mesmo
acoplamento aparece como mais arestas curtas, e nenhuma delas fecha ciclo nem atravessa a ordem
dos contextos. Os 202 módulos têm uma docstring cada, e os 33 pacotes, um `README.md`.

#### Decisão de cada ponto encontrado

| Ponto do "antes" | Decisão | Tarefa | Situação |
| --- | --- | --- | --- |
| Seis módulos, duas classes e seis funções acima do teto | Dividir; preservar texto e ordem dos passos | 3, 5, 6, 12, 13, 14, 16, 17 | Feito; catraca de tamanho vazia |
| Domínio e aplicação planos | Seis contextos nas duas camadas, com a ordem por contrato | 3, 9 | Feito; `test_contextos_espelhados` |
| Ciclos por pares no domínio | Retirar `TYPE_CHECKING`; `gestao/situacao.py` evita o ciclo do painel | 3 | Feito; zero componentes cíclicas |
| Multiagente importa auxiliares do simples | `recuperacao`, `saida` e `estrategia` fora do `simples` | 11 | Feito; contrato com teste de quebra |
| `feedback` importa `conversas._da_pessoa` | `acesso.conversa_da_pessoa` | 10 | Feito |
| `indexacao_documentos` importa `ingerir` | `ingestao/colecoes.py` | 10 | Feito |
| Portas e SQLite com lógica no `__init__` | Módulos por área; `__init__` só reexporta | 5, 6 | Feito |
| `app_pages` sem README e `relogio` sem docstring | README e docstring | 2 | Feito |
| Testes fora da árvore dos contextos | `git mv` para `tests/<camada>/<contexto>/` | 18 | Feito |
| `pandas` e `altair` só transitivas | Declaradas com o piso do lock | 19 | Feito; nenhuma versão mudou |
| Documentos com caminhos antigos | `grep` dos caminhos que saíram | 20 | Feito; ver abaixo |

#### Exceções permanentes (a catraca)

Nenhuma. No fechamento da Fase 7 sobravam três, na categoria `utils`: `duracao`, `faixa_de_data`
e `sem_acento`, de `app/utils.py`, cada uma com um só chamador, quando a R17 pede dois ou mais. O
critério da spec mandava as funções genéricas para `app/utils.py`, e a R17 mede quem usa; as duas
leituras se contradiziam nesses três casos.

**Decisão do humano no `/revisar` de 2026-11-02 (tarefa 22):** cada função foi para junto do
chamador, e `app/utils.py` saiu.

| Função | Para onde | Chamador |
| --- | --- | --- |
| `duracao` | `formatters/jobs.py` (reexportada por `formatters`) | página Repositórios |
| `faixa_de_data` | `formatters/conversas.py` (reexportada por `formatters`) | página do chat |
| `sem_acento` | `formatters/conversas.py`, de novo privada (`_sem_acento`) | `filtrar_conversas`, no mesmo módulo |

Os corpos não mudaram. Nos testes, só o import de `duracao` e de `faixa_de_data` mudou. Todas as
categorias da catraca estão vazias. A R17 continua valendo para os `utils` que já cumprem a regra
(`aplicacao/ingestao/ativos/utils.py`).

#### Conferência dos caminhos antigos

Dos 62 módulos de `src/rag_fabrica/` do "antes" que já não existem (`aplicacao/ingerir.py`,
`dominio/modelos.py`, `app/interface.py`, `app/tabelas.py` e os demais), um `grep` dos caminhos
com barra e com ponto, nos documentos vivos (`AGENTS.md`, `README.md`, `docs/` fora de specs
finalizadas e abandonadas, ADRs e `docs/contexto/`, os READMEs dos pacotes, `.claude/` e `docker/`),
achou cinco menções, corrigidas: `aplicacao/chamadas.py` no `/revisar`, `local.py` (duas vezes)
em `capacidade.md`, `responder.py` em `modelos.md` e `app/interface.py` em `aprendizados.md`.
Ficam como estão, por regra da spec, as specs finalizadas e abandonadas, os ADRs, os documentos de
`docs/contexto/`, o histórico de `estado.md` e as seções de saída real deste relatório, que citam os
caminhos da época.

#### O que a entrega deixa para o texto do TCC

- A figura de pacotes por contexto está em [`visao-geral.md`](visao-geral.md) ("Contextos"), com os
  nomes de padrão de projeto ao lado de cada camada (`dominio` = domain, `adaptadores` = adapters
  e a infraestrutura, `composicao` = composition root, `app` = a view).
- As regras R1 a R17 ficam numa tabela em `visao-geral.md`, cada uma com o que a confere. Isso
  sustenta, no Cap. 4, que as fronteiras são testadas e não só descritas (KM A4, como ferramenta
  de KM: o artefato fica legível para quem o mantém depois).
- Nenhum comportamento, hash de instruções, texto de prompt, SQL ou versão de dependência mudou:
  a avaliação que vier depois vale sobre o mesmo sistema.

#### Verificação do fechamento

```text
uv run pytest tests/arquitetura -v
15 passed
uv run pytest -q
1526 passed, 4 deselected, 5 warnings in 79.94s (0:01:19)
uv run lint-imports
Contracts: 16 kept, 0 broken.
uv sync --locked
(sem erro)
```

Fim da Fase 7. Resta o `/verificar`, que inclui o passo manual pelo Compose.
