"""Persistência da agenda de sincronização (SPEC-015, RF03)."""

from datetime import datetime
from typing import Protocol, runtime_checkable

from rag_fabrica.dominio import (
    AgendaSincronizacao,
)


@runtime_checkable
class Agenda(Protocol):
    """A agenda da sincronização, uma linha só (SPEC-015, RF03)."""

    def obter(self) -> AgendaSincronizacao:
        """Desligada, de 24 h, enquanto o admin não configura."""
        ...

    def salvar(self, agenda: AgendaSincronizacao) -> None: ...

    def registrar_execucao(self, quando: datetime) -> None:
        """Marca a última execução, de onde o intervalo conta; não mexe no resto."""
        ...
