"""Domínio: entidades e taxonomia, sem dependência de tecnologia."""

from rag_fabrica.dominio.modelos import (
    Arquivo,
    Chunk,
    Consulta,
    Fonte,
    Repositorio,
    Resposta,
    Trecho,
)
from rag_fabrica.dominio.taxonomia import ClasseAtivo

__all__ = [
    "Arquivo",
    "Chunk",
    "ClasseAtivo",
    "Consulta",
    "Fonte",
    "Repositorio",
    "Resposta",
    "Trecho",
]
