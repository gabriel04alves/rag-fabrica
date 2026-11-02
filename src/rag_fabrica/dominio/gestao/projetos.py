"""Projetos, visibilidade e repositórios expostos por projetos abertos (ADR-0016)."""

from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum

from rag_fabrica.dominio.contas.acesso import Usuario
from rag_fabrica.dominio.ingestao.repositorio import Repositorio


class Visibilidade(StrEnum):
    """Quem vê o projeto (ADR-0016)."""

    ABERTO = "aberto"  # todo usuário ativo
    RESTRITO = "restrito"  # só os membros que o admin ligou a ele


@dataclass(frozen=True)
class Projeto:
    """Unidade de escopo: agrupa repositórios, como backend e frontend separados.

    `membros` são os e-mails ligados pelo admin; só valem no projeto restrito
    e ficam guardados se ele volta a ser aberto.
    """

    id: int
    nome: str
    repositorios: list[Repositorio]
    visibilidade: Visibilidade = Visibilidade.ABERTO
    membros: frozenset[str] = frozenset()

    def permitido(self, usuario: Usuario) -> bool:
        """O admin vê todos; o projeto restrito, só os membros (ADR-0016)."""
        return usuario.e_admin or self.visibilidade is Visibilidade.ABERTO or usuario.id in self.membros


def expostos(projetos: Iterable[Projeto]) -> dict[int, list[Repositorio]]:
    """Repositórios de cada projeto restrito que também estão num projeto aberto.

    A permissão é do projeto: pelo aberto, todo usuário vê o repositório.
    """
    projetos = list(projetos)
    abertos = {r for p in projetos if p.visibilidade is Visibilidade.ABERTO for r in p.repositorios}
    return {
        p.id: comuns
        for p in projetos
        if p.visibilidade is Visibilidade.RESTRITO
        and (comuns := [r for r in p.repositorios if r in abertos])
    }
