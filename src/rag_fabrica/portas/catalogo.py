"""Catálogo segregado por agregado e contrato composto (R11, SPEC-034)."""

from collections.abc import Sequence
from datetime import datetime
from typing import Protocol, runtime_checkable

from rag_fabrica.dominio import (
    Consulta,
    ConsultaRegistrada,
    LinhaInventario,
    Projeto,
    Repositorio,
    RepositorioIndexado,
    Visibilidade,
)


@runtime_checkable
class CatalogoRepositorios(Protocol):
    """Repositórios indexados e pausa da ingestão (RF02)."""

    def registrar_repositorio(self, indexado: RepositorioIndexado) -> None: ...

    def listar_repositorios(self) -> list[RepositorioIndexado]: ...

    def pausar(self, repositorio: Repositorio, pausado: bool) -> None: ...

    def pausados(self) -> set[Repositorio]: ...

    def remover_repositorio(self, repositorio: Repositorio) -> str | None:
        """Tira o repositório do índice, dos projetos e da pausa; devolve a collection que havia."""
        ...


@runtime_checkable
class CatalogoInventario(Protocol):
    """Levantamento dos repositórios da organização (RF01)."""

    def salvar_inventario(self, linhas: Sequence[LinhaInventario]) -> None:
        """Substitui o levantamento anterior."""
        ...

    def listar_inventario(self) -> list[LinhaInventario]: ...


@runtime_checkable
class CatalogoProjetos(Protocol):
    """Projetos, repositórios associados e acesso (ADR-0016)."""

    def criar_projeto(self, nome: str, criado_em: datetime) -> Projeto:
        """Levanta `ValueError` se o nome já existe."""
        ...

    def associar(self, projeto_id: int, repositorios: Sequence[Repositorio]) -> None:
        """Substitui os repositórios do projeto."""
        ...

    def renomear_projeto(self, projeto_id: int, nome: str) -> None:
        """Levanta `ValueError` se o nome já existe."""
        ...

    def remover_projeto(self, projeto_id: int) -> None:
        """Desfaz as associações do projeto; repositórios e índice ficam intactos."""
        ...

    def definir_acesso(
        self, projeto_id: int, visibilidade: Visibilidade, membros: Sequence[str]
    ) -> None:
        """Troca a visibilidade e substitui os membros pelos e-mails dados (ADR-0016).

        Levanta `ValueError` se um e-mail não está em `usuarios`.
        """
        ...

    def listar_projetos(self) -> list[Projeto]:
        """Com a visibilidade e os membros de cada projeto."""
        ...


@runtime_checkable
class RegistroConsultas(Protocol):
    """Registro e leitura das consultas para o painel (RF16, RF17)."""

    def registrar_consulta(self, consulta: Consulta) -> int:
        """Grava a consulta e devolve o id da linha, ao qual o feedback se liga (RF17)."""
        ...

    def listar_consultas(self, desde: datetime | None) -> list[ConsultaRegistrada]:
        """Consultas do chat criadas a partir de `desde`, ou todas; só leitura (RF16).

        As da rodada de avaliação ficam de fora (SPEC-057).
        """
        ...


@runtime_checkable
class Catalogo(
    CatalogoRepositorios, CatalogoInventario, CatalogoProjetos, RegistroConsultas, Protocol
):
    """Soma das quatro portas do catálogo, preservada para os adaptadores e fakes."""
