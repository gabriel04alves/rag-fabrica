# `dominio`

Entidades e regras sem dependência de tecnologia. `__init__.py` preserva as reexportações públicas.

| Módulo ou contexto | Responsabilidade |
| --- | --- |
| `taxonomia.py` | As cinco classes de ativo (ADR-0015). |
| `ingestao/` | Do repositório e do documento aos ativos e ao índice. |
| `resposta/` | Da pergunta à resposta e ao registro de cada chamada. |
| `chat/` | Conversa do usuário, histórico e feedback. |
| `gestao/` | Entidades da operação administrativa e do worker. |
| `contas/` | Acesso, papéis e consentimento. |
| `perfil/` | Configuração versionada da resposta. |
| `avaliacao/` | Golden, rodada e métricas da avaliação (SPEC-057). |
