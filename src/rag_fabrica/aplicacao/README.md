# `aplicacao`

Os casos de uso. Só usam `dominio` e `portas`; quem monta as dependências é a composição.

| Área | Arquivos |
| --- | --- |
| Resposta | `responder.py` (o mesmo caminho do chat e da avaliação, RF19), `simples.py` (modo simples: uma busca e uma chamada), [`multiagente/`](multiagente/README.md) (orquestrador, especialistas, compositor e verificador), `chamadas.py` (teto de chamadas e registro de cada etapa), `prompt.py` (instruções, regras fixas e a moldura da política de resposta) |
| Chat | `conversas.py` (`IniciarConversa`, `Perguntar`, com dono e permissão conferidos; `CatalogoDaConversa` soma as portas de projetos e repositórios para `Perguntar`), `feedback.py` |
| Ingestão (worker) | `ingerir.py`, `ativos.py` (camada prata), `selecao.py` (classe de cada arquivo, RF15), `chunking.py`, `segredos.py` (máscara, RF18), `indexacao_documentos.py`, `reindexacao.py`, `remocao.py`, `execucao.py` (consome a fila, com o limite de execuções simultâneas e o teto de memória), `sincronizacao.py` (agenda e sincronização sob demanda, só enfileiram) |
| Gestão (admin) | `projetos.py`, `repositorios.py`, `documentos.py`, `usuarios.py`, `perfil.py` (versão nova do perfil e a configuração da resposta), `modelos.py`, `jobs.py` (inclui o `PainelDaIngestao`, a fila ao vivo para o admin), `ramos.py` (o ramo nomeado na pergunta, SPEC-044), `levantamento.py`, `inventario.py`, `painel.py`, `catalogo.py` |
| Acesso | `acesso.py`: `exigir_admin` e `exigir_permissao`, chamados em cada caso de uso (RF11, ADR-0016) |

A flag `MODO_MULTIAGENTE` escolhe a estratégia dentro do `Responder`. O `observador`, opcional, é o modo desenvolvedor e só aceita admin.
