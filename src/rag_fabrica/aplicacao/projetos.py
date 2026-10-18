"""Casos de uso de projetos (RF01, CBB B3).

O projeto é a unidade de escopo do chat: agrupa repositórios, e o escopo de uma
conversa são os repositórios ingeridos de um projeto.
"""

from collections.abc import Sequence

from rag_fabrica.aplicacao.acesso import exigir_admin
from rag_fabrica.dominio import Projeto, Repositorio, RepositorioIndexado, Usuario
from rag_fabrica.portas import Catalogo, Relogio


class CriarProjeto:
    def __init__(self, catalogo: Catalogo, relogio: Relogio):
        self._catalogo = catalogo
        self._relogio = relogio

    def __call__(self, usuario: Usuario, nome: str) -> Projeto:
        exigir_admin(usuario)
        nome = nome.strip()
        if not nome:
            raise ValueError("O projeto precisa de um nome")
        return self._catalogo.criar_projeto(nome, self._relogio.agora())


class AssociarRepositorios:
    def __init__(self, catalogo: Catalogo):
        self._catalogo = catalogo

    def __call__(
        self, usuario: Usuario, projeto_id: int, repositorios: Sequence[Repositorio]
    ) -> None:
        exigir_admin(usuario)
        self._catalogo.associar(projeto_id, repositorios)


class RenomearProjeto:
    def __init__(self, catalogo: Catalogo):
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

    def __init__(self, catalogo: Catalogo):
        self._catalogo = catalogo

    def __call__(self, usuario: Usuario, projeto_id: int) -> None:
        exigir_admin(usuario)
        self._catalogo.remover_projeto(projeto_id)


class ListarProjetos:
    """Todos os projetos. A permissão por projeto chega com a SPEC-022."""

    def __init__(self, catalogo: Catalogo):
        self._catalogo = catalogo

    def __call__(self) -> list[Projeto]:
        return self._catalogo.listar_projetos()


class EscopoDoProjeto:
    """Os repositórios do projeto que já estão no índice: a entrada do `responder`."""

    def __init__(self, catalogo: Catalogo):
        self._catalogo = catalogo

    def __call__(self, projeto: Projeto) -> list[RepositorioIndexado]:
        membros = set(projeto.repositorios)
        return [r for r in self._catalogo.listar_repositorios() if r.repositorio in membros]
