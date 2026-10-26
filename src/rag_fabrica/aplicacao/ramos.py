"""O ramo nomeado na pergunta no `responder` (SPEC-044).

O reconhecimento fica no núcleo, como o escopo: nenhum agente escolhe o ramo
(ADR-0025). O catálogo é a lista de ramos do escopo na última ingestão.
"""

from collections.abc import Sequence

from rag_fabrica.dominio import RepositorioIndexado
from rag_fabrica.dominio.ramos import RamoReconhecido, reconhecer_ramo


def catalogo_de_ramos(escopo: Sequence[RepositorioIndexado]) -> list[str]:
    """Os nomes dos ramos do escopo, sem repetir, na ordem dos repositórios."""
    return list(dict.fromkeys(ramo.nome for repositorio in escopo for ramo in repositorio.ramos))


def reconhecer(
    pergunta: str, reescrita: str | None, escopo: Sequence[RepositorioIndexado]
) -> RamoReconhecido | None:
    """O ramo da pergunta; sem ele, o da reescrita, que traz o do histórico ("e na dev?")."""
    catalogo = catalogo_de_ramos(escopo)
    na_pergunta = reconhecer_ramo(pergunta, catalogo)
    if na_pergunta and na_pergunta.no_catalogo:
        return na_pergunta
    na_reescrita = reconhecer_ramo(reescrita, catalogo) if reescrita else None
    if na_reescrita and (na_reescrita.no_catalogo or not na_pergunta):
        return na_reescrita
    return na_pergunta
