"""O que a avaliação lê e grava fora do índice: golden, rodadas e relatórios (SPEC-057)."""

from typing import Protocol, runtime_checkable


@runtime_checkable
class ArmazemAvaliacao(Protocol):
    """Os arquivos da avaliação, no repositório (golden) e no volume (rodadas)."""

    def linhas_do_golden(self) -> list[str]:
        """As linhas do golden, como estão no arquivo; `FileNotFoundError` se ele não existe."""
        ...


@runtime_checkable
class Ambiente(Protocol):
    """O que a rodada registra do ambiente para ser reproduzida (RNF03)."""

    def commit(self) -> str:
        """O SHA do commit do código avaliado; `desconhecido` fora de um clone."""
        ...

    def bibliotecas(self) -> dict[str, str]:
        """As versões das bibliotecas que mudam o resultado (índice, embedding, juiz)."""
        ...

    def coleta_discussoes(self, repositorio: str) -> str | None:
        """A data e hora (ISO 8601, UTC) da coleta das issues e dos PRs de `owner/nome`; nula sem coleta."""
        ...
