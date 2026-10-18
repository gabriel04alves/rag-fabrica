"""Projetos e a fila de trabalho do worker (RF01, RF02)."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Any

from rag_fabrica.dominio.modelos import Repositorio


@dataclass(frozen=True)
class Projeto:
    """Unidade de escopo: agrupa repositórios, como backend e frontend separados."""

    id: int
    nome: str
    repositorios: list[Repositorio]


class TipoJob(StrEnum):
    INVENTARIO = "inventario"
    INGESTAO = "ingestao"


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
