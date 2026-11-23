"""API pública do contexto avaliação (RF08, RF19, SPEC-057)."""

from rag_fabrica.dominio.avaliacao.catalogo import (
    CatalogoIndice,
    CatalogoRepositorio,
    Problema,
    conferir_golden,
)
from rag_fabrica.dominio.avaliacao.golden import (
    AtivoReferencia,
    Categoria,
    Esperado,
    GoldenInvalido,
    PerguntaGolden,
    ShaAmbiguo,
    TipoReferencia,
    ler_golden,
    resolver_sha,
    resolver_shas,
)

__all__ = [
    "CatalogoIndice",
    "CatalogoRepositorio",
    "Problema",
    "conferir_golden",
    "AtivoReferencia",
    "Categoria",
    "Esperado",
    "GoldenInvalido",
    "PerguntaGolden",
    "ShaAmbiguo",
    "TipoReferencia",
    "ler_golden",
    "resolver_sha",
    "resolver_shas",
]
