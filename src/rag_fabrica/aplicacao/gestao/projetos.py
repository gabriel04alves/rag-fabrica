"""Casos de uso de projetos (RF01, KM B3).

O projeto é a unidade de escopo do chat: agrupa repositórios, e o escopo de uma
conversa são os repositórios ingeridos de um projeto.
"""

from collections.abc import Sequence

from rag_fabrica.aplicacao.acesso import exigir_admin, exigir_permissao
from rag_fabrica.dominio import (
    Projeto,
    Repositorio,
    RepositorioIndexado,
    Usuario,
    Visibilidade,
    normalizar_email,
)
from rag_fabrica.portas import CatalogoProjetos, CatalogoRepositorios, Relogio, Usuarios


class CriarProjeto:
    def __init__(self, catalogo: CatalogoProjetos, relogio: Relogio):
        self._catalogo = catalogo
        self._relogio = relogio

    def __call__(self, usuario: Usuario, nome: str) -> Projeto:
        exigir_admin(usuario)
        nome = nome.strip()
        if not nome:
            raise ValueError("O projeto precisa de um nome")
        return self._catalogo.criar_projeto(nome, self._relogio.agora())


class AssociarRepositorios:
    def __init__(self, catalogo: CatalogoProjetos):
        self._catalogo = catalogo

    def __call__(
        self, usuario: Usuario, projeto_id: int, repositorios: Sequence[Repositorio]
    ) -> None:
        exigir_admin(usuario)
        self._catalogo.associar(projeto_id, repositorios)


class RenomearProjeto:
    def __init__(self, catalogo: CatalogoProjetos):
        self._catalogo = catalogo

    def __call__(self, usuario: Usuario, projeto_id: int, nome: str) -> None:
        exigir_admin(usuario)
        nome = nome.strip()
        if not nome:
            raise ValueError("O projeto precisa de um nome")
        self._catalogo.renomear_projeto(projeto_id, nome)


class RemoverProjeto:
    """Desfaz o projeto e suas associações. Não recebe o índice: as collections
    e o estado de ingestão dos repositórios ficam intactos."""

    def __init__(self, catalogo: CatalogoProjetos):
        self._catalogo = catalogo

    def __call__(self, usuario: Usuario, projeto_id: int) -> None:
        exigir_admin(usuario)
        self._catalogo.remover_projeto(projeto_id)


class DefinirAcessoProjeto:
    """Torna o projeto aberto ou restrito e escolhe quem vê o restrito (ADR-0016).

    Os membros são e-mails de `usuarios`; num projeto aberto, ficam guardados.
    """

    def __init__(self, catalogo: CatalogoProjetos, usuarios: Usuarios):
        self._catalogo = catalogo
        self._usuarios = usuarios

    def __call__(
        self, usuario: Usuario, projeto_id: int, visibilidade: Visibilidade, membros: Sequence[str]
    ) -> None:
        exigir_admin(usuario)
        if not any(p.id == projeto_id for p in self._catalogo.listar_projetos()):
            raise ValueError(f"Projeto {projeto_id} não existe")
        emails = list(dict.fromkeys(normalizar_email(e) for e in membros))
        if fora := [e for e in emails if self._usuarios.obter(e) is None]:
            raise ValueError(f"Não cadastrados em Admin › Usuários: {', '.join(fora)}")
        self._catalogo.definir_acesso(projeto_id, visibilidade, emails)


class ListarProjetos:
    """Os projetos que o usuário vê: os abertos e os restritos dele; o admin vê todos."""

    def __init__(self, catalogo: CatalogoProjetos):
        self._catalogo = catalogo

    def __call__(self, usuario: Usuario) -> list[Projeto]:
        return [p for p in self._catalogo.listar_projetos() if p.permitido(usuario)]


class EscopoDoProjeto:
    """Os repositórios do projeto que já estão no índice: a entrada do `responder`."""

    def __init__(self, catalogo: CatalogoRepositorios):
        self._catalogo = catalogo

    def __call__(self, usuario: Usuario, projeto: Projeto) -> list[RepositorioIndexado]:
        exigir_permissao(projeto, usuario)
        membros = set(projeto.repositorios)
        return [r for r in self._catalogo.listar_repositorios() if r.repositorio in membros]
