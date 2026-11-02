"""Geração, cadeias de modelos e observação das chamadas (ADR-0025, ADR-0028)."""

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from rag_fabrica.dominio import (
    Geracao,
    ProvedorGeracao,
)
from rag_fabrica.dominio.resposta.depuracao import EventoDepuracao


@runtime_checkable
class Gerador(Protocol):
    def gerar(
        self, instrucoes: str, conteudo: str, modelo: str, temperatura: float, formato_json: bool = False
    ) -> Geracao:
        """Modelo e temperatura vêm do perfil ativo, a cada chamada (RF09, ADR-0021).

        Com `formato_json`, o provedor é pedido a devolver um objeto JSON, como o
        plano e o veredito do modo multiagente (SPEC-039).
        """
        ...


@dataclass(frozen=True)
class ModeloEscolhido:
    """O gerador e o modelo de um nível de esforço (SPEC-039, ADR-0025)."""

    gerador: Gerador
    modelo: str  # o nome que vai ao provedor
    identificador: str  # `provedor:modelo`, para o registro (RNF03)


class ProvedorIndisponivel(RuntimeError):
    """O provedor não respondeu depois das repetições: sobrecarga (5xx), 429 ou cota diária.

    Os adaptadores de geração a levantam; o núcleo então tenta o próximo
    modelo da cadeia do papel (SPEC-042, ADR-0028). A mensagem leva o provedor,
    o status e o modelo, nunca chave nem corpo da resposta (RNF05).
    """


@dataclass(frozen=True)
class CadeiaModelos:
    """Os modelos de um papel, na ordem de tentativa (SPEC-042, ADR-0028)."""

    modelos: tuple[ModeloEscolhido, ...]

    def __post_init__(self):
        if not self.modelos:
            raise ValueError("A cadeia precisa de ao menos um modelo")

    @property
    def principal(self) -> ModeloEscolhido:
        return self.modelos[0]


@runtime_checkable
class ProvedoresGeracao(Protocol):
    """Os provedores de geração que a composição conhece, com a chave já entregue (SPEC-026, ADR-0018)."""

    def disponiveis(self) -> list[ProvedorGeracao]:
        """Cada provedor, com a variável da chave e se ela existe; nunca o valor (RNF05)."""
        ...

    def modelo(self, identificador: str) -> ModeloEscolhido:
        """O gerador e o modelo de `provedor:modelo`.

        Recusa com `ValueError` o provedor desconhecido ou sem chave, dizendo a variável que falta.
        """
        ...


@runtime_checkable
class Observador(Protocol):
    """Quem acompanha os passos de uma pergunta no modo desenvolvedor (SPEC-039).

    É chamado de mais de uma thread: os especialistas rodam em paralelo.
    """

    def __call__(self, evento: EventoDepuracao) -> None: ...
