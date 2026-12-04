"""O que a avaliação lê e grava fora do índice: golden, rodadas e relatórios (SPEC-057)."""

from collections.abc import Sequence
from datetime import datetime
from typing import Any, Protocol, runtime_checkable

from rag_fabrica.dominio.avaliacao import ConsultaDeUso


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

    def julgamentos(self, rodada: str) -> list[dict[str, Any]]:
        """As linhas de `julgamentos.jsonl`, o cache do juiz."""
        ...

    def acrescentar_julgamento(self, rodada: str, julgamento: dict[str, Any]) -> None:
        """Acrescenta um julgamento e o leva ao disco antes de voltar."""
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


@runtime_checkable
class Juiz(Protocol):
    """O juiz do RAGAS, que julga a resposta final como caixa-preta (ADR-0004, ADR-0035).

    A sobrecarga ou a cota do provedor viram `ProvedorIndisponivel`, para o
    julgamento parar e ser retomado. O nome do modelo só existe no adaptador
    e na composição (ADR-0021).
    """

    @property
    def identificador(self) -> str:
        """`provedor:modelo`, comparado com os papéis da rodada."""
        ...

    @property
    def versao(self) -> dict[str, str]:
        """O que fixa o julgamento: a versão do RAGAS, a temperatura e o hash dos prompts."""
        ...

    def fidelidade(self, pergunta: str, resposta: str, contextos: Sequence[str]) -> float | None:
        """A fração das afirmações da resposta apoiadas pelos contextos; nula sem afirmação."""
        ...

    def correcao_factual(self, resposta: str, referencia: str) -> float | None:
        """O F1 das afirmações da resposta contra as da referência."""
        ...


@runtime_checkable
class LeituraUso(Protocol):
    """Uma cópia do banco de uso, só para leitura e sem migrar (SPEC-057)."""

    def consultas(self, desde: datetime, ate: datetime) -> list[ConsultaDeUso]:
        """As consultas do chat em `[desde, ate)`; sem a coluna `origem`, todas contam como chat."""
        ...
