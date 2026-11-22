# `app/app_pages`

Páginas registradas pelo `st.navigation`. Chamam casos de uso; pedidos longos
seguem pela fila do worker (RF02). O `__init__.py` permite conferir os imports.

| Módulo | Responsabilidade |
| --- | --- |
| `chat.py` | Conversas, perguntas, respostas, feedback e rastro do admin |
| `conta.py` | Perfil do usuário e termo de consentimento |
| `documento.py` | Exibição da parte mascarada citada na resposta |
| `compartilhada.py` | Conversa compartilhada por link, só leitura, e a continuação numa conversa própria (RF20) |
| `documentos.py` | Administração dos documentos enviados |
| `modelos.py` | Edição das cadeias de modelos por papel |
| `painel.py` | Painel agregado de uso e feedback |
| `projetos.py` | Administração dos projetos, vínculos e permissões |
| `repositorios.py` | Inventário, estado dos repositórios e progresso da ingestão |
| `resposta.py` | Parâmetros e política versionados da resposta |
| `sincronizacao.py` | Agenda de sincronização e solicitação para todos os repositórios |
| `usuarios.py` | Administração de usuários, papéis e ativação |
