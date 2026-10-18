"""Conferência de papel no núcleo (RF11, ADR-0002).

Todo caso de uso de admin chama `exigir_admin` antes de fazer qualquer coisa,
para que esconder a página não seja a única barreira.
"""

from rag_fabrica.dominio import AcessoNegado, Usuario


def exigir_admin(usuario: Usuario) -> None:
    if not usuario.e_admin:
        raise AcessoNegado(f"O usuário {usuario.id!r} não tem papel de admin")
