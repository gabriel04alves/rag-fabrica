"""Tempo civil e monotônico para os casos de uso."""

from datetime import datetime
from typing import Protocol, runtime_checkable


@runtime_checkable
class Relogio(Protocol):
    def agora(self) -> datetime: ...

    def segundos(self) -> float:
        """Relógio monotônico, para medir latência."""
        ...
