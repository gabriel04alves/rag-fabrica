"""Chunk recuperado com distância e agente que o encontrou."""

from dataclasses import dataclass

from rag_fabrica.dominio.ingestao.chunk import Chunk


@dataclass(frozen=True)
class Trecho:
    """Chunk recuperado, com a distância cosseno à pergunta."""

    chunk: Chunk
    distancia: float
    agente: str = ""  # no modo multiagente, o especialista que o recuperou (SPEC-039)
