"""API pública do contexto avaliação (RF08, RF19, SPEC-057)."""

from rag_fabrica.dominio.avaliacao.catalogo import (
    CatalogoIndice,
    CatalogoRepositorio,
    Problema,
    conferir_golden,
)
from rag_fabrica.dominio.avaliacao.rodada import (
    Configuracao,
    Congelamento,
    DocumentoCongelado,
    RamoCongelado,
    RegistroRodada,
    RepositorioCongelado,
    SituacaoRodada,
    escopos,
    projeto_do_escopo,
)
from rag_fabrica.dominio.avaliacao.saida import (
    EtapaGuardada,
    Saida,
    SituacaoSaida,
    TrechoGuardado,
    ultimas,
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
    "EtapaGuardada",
    "Saida",
    "SituacaoSaida",
    "TrechoGuardado",
    "ultimas",
    "Configuracao",
    "Congelamento",
    "DocumentoCongelado",
    "RamoCongelado",
    "RegistroRodada",
    "RepositorioCongelado",
    "SituacaoRodada",
    "escopos",
    "projeto_do_escopo",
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
