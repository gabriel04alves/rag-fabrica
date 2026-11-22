# `aplicacao/chat`

A conversa do usuário, com dono e permissão conferidos a cada chamada.

| Módulo | Responsabilidade |
| --- | --- |
| `conversas.py` | `IniciarConversa`, `ListarConversas`, `AbrirConversa` e `Perguntar` (RF06). |
| `feedback.py` | `AvaliarResposta` e `FeedbackDaConversa` (RF17). |
| `compartilhamento.py` | `CompartilharConversa`, `RevogarCompartilhamento`, `CompartilhamentoDaConversa`, `AbrirCompartilhada` e `ContinuarCompartilhada` (RF20). |
