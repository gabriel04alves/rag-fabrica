"""Usuários e papéis (RF11, ADR-0002).

O papel é conferido no núcleo, em cada caso de uso de admin. A pessoa entra com
a conta Google (SPEC-014), e o id do `Usuario` é o e-mail normalizado; no modo
local, sem login, é o admin local criado na composição.
"""

import re
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

_EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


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


@dataclass(frozen=True)
class Consentimento:
    """Aceite de uma versão do termo (RNF04)."""

    versao: int
    em: datetime


@dataclass(frozen=True)
class UsuarioCadastrado:
    """Uma linha da tabela `usuarios`, editada pelo admin."""

    email: str
    papel: Papel
    ativo: bool
    criado_em: datetime
    consentimento: Consentimento | None = None

    def usuario(self) -> Usuario:
        return Usuario(self.email, self.papel)


def normalizar_email(email: str) -> str:
    return email.strip().lower()


def email_valido(email: str) -> bool:
    return _EMAIL.fullmatch(email) is not None


class AcessoNegado(Exception):
    """O usuário não pode fazer o que pediu: falta o papel ou o acesso."""


class ProjetoNaoPermitido(AcessoNegado):
    """O projeto é restrito, e o usuário não está entre os membros (ADR-0016)."""


class NaoCadastrado(AcessoNegado):
    """O e-mail não está em `usuarios`."""


class UsuarioInativo(AcessoNegado):
    """O admin desativou a conta."""


class EmailNaoVerificado(AcessoNegado):
    """O provedor não confirmou que o e-mail é da pessoa."""


class ConsentimentoPendente(AcessoNegado):
    """A pessoa ainda não aceitou a versão atual do termo."""


class CadastroInvalido(ValueError):
    """Alteração em `usuarios` que o núcleo recusa: e-mail inválido ou sistema sem admin."""
