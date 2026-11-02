# `adaptadores/github`

GraphQL com `urllib`, token somente de leitura e erros sem credenciais.
A API raiz reexporta os três adaptadores, o cliente, a URL e o erro.

| Módulo | Responsabilidade |
| --- | --- |
| `client.py` | `ClienteGraphQL`, paginação, URL e `ErroGitHub`. |
| `queries.py` | Textos GraphQL e derivações para sincronização incremental. |
| `mappers.py` | Nós GraphQL em discussões e comentários com handle e datas. |
| `organizacao.py` | `OrganizacaoGitHub`: inventário e contagem de discussões. |
| `rastreador.py` | `RastreadorGitHub`: coleta incremental e JSON bruto. |
| `identidades.py` | `IdentidadesGitHub`: consulta em lotes dos autores dos commits. |
