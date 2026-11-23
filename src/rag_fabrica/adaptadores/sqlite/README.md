# `adaptadores/sqlite`

O banco operacional em SQLite, modo WAL (ADR-0008): projetos, repositórios, usuários, conversas, perfis versionados, a fila `jobs`, `consultas` e `consultas_etapas`, documentos e feedback.

- As migrações ficam em `migracoes/`, numeradas (`001_...sql` até `023_agenda_sincronizacao.sql`), e rodam em ordem ao abrir o banco.
- Uma conexão por operação, o que deixa os especialistas em paralelo usarem o mesmo catálogo.
- `perfis` é só INSERT: gatilhos recusam UPDATE e DELETE (RNF03).

| Módulo | Responsabilidade |
| --- | --- |
| `database.py` | Banco, conexão, WAL, migrações e identificação de repositórios. |
| `mappers.py` | Linhas e JSON de respostas, progresso, atividades e entidades. |
| `catalogo/` | Repositórios, inventário, projetos e consultas, compondo `CatalogoSqlite`. |
| `perfis.py` | Perfis versionados e imutáveis. |
| `agenda.py` | Agenda de sincronização. |
| `usuarios.py` | Usuários e consentimento. |
| `fila.py` | Reserva, limites, progresso e encerramento dos jobs. |
| `conversas.py` | Conversas e mensagens. |
| `feedback.py` | Votos e comentários das consultas. |
| `documentos.py` | Documentos, versões e vínculos. |
| `compartilhamentos.py` | Links de conversa, guardados pelo hash do token (RF20). |
| `uso.py` | `LeituraUsoSqlite`: a cópia do banco do teste, aberta só para leitura (`mode=ro`) e sem migrar, para o relatório de uso; tolera a falta da coluna `origem` (SPEC-057). |

A API de `rag_fabrica.adaptadores.sqlite` reexporta as nove classes anteriores; a `LeituraUsoSqlite` é importada do módulo.
Cada agregado do catálogo usa o mesmo `Banco`; `registrar_consulta` prepara
ativos e fontes e insere consulta e etapas na mesma transação.
