"""Persistência de usuários e pseudonimização (RF11, RNF04)."""

from datetime import datetime
from typing import Protocol, runtime_checkable

from rag_fabrica.dominio import (
    Papel,
    UsuarioCadastrado,
)


@runtime_checkable
class Usuarios(Protocol):
    """A tabela `usuarios`: e-mail, papel, ativo e consentimento (RF11, RNF04)."""

    def obter(self, email: str) -> UsuarioCadastrado | None: ...

    def listar(self) -> list[UsuarioCadastrado]:
        """Em ordem de e-mail."""
        ...

    def salvar(self, email: str, papel: Papel, ativo: bool, em: datetime) -> UsuarioCadastrado:
        """Cria ou altera; numa conta existente, mantém a criação e o consentimento."""
        ...

    def registrar_consentimento(self, email: str, versao: int, em: datetime) -> None: ...


@runtime_checkable
class Pseudonimizador(Protocol):
    """Id estável e opaco do usuário para o log (RNF04)."""

    def pseudonimo(self, id_usuario: str) -> str: ...
