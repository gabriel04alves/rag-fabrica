"""O que a avaliação lê e grava fora do índice: golden, rodadas e relatórios (SPEC-057)."""

from typing import Protocol, runtime_checkable


@runtime_checkable
class ArmazemAvaliacao(Protocol):
    """Os arquivos da avaliação, no repositório (golden) e no volume (rodadas)."""

    def linhas_do_golden(self) -> list[str]:
        """As linhas do golden, como estão no arquivo; `FileNotFoundError` se ele não existe."""
        ...
