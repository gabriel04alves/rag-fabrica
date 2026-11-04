"""Situação agregada da ingestão para o painel (SPEC-049)."""

from dataclasses import dataclass
from datetime import timedelta

from rag_fabrica.dominio.gestao.jobs import Job


@dataclass(frozen=True)
class JobEmExecucao:
    """Um job que o worker está executando, com há quanto tempo e se parou de dar sinal."""

    job: Job
    decorrido: timedelta
    sem_sinal: timedelta | None


@dataclass(frozen=True)
class SituacaoDaIngestao:
    """O que o painel de ingestão mostra de uma vez (SPEC-049)."""

    pendentes: int
    executando: int
    simultaneas: int  # o limite de jobs em execução
    fila_maxima: int
    memoria_maxima_mb: int | None
    memoria_mb: int | None  # a última RAM que o worker gravou, se há job em execução
    em_execucao: list[JobEmExecucao]
    falhas: list[Job]  # as mais recentes primeiro, com a mensagem inteira
    # A CPU do job com progresso mais recente, contra as threads e os núcleos (SPEC-054).
    cpu_pct: int | None = None
    threads: int | None = None
    nucleos: int | None = None
