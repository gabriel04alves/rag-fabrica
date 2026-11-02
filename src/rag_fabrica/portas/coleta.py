"""Coleta e leitura da camada bruta dos repositórios (ADR-0009)."""

from collections.abc import Sequence
from typing import Protocol, runtime_checkable

from rag_fabrica.dominio import (
    Captura,
    Commit,
    Discussao,
    Discussoes,
    MensagemCommit,
    MetadadosRepositorio,
    Ramo,
    Repositorio,
)


@runtime_checkable
class Coletor(Protocol):
    """Traz um repositório para a camada bruta e lê seus arquivos de texto."""

    def capturar(self, repositorio: Repositorio, atualizar: bool = True) -> Captura:
        """Sem `atualizar`, lê só a camada bruta, sem rede (ADR-0009)."""
        ...


@runtime_checkable
class Historico(Protocol):
    """Commits de um repositório já capturado na camada bruta."""

    def commits(self, repositorio: Repositorio) -> list[Commit]:
        """Commits de todos os ramos, sem repetir, com o autor como id opaco (RNF04)."""
        ...

    def mensagens(self, repositorio: Repositorio) -> list[MensagemCommit]:
        """Mensagens de todos os ramos, sem merges e sem repetir (ADR-0017)."""
        ...

    def ramos(self, repositorio: Repositorio) -> list[Ramo]: ...


@runtime_checkable
class Organizacao(Protocol):
    """Metadados da organização no GitHub, para o inventário (KM B2)."""

    def listar_repositorios(self, org: str) -> list[MetadadosRepositorio]: ...

    def contar_discussoes(self, repositorio: Repositorio, minimo: int) -> Discussoes:
        """Issues e PRs com `minimo` comentários ou mais, contando os de revisão."""
        ...


@runtime_checkable
class Rastreador(Protocol):
    """Issues e PRs de um repositório, a classe A3 (RF15)."""

    def discussoes(self, repositorio: Repositorio, atualizar: bool = True) -> list[Discussao]:
        """Com `atualizar`, consulta a API e grava o bruto em disco; sem, lê só do disco (ADR-0009)."""
        ...


@runtime_checkable
class Identidades(Protocol):
    """Login do GitHub do autor de cada commit, sem e-mail (RF13, RNF04)."""

    def logins(
        self, repositorio: Repositorio, shas: Sequence[str], atualizar: bool = True
    ) -> dict[str, str | None]:
        """Nulo para quem não tem conta ligada. Sem `atualizar`, lê só a camada bruta (ADR-0009)."""
        ...
