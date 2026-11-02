"""Sincronização por agenda e sob demanda dos repositórios indexados (SPEC-015, RF03).

A interface e o worker só enfileiram: cada repositório vira um job `ingestao`
sem `reprocessar`, e o `Ingerir` embedda só o que mudou. A agenda é uma só, para
todos os repositórios indexados e não pausados. O repositório pausado ou com job
ativo fica de fora, pela agenda e pelo botão (`conferir_livre`).
"""

from dataclasses import dataclass, replace

from rag_fabrica.aplicacao.acesso import exigir_admin
from rag_fabrica.aplicacao.gestao.repositorios import conferir_livre
from rag_fabrica.dominio import (
    INTERVALOS_HORAS,
    SOLICITANTE_AGENDA,
    AgendaSincronizacao,
    Job,
    Repositorio,
    RepositorioOcupado,
    RepositorioPausado,
    TipoJob,
    Usuario,
)
from rag_fabrica.portas import Agenda, CatalogoRepositorios, Fila, Relogio


@dataclass(frozen=True)
class Enfileirados:
    """O que um pedido de sincronização fez: os jobs gravados e o que ficou de fora."""

    jobs: list[Job]
    pulados: list[Repositorio]


def _enfileirar_todos(catalogo: CatalogoRepositorios, fila: Fila, relogio: Relogio, solicitante: str) -> Enfileirados:
    jobs, pulados = [], []
    for indexado in catalogo.listar_repositorios():
        repositorio = indexado.repositorio
        try:
            conferir_livre(catalogo, fila, repositorio)
            jobs.append(
                fila.enfileirar(
                    TipoJob.INGESTAO,
                    {"repositorio": repositorio.nome_completo, "reprocessar": False},
                    solicitante,
                    relogio.agora(),
                )
            )
        except (RepositorioPausado, RepositorioOcupado):  # inclui a fila cheia (SPEC-049)
            pulados.append(repositorio)
    return Enfileirados(jobs, pulados)


class VerAgenda:
    def __init__(self, agenda: Agenda):
        self._agenda = agenda

    def __call__(self, usuario: Usuario) -> AgendaSincronizacao:
        exigir_admin(usuario)
        return self._agenda.obter()


class ConfigurarAgenda:
    """Liga, desliga e escolhe a frequência. O intervalo conta da última execução."""

    def __init__(self, agenda: Agenda, relogio: Relogio):
        self._agenda = agenda
        self._relogio = relogio

    def __call__(self, usuario: Usuario, ativa: bool, intervalo_horas: int) -> AgendaSincronizacao:
        exigir_admin(usuario)
        if intervalo_horas not in INTERVALOS_HORAS:
            raise ValueError(f"Intervalo inválido: {intervalo_horas} h")
        atual = self._agenda.obter()
        agora = self._relogio.agora()
        # Ao ligar, o intervalo conta de agora: a agenda não dispara por uma execução velha.
        ultima = agora if ativa and not atual.ativa else atual.ultima_em
        nova = replace(
            atual,
            ativa=ativa,
            intervalo_horas=intervalo_horas,
            ultima_em=ultima,
            alterada_por=usuario.id,
            alterada_em=agora,
        )
        self._agenda.salvar(nova)
        return nova


class SincronizarAgora:
    """Um job por repositório indexado, na hora (admin)."""

    def __init__(self, catalogo: CatalogoRepositorios, fila: Fila, relogio: Relogio):
        self._catalogo = catalogo
        self._fila = fila
        self._relogio = relogio

    def __call__(self, usuario: Usuario) -> Enfileirados:
        exigir_admin(usuario)
        return _enfileirar_todos(self._catalogo, self._fila, self._relogio, usuario.id)


class AgendarSincronizacao:
    """O worker chama a cada volta do laço: se a agenda venceu, enfileira os jobs."""

    def __init__(self, agenda: Agenda, catalogo: CatalogoRepositorios, fila: Fila, relogio: Relogio):
        self._agenda = agenda
        self._catalogo = catalogo
        self._fila = fila
        self._relogio = relogio

    def __call__(self) -> Enfileirados | None:
        agora = self._relogio.agora()
        if not self._agenda.obter().vencida(agora):
            return None
        enfileirados = _enfileirar_todos(self._catalogo, self._fila, self._relogio, SOLICITANTE_AGENDA)
        # Registra mesmo se todos foram pulados: a próxima execução conta daqui.
        self._agenda.registrar_execucao(agora)
        return enfileirados


class UltimasSincronizacoes:
    """Os jobs de sincronização mais recentes, para a tabela da página (admin)."""

    def __init__(self, fila: Fila):
        self._fila = fila

    def __call__(self, usuario: Usuario, limite: int = 20) -> list[Job]:
        exigir_admin(usuario)
        jobs = self._fila.listar(max(limite * 5, 100))
        sincronizacoes = [
            j for j in jobs if j.tipo is TipoJob.INGESTAO and not j.parametros.get("reprocessar", False)
        ]
        return sincronizacoes[:limite]
