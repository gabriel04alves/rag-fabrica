"""Projetos e a fila de trabalho do worker (RF01, RF02)."""

from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import StrEnum
from typing import Any

from rag_fabrica.dominio.contas.acesso import Usuario
from rag_fabrica.dominio.modelos import Repositorio, RepositorioIndexado


class Visibilidade(StrEnum):
    """Quem vê o projeto (ADR-0016)."""

    ABERTO = "aberto"  # todo usuário ativo
    RESTRITO = "restrito"  # só os membros que o admin ligou a ele


@dataclass(frozen=True)
class Projeto:
    """Unidade de escopo: agrupa repositórios, como backend e frontend separados.

    `membros` são os e-mails ligados pelo admin; só valem no projeto restrito
    e ficam guardados se ele volta a ser aberto.
    """

    id: int
    nome: str
    repositorios: list[Repositorio]
    visibilidade: Visibilidade = Visibilidade.ABERTO
    membros: frozenset[str] = frozenset()

    def permitido(self, usuario: Usuario) -> bool:
        """O admin vê todos; o projeto restrito, só os membros (ADR-0016)."""
        return usuario.e_admin or self.visibilidade is Visibilidade.ABERTO or usuario.id in self.membros


def expostos(projetos: Iterable[Projeto]) -> dict[int, list[Repositorio]]:
    """Repositórios de cada projeto restrito que também estão num projeto aberto.

    A permissão é do projeto: pelo aberto, todo usuário vê o repositório.
    """
    projetos = list(projetos)
    abertos = {r for p in projetos if p.visibilidade is Visibilidade.ABERTO for r in p.repositorios}
    return {
        p.id: comuns
        for p in projetos
        if p.visibilidade is Visibilidade.RESTRITO
        and (comuns := [r for r in p.repositorios if r in abertos])
    }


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


class EtapaIngestao(StrEnum):
    """Etapas da ingestão na ordem em que o worker passa por elas (SPEC-029)."""

    DISCUSSOES = "discussoes"
    RAMOS = "ramos"
    HISTORICO = "historico"
    ATIVOS = "ativos"
    EMBEDDING = "embedding"
    INDICE = "indice"

    @property
    def rotulo(self) -> str:
        return _ROTULOS_ETAPA[self]


_ROTULOS_ETAPA = {
    EtapaIngestao.DISCUSSOES: "issues e PRs",
    EtapaIngestao.RAMOS: "ramos",
    EtapaIngestao.HISTORICO: "commits e autores",
    EtapaIngestao.ATIVOS: "ativos e chunks",
    EtapaIngestao.EMBEDDING: "embedding",
    EtapaIngestao.INDICE: "gravando no índice",
}


@dataclass(frozen=True)
class ProgressoIngestao:
    """Onde a ingestão está. Só etapa e contagens, nunca texto ingerido (RF18)."""

    etapa: EtapaIngestao
    ramos: int | None = None  # conhecido depois da leitura dos ramos
    textos_embeddados: int = 0
    textos_total: int | None = None  # conhecido depois dos chunks
    memoria_mb: int | None = None  # RAM do worker neste instante (SPEC-049)

    @property
    def fracao(self) -> float | None:
        """Textos embeddados sobre o total, ou `None` antes de saber o total."""
        if self.textos_total is None:
            return None
        return self.textos_embeddados / self.textos_total if self.textos_total else 1.0

    @property
    def descricao(self) -> str:
        """Texto curto que a página e a CLI mostram."""
        partes = [self.etapa.rotulo]
        if self.textos_total is not None:
            partes[0] += f" {_milhar(self.textos_embeddados)}/{_milhar(self.textos_total)} textos"
        if self.ramos is not None:
            partes.append(f"{self.ramos} ramos")
        return " · ".join(partes)


def _milhar(n: int) -> str:
    return f"{n:,}".replace(",", ".")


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
    """O pedido não pode entrar: o repositório já tem um job ativo, ou a fila está cheia."""


class FilaCheia(RepositorioOcupado):
    """A fila já tem o máximo de jobs pendentes e em execução (`RAG_FILA_MAXIMA`, SPEC-049)."""


class MemoriaExcedida(RuntimeError):
    """O worker passou do teto de memória e parou o job antes do kernel matá-lo (SPEC-049)."""


# Um job em execução sem progresso há mais que isto é suspeito: o worker pode ter
# morrido por falta de memória. A página avisa; só o reinício do worker o encerra.
SEM_SINAL = timedelta(minutes=5)
