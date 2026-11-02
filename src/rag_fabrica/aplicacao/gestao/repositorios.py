"""Gestão dos repositórios pela interface: estado e ações por `jobs` (RF02, KM B2).

Sincronizar, reindexar e remover gravam um job, e o worker executa. Pausar só
muda uma marca no catálogo, porque não toca o índice. Cada repositório tem no
máximo um job ativo, para que remover não corra com uma ingestão.
"""

from typing import Any

from rag_fabrica.aplicacao.acesso import exigir_admin
from rag_fabrica.dominio import (
    EstadoRepositorio,
    Job,
    Repositorio,
    RepositorioOcupado,
    RepositorioPausado,
    StatusJob,
    TipoJob,
    Usuario,
)
from rag_fabrica.portas import CatalogoRepositorios, Fila, Relogio


def conferir_livre(
    catalogo: CatalogoRepositorios, fila: Fila, repositorio: Repositorio, pausa_bloqueia: bool = True
) -> None:
    """Levanta `RepositorioPausado` ou `RepositorioOcupado` se o pedido não pode entrar."""
    if pausa_bloqueia and repositorio in catalogo.pausados():
        raise RepositorioPausado(f"{repositorio.nome_completo} está pausado; retome antes")
    ultimo = fila.ultimos_por_repositorio().get(repositorio.nome_completo)
    if ultimo is not None and ultimo.ativo:
        raise RepositorioOcupado(
            f"{repositorio.nome_completo} já tem o job {ultimo.id} {ultimo.status.value}"
        )


class EstadoDosRepositorios:
    """Todo repositório no índice, pausado ou com job, com o último job de cada um."""

    def __init__(self, catalogo: CatalogoRepositorios, fila: Fila):
        self._catalogo = catalogo
        self._fila = fila

    def __call__(self, usuario: Usuario) -> list[EstadoRepositorio]:
        exigir_admin(usuario)
        indexados = {r.repositorio: r for r in self._catalogo.listar_repositorios()}
        pausados = self._catalogo.pausados()
        ultimos = self._fila.ultimos_por_repositorio()
        conhecidos = set(indexados) | pausados | {Repositorio.de_nome_completo(n) for n in ultimos}
        estados = [
            EstadoRepositorio(r, indexados.get(r), r in pausados, ultimos.get(r.nome_completo))
            for r in sorted(conhecidos, key=lambda r: r.nome_completo)
        ]
        return [e for e in estados if not _removido(e)]


def _removido(estado: EstadoRepositorio) -> bool:
    job = estado.ultimo_job
    return (
        estado.indexado is None
        and not estado.pausado
        and job is not None
        and job.tipo is TipoJob.REMOCAO
        and job.status is StatusJob.CONCLUIDO
    )


class _SolicitarAcao:
    _tipo: TipoJob
    _parametros: dict[str, Any] = {}
    _pausa_bloqueia = True

    def __init__(self, catalogo: CatalogoRepositorios, fila: Fila, relogio: Relogio):
        self._catalogo = catalogo
        self._fila = fila
        self._relogio = relogio

    def __call__(self, usuario: Usuario, repositorio: Repositorio) -> Job:
        exigir_admin(usuario)
        conferir_livre(self._catalogo, self._fila, repositorio, self._pausa_bloqueia)
        return self._fila.enfileirar(
            self._tipo,
            {"repositorio": repositorio.nome_completo} | self._parametros,
            usuario.id,
            self._relogio.agora(),
        )


class SolicitarSincronizacao(_SolicitarAcao):
    """Sincroniza a partir do remoto: só o que mudou vai ao embedding (SPEC-015)."""

    _tipo = TipoJob.INGESTAO
    _parametros = {"reprocessar": False}


class SolicitarReindexacao(_SolicitarAcao):
    """Refaz o índice só a partir da camada bruta, sem rede (ADR-0009)."""

    _tipo = TipoJob.INGESTAO
    _parametros = {"reprocessar": True}


class SolicitarRemocao(_SolicitarAcao):
    """Tira o repositório do índice e dos projetos; a camada bruta fica."""

    _tipo = TipoJob.REMOCAO
    _pausa_bloqueia = False


class PausarRepositorio:
    def __init__(self, catalogo: CatalogoRepositorios):
        self._catalogo = catalogo

    def __call__(self, usuario: Usuario, repositorio: Repositorio, pausado: bool) -> None:
        exigir_admin(usuario)
        self._catalogo.pausar(repositorio, pausado)
