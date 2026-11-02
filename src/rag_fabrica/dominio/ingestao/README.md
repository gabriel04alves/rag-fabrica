# `dominio/ingestao`

Do repositório e do documento aos ativos e ao índice.

| Módulo | Responsabilidade |
| --- | --- |
| `repositorio.py` | Identidade, nome completo e URL de um repositório. |
| `captura.py` | Arquivos, discussões, comentários e commits da camada bruta. |
| `fontes.py` | Tipos de fonte, links permanentes e rótulos das citações (RF12). |
| `ativo.py` | Ativo classificado e mascarado da camada prata (RF15, RF18). |
| `chunk.py` | Chunk, repositório indexado, resultado e estimativa da ingestão. |
| `inventario.py` | Inventário, ramos e classificação dos ramos (RF01, ADR-0027). |
| `autoria.py` | Handles, contribuições e autores por caminho (RF13). |
| `diferenca.py` | Diferença incremental dos chunks do índice (SPEC-015). |
| `documentos.py` | Documentos enviados, partes, formatos e versões (RF04). |
