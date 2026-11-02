# `aplicacao/gestao/documentos`

Os casos de uso dos documentos enviados pelo admin. O app só confere o formato e guarda o original; a extração, a máscara e o embedding ficam com o worker, num job `documento` (RF02). O documento é guardado uma vez, pelo hash do conteúdo, e vinculado a vários projetos. `__init__.py` reexporta a API.

| Módulo | Responsabilidade |
| --- | --- |
| `formato.py` | `formato_do_arquivo`: a extensão conferida pela assinatura, o tamanho e o nome do arquivo (RF04, RF15). |
| `regras.py` | As conferências comuns: o documento e o projeto existem, a fila, a descrição sem segredo (RF18) e o job na fila. |
| `envio.py` | `EnviarDocumento` e `EnviarVersao`: guardam o original e enfileiram a indexação (SPEC-016). |
| `edicao.py` | `VincularDocumento`, `DesvincularDocumento`, `EditarDescricao`, `SolicitarRemocaoDocumento` e `ReindexarDocumento`. |
| `leitura.py` | `EstadoDocumento`, `ListarDocumentos`, `AbrirDocumento` e `BaixarOriginal` (RF12, RF18). |
