"""O modelo de cada nível de esforço, montado pela composição (SPEC-039, ADR-0025)."""

from collections.abc import Mapping

from rag_fabrica.dominio.agentes import Esforco
from rag_fabrica.portas import ModeloEscolhido


class SeletorModelosFixo:
    """O mapa do `.env`; a SPEC-026 o leva para o perfil, com a cadeia de fallback."""

    def __init__(self, escolhas: Mapping[Esforco, ModeloEscolhido]):
        self._escolhas = dict(escolhas)

    def para(self, esforco: Esforco) -> ModeloEscolhido | None:
        return self._escolhas.get(esforco)
