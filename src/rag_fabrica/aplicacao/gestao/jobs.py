"""Pedidos da interface para o worker (RF02).

A interface não executa trabalho longo: grava um job e mostra o status. Os
parâmetros de um job nunca levam segredo, só nomes (RNF05).
"""

from collections.abc import Sequence

from rag_fabrica.aplicacao.acesso import exigir_admin
from rag_fabrica.aplicacao.gestao.repositorios import conferir_livre
from rag_fabrica.dominio import (
    Job,
    JobEmExecucao,
    Repositorio,
    RepositorioOcupado,
    RepositorioPausado,
    SituacaoDaIngestao,
    StatusJob,
    TipoJob,
    Usuario,
)
from rag_fabrica.portas import CatalogoRepositorios, Fila, Relogio


class SolicitarInventario:
    def __init__(self, fila: Fila, relogio: Relogio, org: str | None):
        self._fila = fila
        self._relogio = relogio
        self._org = org

    def __call__(self, usuario: Usuario) -> Job:
        exigir_admin(usuario)
        if not self._org:
            raise ValueError("A organização do GitHub não está configurada")
        return self._fila.enfileirar(
            TipoJob.INVENTARIO, {"org": self._org}, usuario.id, self._relogio.agora()
        )


class SolicitarIngestao:
    def __init__(self, fila: Fila, relogio: Relogio, catalogo: CatalogoRepositorios):
        self._fila = fila
        self._relogio = relogio
        self._catalogo = catalogo

    def __call__(self, usuario: Usuario, repositorios: Sequence[Repositorio]) -> list[Job]:
        """Um job por repositório, para que a falha de um não esconda os outros.

        Pula o repositório pausado, o que já tem job ativo (SPEC-005) e o que não cabe na fila (SPEC-049); a
        interface compara o número de jobs com o de pedidos.
        """
        exigir_admin(usuario)
        jobs = []
        for r in repositorios:
            try:
                conferir_livre(self._catalogo, self._fila, r)
                jobs.append(
                    self._fila.enfileirar(
                        TipoJob.INGESTAO, {"repositorio": r.nome_completo}, usuario.id, self._relogio.agora()
                    )
                )
            except (RepositorioPausado, RepositorioOcupado):  # inclui a fila cheia (SPEC-049)
                continue
        return jobs


class ListarJobs:
    def __init__(self, fila: Fila):
        self._fila = fila

    def __call__(self, usuario: Usuario, limite: int = 20) -> list[Job]:
        exigir_admin(usuario)
        return self._fila.listar(limite)


FALHAS_NO_PAINEL = 5
JOBS_LIDOS_PELO_PAINEL = 200


class PainelDaIngestao:
    """A situação da fila para o admin: o que espera, o que roda, o que parou e o que falhou (SPEC-049)."""

    def __init__(
        self,
        fila: Fila,
        relogio: Relogio,
        *,
        ingestoes_simultaneas: int,
        fila_maxima: int,
        memoria_maxima_mb: int | None,
    ):
        self._fila = fila
        self._relogio = relogio
        self._simultaneas = ingestoes_simultaneas
        self._fila_maxima = fila_maxima
        self._memoria_maxima_mb = memoria_maxima_mb

    def __call__(self, usuario: Usuario) -> SituacaoDaIngestao:
        exigir_admin(usuario)
        agora = self._relogio.agora()
        contagem = self._fila.contar()
        recentes = self._fila.listar(JOBS_LIDOS_PELO_PAINEL)
        em_execucao = [
            JobEmExecucao(j, agora - (j.iniciado_em or j.criado_em), j.sem_sinal(agora))
            for j in sorted(recentes, key=lambda j: j.id)
            if j.status is StatusJob.EXECUTANDO
        ]
        memorias = [e.job.progresso.memoria_mb for e in em_execucao if e.job.progresso and e.job.progresso.memoria_mb]
        com_cpu = [e.job for e in em_execucao if e.job.progresso and e.job.progresso.cpu_pct is not None]
        cpu = max(com_cpu, key=lambda j: j.progresso_em or j.criado_em).progresso if com_cpu else None
        return SituacaoDaIngestao(
            pendentes=contagem.get(StatusJob.PENDENTE, 0),
            executando=contagem.get(StatusJob.EXECUTANDO, 0),
            simultaneas=self._simultaneas,
            fila_maxima=self._fila_maxima,
            memoria_maxima_mb=self._memoria_maxima_mb,
            memoria_mb=max(memorias) if memorias else None,
            em_execucao=em_execucao,
            falhas=[j for j in recentes if j.status is StatusJob.ERRO][:FALHAS_NO_PAINEL],
            cpu_pct=cpu.cpu_pct if cpu else None,
            threads=cpu.threads if cpu else None,
            nucleos=cpu.nucleos if cpu else None,
        )
