"""Conversas: o filtro por título e projeto, sem acento e sem caixa (SPEC-030)."""

from rag_fabrica.app.utils import sem_acento
from rag_fabrica.dominio import Conversa


def filtrar_conversas(conversas: list[Conversa], termo: str) -> list[Conversa]:
    """As conversas cujo título ou projeto contém o termo, sem acento e sem caixa."""
    busca = sem_acento(termo.strip())
    return [c for c in conversas if busca in sem_acento(f"{c.titulo} {c.projeto}")]
