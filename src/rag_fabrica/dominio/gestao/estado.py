"""Estado de um repositório na gestão (RF02)."""

from dataclasses import dataclass

from rag_fabrica.dominio.gestao.jobs import Job
from rag_fabrica.dominio.ingestao.chunk import RepositorioIndexado
from rag_fabrica.dominio.ingestao.repositorio import Repositorio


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
