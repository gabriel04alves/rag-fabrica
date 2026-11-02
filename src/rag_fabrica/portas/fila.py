"""Fila de jobs e progresso do worker (RF02, RNF02)."""

from datetime import datetime
from typing import Any, Protocol, runtime_checkable

from rag_fabrica.dominio import (
    Job,
    ProgressoIngestao,
    TipoJob,
    StatusJob,
)


@runtime_checkable
class Fila(Protocol):
    """A tabela `jobs` (RF02, RNF02)."""

    def enfileirar(
        self, tipo: TipoJob, parametros: dict[str, Any], solicitado_por: str, criado_em: datetime
    ) -> Job: ...

    def proximo(self, iniciado_em: datetime) -> Job | None:
        """Reserva o job pendente mais antigo, ou `None` se a fila está vazia ou o limite de execuções simultâneas foi atingido."""
        ...

    def concluir(self, job_id: int, resultado: dict[str, Any], concluido_em: datetime) -> None: ...

    def falhar(self, job_id: int, erro: str, concluido_em: datetime) -> None: ...

    def registrar_progresso(self, job_id: int, progresso: ProgressoIngestao, em: datetime) -> None:
        """Grava o último progresso de um job em execução; num job encerrado, não faz nada.

        Só o worker chama (SPEC-029). Encerrar o job não apaga o progresso.
        """
        ...

    def interromper_executando(self, concluido_em: datetime) -> int:
        """Marca como erro os jobs que ficaram em execução; devolve quantos."""
        ...

    def contar(self) -> dict[StatusJob, int]:
        """Quantos jobs estão pendentes e quantos em execução; o status sem job não aparece."""
        ...

    def obter(self, job_id: int) -> Job: ...

    def listar(self, limite: int) -> list[Job]:
        """Os mais recentes primeiro."""
        ...

    def ultimos_por_repositorio(self) -> dict[str, Job]:
        """O job mais recente de cada repositório, pelo nome completo."""
        ...

    def ultimos_por_documento(self) -> dict[int, Job]:
        """O job mais recente de cada documento, pelo id."""
        ...
