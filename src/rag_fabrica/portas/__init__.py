"""Portas: o que o núcleo espera do mundo externo (ADR-0005).

Cada porta é um `Protocol`; os adaptadores a implementam, e os testes usam
fakes em memória.
"""

from collections.abc import Sequence
from datetime import datetime
from typing import Protocol, runtime_checkable

from rag_fabrica.dominio import (
    Captura,
    Chunk,
    Consulta,
    Repositorio,
    RepositorioIndexado,
    Trecho,
)

Vetor = list[float]


@runtime_checkable
class Coletor(Protocol):
    """Traz um repositório para a camada bruta e lê seus arquivos de texto."""

    def capturar(self, repositorio: Repositorio) -> Captura: ...


@runtime_checkable
class Embedder(Protocol):
    @property
    def nome(self) -> str:
        """Modelo e dimensão, usados no nome da collection."""
        ...

    def embeddar_documentos(self, textos: Sequence[str]) -> list[Vetor]: ...

    def embeddar_consulta(self, texto: str) -> Vetor: ...


@runtime_checkable
class IndiceVetorial(Protocol):
    def substituir(
        self, colecao: str, chunks: Sequence[Chunk], vetores: Sequence[Vetor]
    ) -> None:
        """Recria a collection com estes chunks. Só o worker chama."""
        ...

    def buscar(self, colecao: str, vetor: Vetor, k: int) -> list[Trecho]:
        """Os k trechos mais próximos, em ordem crescente de distância cosseno."""
        ...


@runtime_checkable
class Gerador(Protocol):
    @property
    def modelo(self) -> str: ...

    def gerar(self, instrucoes: str, conteudo: str) -> str: ...


@runtime_checkable
class Catalogo(Protocol):
    def registrar_repositorio(self, indexado: RepositorioIndexado) -> None: ...

    def listar_repositorios(self) -> list[RepositorioIndexado]: ...

    def registrar_consulta(self, consulta: Consulta) -> None: ...


@runtime_checkable
class Relogio(Protocol):
    def agora(self) -> datetime: ...

    def segundos(self) -> float:
        """Relógio monotônico, para medir latência."""
        ...


__all__ = [
    "Catalogo",
    "Coletor",
    "Embedder",
    "Gerador",
    "IndiceVetorial",
    "Relogio",
    "Vetor",
]
