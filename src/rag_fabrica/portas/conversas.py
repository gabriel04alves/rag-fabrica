"""Persistência das conversas, mensagens e votos (RF06, RF17)."""

from collections.abc import Sequence
from datetime import datetime
from typing import Protocol, runtime_checkable

from rag_fabrica.dominio import (
    Conversa,
    Feedback,
    Mensagem,
    Repositorio,
)


@runtime_checkable
class Conversas(Protocol):
    """Conversas do chat e suas mensagens (RF06). O dono é conferido no núcleo."""

    def criar(
        self,
        usuario: str,
        projeto_id: int,
        projeto: str,
        repositorios: Sequence[Repositorio],
        titulo: str,
        criada_em: datetime,
    ) -> Conversa: ...

    def obter(self, conversa_id: int) -> Conversa | None: ...

    def listar(self, usuario: str) -> list[Conversa]:
        """As do usuário, as mais recentes primeiro."""
        ...

    def acrescentar(self, conversa_id: int, mensagens: Sequence[Mensagem]) -> None: ...

    def mensagens(self, conversa_id: int) -> list[Mensagem]:
        """Na ordem em que foram gravadas."""
        ...


@runtime_checkable
class Feedbacks(Protocol):
    """A tabela `feedback`, um voto por consulta (RF17). O dono é conferido no núcleo."""

    def dono(self, consulta_id: int) -> str | None:
        """O id pseudônimo de quem fez a consulta, ou `None` se ela não existe."""
        ...

    def gravar(self, feedback: Feedback) -> None:
        """Cria o voto da consulta ou troca o que havia."""
        ...

    def retirar(self, consulta_id: int) -> None: ...

    def da_conversa(self, conversa_id: int) -> dict[int, Feedback]:
        """Os votos das consultas da conversa, pelo id da consulta."""
        ...
