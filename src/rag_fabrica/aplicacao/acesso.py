"""Conferência de papel e de permissão no núcleo (RF11, ADR-0002, ADR-0016).

Todo caso de uso de admin chama `exigir_admin` antes de fazer qualquer coisa,
para que esconder a página não seja a única barreira. Do mesmo jeito, todo caso
de uso que abre um projeto para o usuário chama `exigir_permissao`. A conversa e o
voto de uma resposta só são de quem os fez: `conversa_da_pessoa` confere o dono.
"""

from rag_fabrica.dominio import AcessoNegado, Conversa, Projeto, ProjetoNaoPermitido, Usuario
from rag_fabrica.portas import Conversas, Pseudonimizador


def exigir_admin(usuario: Usuario) -> None:
    if not usuario.e_admin:
        raise AcessoNegado(f"O usuário {usuario.id!r} não tem papel de admin")


def exigir_permissao(projeto: Projeto, usuario: Usuario) -> None:
    if not projeto.permitido(usuario):
        raise ProjetoNaoPermitido(f"O projeto {projeto.nome} é restrito e você não está entre os membros")


def conversa_da_pessoa(
    conversas: Conversas, pseudonimizador: Pseudonimizador, usuario: Usuario, conversa_id: int
) -> Conversa:
    conversa = conversas.obter(conversa_id)
    if conversa is None:
        raise ValueError(f"Conversa {conversa_id} não existe")
    if conversa.usuario != pseudonimizador.pseudonimo(usuario.id):
        raise AcessoNegado(f"A conversa {conversa_id} é de outro usuário")
    return conversa
