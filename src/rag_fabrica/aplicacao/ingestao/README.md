# `aplicacao/ingestao`

Do repositório e do documento ao índice. Só o worker executa estes casos de uso (RF02); a interface os pede pela fila (`gestao/jobs.py`).

| Módulo | Responsabilidade |
| --- | --- |
| `ingerir.py` | `Ingerir`: código, documentação, issues, PRs e commits no índice. |
| `selecao.py` | Quais arquivos entram e com que classe (RF15). |
| `colecoes.py` | `identificacao` do embedder e `nome_colecao`: uma collection por repositório e configuração (ADR-0003, RNF03). |
| `chunking.py` | Do ativo aos chunks, por janela deslizante de linhas. |
| `ativos.py` | Camada prata: arquivos, discussões, commits, autoria, mapa e linha do tempo viram ativos (RF13, RF15, RF18). |
| `levantamento.py` | `LevantarInventario`: a descoberta da organização (RF01). |
| `execucao.py` | `ExecutarProximoJob`: o laço do worker, com o limite de execuções e o teto de memória (RF02, RNF02). |
| `reindexacao.py` | `ReindexarTudo`: refaz o índice da camada bruta (SPEC-032). |
| `remocao.py` | `RemoverRepositorio`: tira um repositório do índice (SPEC-005). |
| `indexacao_documentos.py` | `IndexarDocumento` e `RemoverDocumento` (RF04, RF18). |
