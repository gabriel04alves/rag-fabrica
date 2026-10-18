"""Projetos e a fila de trabalho do worker (RF01, RF02)."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Any

from rag_fabrica.dominio.modelos import Repositorio, RepositorioIndexado


@dataclass(frozen=True)
class Projeto:
    """Unidade de escopo: agrupa repositórios, como backend e frontend separados."""

    id: int
    nome: str
    repositorios: list[Repositorio]


class TipoJob(StrEnum):
    INVENTARIO = "inventario"
    INGESTAO = "ingestao"  # sincronizar, ou reindexar com `reprocessar`
    REMOCAO = "remocao"


class StatusJob(StrEnum):
    PENDENTE = "pendente"
    EXECUTANDO = "executando"
    CONCLUIDO = "concluido"
    ERRO = "erro"


@dataclass(frozen=True)
class Job:
    """Pedido da interface que o worker executa. Nunca carrega segredo."""

    id: int
    tipo: TipoJob
    parametros: dict[str, Any]
    status: StatusJob
    solicitado_por: str
    criado_em: datetime
    iniciado_em: datetime | None = None
    concluido_em: datetime | None = None
    resultado: dict[str, Any] | None = field(default=None)
    erro: str | None = None

    @property
    def ativo(self) -> bool:
        """Ainda na fila ou em execução."""
        return self.status in (StatusJob.PENDENTE, StatusJob.EXECUTANDO)


@dataclass(frozen=True)
class EstadoRepositorio:
    """O que a página Admin › Repositórios mostra de um repositório (RF02)."""

    repositorio: Repositorio
    indexado: RepositorioIndexado | None = None  # `None` se ainda não está no índice
    pausado: bool = False
    ultimo_job: Job | None = None

    @property
    def ocupado(self) -> bool:
        return self.ultimo_job is not None and self.ultimo_job.ativo

    @property
    def erro(self) -> str | None:
        """O erro da última execução, sem falha silenciosa (RNF02)."""
        return self.ultimo_job.erro if self.ultimo_job else None


class RepositorioPausado(Exception):
    """O repositório está pausado: o worker não o sincroniza nem reindexa."""


class RepositorioOcupado(Exception):
    """O repositório já tem um job pendente ou em execução."""
