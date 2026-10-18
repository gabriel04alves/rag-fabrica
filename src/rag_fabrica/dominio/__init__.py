"""Domínio: entidades e taxonomia, sem dependência de tecnologia."""

from rag_fabrica.dominio.modelos import (
    Arquivo,
    Captura,
    Chunk,
    Consulta,
    Fonte,
    Repositorio,
    RepositorioIndexado,
    Resposta,
    Trecho,
)
from rag_fabrica.dominio.taxonomia import ClasseAtivo

__all__ = [
    "Arquivo",
    "Captura",
    "Chunk",
    "ClasseAtivo",
    "Consulta",
    "Fonte",
    "Repositorio",
    "RepositorioIndexado",
    "Resposta",
    "Trecho",
]
