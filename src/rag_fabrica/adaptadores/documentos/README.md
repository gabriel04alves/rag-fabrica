# `adaptadores/documentos`

Documentos enviados pelo admin, com extração somente no worker (RF04).
O pacote reexporta as classes usadas pela composição.

| Módulo | Responsabilidade |
| --- | --- |
| `extrator.py` | `ExtratorDocumentos`: PDF, DOCX e Markdown, com teto para XML. |
| `armazem.py` | `ArmazemEmDisco`: originais e partes na camada bruta pelo hash. |
