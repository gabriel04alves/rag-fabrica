"""A cadeia de modelos de cada papel, montada pela composição (SPEC-042, ADR-0028)."""

from collections.abc import Mapping

from rag_fabrica.dominio.agentes import PapelAgente
from rag_fabrica.portas import CadeiaModelos


class SeletorModelosFixo:
    """O mapa do `.env`; a SPEC-026 o leva para o perfil versionado."""

    def __init__(self, cadeias: Mapping[PapelAgente, CadeiaModelos]):
        self._cadeias = dict(cadeias)

    def para(self, papel: PapelAgente) -> CadeiaModelos | None:
        return self._cadeias.get(papel)
