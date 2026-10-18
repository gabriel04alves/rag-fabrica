"""Usuários e papéis (RF11, ADR-0002).

O papel é conferido no núcleo, em cada caso de uso de admin. Até o login com
Google (SPEC-014), o único usuário é o admin local criado na composição.
"""

from dataclasses import dataclass
from enum import StrEnum


class Papel(StrEnum):
    ADMIN = "admin"
    USUARIO = "usuario"


@dataclass(frozen=True)
class Usuario:
    id: str
    papel: Papel

    @property
    def e_admin(self) -> bool:
        return self.papel is Papel.ADMIN


class AcessoNegado(Exception):
    """O usuário não tem o papel que o caso de uso exige."""
