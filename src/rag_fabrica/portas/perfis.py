"""Persistência das versões imutáveis do perfil (RF09, RNF03)."""

from datetime import datetime
from typing import Protocol, runtime_checkable

from rag_fabrica.dominio import (
    ParametrosPerfil,
    Perfil,
)


@runtime_checkable
class Perfis(Protocol):
    """Versões do perfil, imutáveis (RF09, RNF03)."""

    def ativo(self) -> Perfil | None:
        """A versão mais recente, ou `None` antes da semente."""
        ...

    def obter(self, versao: int) -> Perfil | None:
        """Uma versão fixa, como a da rodada de avaliação (RF19, SPEC-026)."""
        ...

    def criar_versao(self, parametros: ParametrosPerfil, criado_em: datetime) -> Perfil:
        """Grava a versão seguinte; as anteriores nunca mudam."""
        ...

    def listar(self) -> list[Perfil]:
        """Da mais antiga à mais recente."""
        ...
