"""API pública do contexto chat."""

from rag_fabrica.dominio.chat.conversa import (
    TAMANHO_TITULO,
    PapelMensagem,
    Mensagem,
    Conversa,
)
from rag_fabrica.dominio.chat.compartilhamento import (
    Compartilhamento,
    CompartilhamentoInvalido,
    CompartilhamentoRevogado,
    ConversaCompartilhada,
    hash_do_token,
    sem_consulta,
)
from rag_fabrica.dominio.chat.feedback import (
    TAMANHO_COMENTARIO,
    Voto,
    Feedback,
)

__all__ = [
    "Compartilhamento",
    "CompartilhamentoInvalido",
    "CompartilhamentoRevogado",
    "ConversaCompartilhada",
    "hash_do_token",
    "sem_consulta",
    "TAMANHO_TITULO",
    "PapelMensagem",
    "Mensagem",
    "Conversa",
    "TAMANHO_COMENTARIO",
    "Voto",
    "Feedback",
]
