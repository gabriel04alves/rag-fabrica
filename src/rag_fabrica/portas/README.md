# `portas`

O que o núcleo espera do mundo externo (ADR-0005). As portas são `Protocol`s;
os adaptadores as implementam, e os testes usam fakes em memória.
A API continua reexportada por `rag_fabrica.portas`.

| Módulo | Responsabilidade |
| --- | --- |
| `coleta.py` | `Coletor`, `Historico`, `Organizacao`, `Rastreador` e `Identidades`: coleta e leitura da camada bruta. |
| `indice.py` | `Vetor`, `Embedder` e `IndiceVetorial`: embedding, busca e escrita pelo worker. |
| `geracao.py` | `Gerador`, `ModeloEscolhido`, `ProvedorIndisponivel`, `CadeiaModelos`, `ProvedoresGeracao` e `Observador`: geração, fallback e depuração. |
| `catalogo.py` | `CatalogoRepositorios`, `CatalogoInventario`, `CatalogoProjetos` e `RegistroConsultas`; `Catalogo` é a soma das quatro. |
| `perfis.py` | `Perfis`: versões imutáveis dos parâmetros da resposta. |
| `agenda.py` | `Agenda`: configuração e última execução da sincronização. |
| `fila.py` | `Fila`: jobs, reserva de execução e progresso do worker. |
| `conversas.py` | `Conversas` e `Feedbacks`: histórico do chat e votos nas respostas. |
| `usuarios.py` | `Usuarios` e `Pseudonimizador`: contas, consentimento e id opaco do log. |
| `documentos.py` | `Documentos`, `ArmazemDocumentos` e `Extrator`: catálogo, originais e partes mascaradas. |
| `relogio.py` | `Relogio`: tempo civil e monotônico. |
| `avaliacao.py` | `ArmazemAvaliacao` (golden, rodadas e relatórios) `Ambiente` (commit, bibliotecas e data de coleta) `Juiz` (fidelidade e correção factual do RAGAS) e `LeituraUso` (a cópia do banco para o relatório de uso) da avaliação (SPEC-057). |

Os casos de uso anotam o catálogo pelo agregado utilizado (R11). O `Responder`
e o painel usam `RegistroConsultas`; ingestão e gestão dos repositórios usam
`CatalogoRepositorios`; inventário usa `CatalogoInventario`; gestão e acesso
a projetos usam `CatalogoProjetos`. `EscopoDoProjeto` só lê os repositórios
indexados e usa `CatalogoRepositorios`. O `Perguntar` usa a soma de projetos
e repositórios, declarada como `CatalogoDaConversa` no consumidor
`aplicacao/chat/conversas.py`, sem inventário nem registro de consultas.
Construtores, adaptadores e fakes continuam recebendo os mesmos objetos.

Nenhuma porta conhece nome de modelo ou de provedor (ADR-0021).
