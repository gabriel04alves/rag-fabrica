# `adaptadores/sqlite`

O banco operacional em SQLite, modo WAL (ADR-0008): projetos, repositórios, usuários, conversas, perfis versionados, a fila `jobs`, `consultas` e `consultas_etapas`, documentos e feedback.

- As migrações ficam em `migracoes/`, numeradas (`001_...sql` até `023_agenda_sincronizacao.sql`), e rodam em ordem ao abrir o banco.
- Uma conexão por operação, o que deixa os especialistas em paralelo usarem o mesmo catálogo.
- `perfis` é só INSERT: gatilhos recusam UPDATE e DELETE (RNF03).
