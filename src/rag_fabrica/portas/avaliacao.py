"""O que a avaliação lê e grava fora do índice: golden, rodadas e relatórios (SPEC-057)."""

from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class ArmazemAvaliacao(Protocol):
    """Os arquivos da avaliação, no repositório (golden) e no volume (rodadas)."""

    def linhas_do_golden(self) -> list[str]:
        """As linhas do golden, como estão no arquivo; `FileNotFoundError` se ele não existe."""
        ...

    def ler_registro(self, rodada: str) -> dict[str, Any] | None:
        """O `registro.json` da rodada; nulo se a rodada ainda não começou."""
        ...

    def gravar_registro(self, rodada: str, registro: dict[str, Any]) -> None:
        """Troca o registro inteiro, de uma vez: uma queda no meio não deixa meio arquivo."""
        ...

    def saidas(self, rodada: str) -> list[dict[str, Any]]:
        """As linhas de `saidas.jsonl`, na ordem em que foram gravadas."""
        ...

    def acrescentar_saida(self, rodada: str, saida: dict[str, Any]) -> None:
        """Acrescenta uma linha e a leva ao disco antes de voltar: a rodada é retomável."""
        ...

    def gravar_relatorio(self, rodada: str, nome: str, texto: str) -> str:
        """Grava `relatorio.md` ou `relatorio.json` na pasta da rodada e devolve onde ficou."""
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
