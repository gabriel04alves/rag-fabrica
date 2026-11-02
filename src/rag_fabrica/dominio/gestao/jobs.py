"""Pedidos da fila do worker e suas recusas (RF02)."""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import StrEnum
from typing import Any

from rag_fabrica.dominio.gestao.progresso import ProgressoIngestao


class TipoJob(StrEnum):
    INVENTARIO = "inventario"
    INGESTAO = "ingestao"  # sincronizar, ou reindexar com `reprocessar`
    REMOCAO = "remocao"
    DOCUMENTO = "documento"  # extrai e indexa um documento enviado (RF04)
    REMOCAO_DOCUMENTO = "remocao_documento"  # tira o documento do índice, do catálogo e do disco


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
    progresso: ProgressoIngestao | None = None  # o último que o worker gravou (SPEC-029)
    progresso_em: datetime | None = None

    @property
    def ativo(self) -> bool:
        """Ainda na fila ou em execução."""
        return self.status in (StatusJob.PENDENTE, StatusJob.EXECUTANDO)

    def sem_sinal(self, agora: datetime) -> timedelta | None:
        """Há quanto tempo um job em execução não dá sinal, se passou de `SEM_SINAL`."""
        if self.status is not StatusJob.EXECUTANDO:
            return None
        ultimo = self.progresso_em or self.iniciado_em
        if ultimo is None or agora - ultimo < SEM_SINAL:
            return None
        return agora - ultimo


class RepositorioPausado(Exception):
    """O repositório está pausado: o worker não o sincroniza nem reindexa."""


class RepositorioOcupado(Exception):
    """O pedido não pode entrar: o repositório já tem um job ativo, ou a fila está cheia."""


class FilaCheia(RepositorioOcupado):
    """A fila já tem o máximo de jobs pendentes e em execução (`RAG_FILA_MAXIMA`, SPEC-049)."""


class MemoriaExcedida(RuntimeError):
    """O worker passou do teto de memória e parou o job antes do kernel matá-lo (SPEC-049)."""


# Um job em execução sem progresso há mais que isto é suspeito: o worker pode ter
# morrido por falta de memória. A página avisa; só o reinício do worker o encerra.
SEM_SINAL = timedelta(minutes=5)
