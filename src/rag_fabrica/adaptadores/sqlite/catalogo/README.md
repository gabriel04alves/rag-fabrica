# `adaptadores/sqlite/catalogo`

Quatro agregados independentes sobre o mesmo `Banco`, cada um atendendo
uma porta estreita. Cada classe mantém o construtor com o caminho do banco.

| Módulo | Responsabilidade |
| --- | --- |
| `repositorios.py` | `RepositoriosSqlite`: índice, ramos, pausa e remoção. |
| `inventario.py` | `InventarioSqlite`: foto da organização e pontas. |
| `projetos.py` | `ProjetosSqlite`: repositórios, acesso e membros do projeto. |
| `consultas.py` | `ConsultasSqlite`: registro em passos e leitura para o painel. |
| `completo.py` | `CatalogoSqlite`: soma das quatro partes, sem mudar a API. |
