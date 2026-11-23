"""A rodada de avaliação: configurações, congelamento do índice e registro (RF19, RNF03, SPEC-057).

Uma rodada só, sem repetições. O congelamento é conferido, não imposto: a
rodada grava no início e confere no fim os SHAs, os documentos e a versão do
perfil, e uma divergência a marca como inválida.
"""

from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, field, replace
from enum import StrEnum
from typing import Any

from rag_fabrica.dominio.avaliacao.golden import PerguntaGolden
from rag_fabrica.dominio.resposta.agentes import Variante


class Configuracao(StrEnum):
    """As quatro configurações; o papel de cada uma no texto está no guia de conceitos (seção 6.1)."""

    BASE = "base"  # piso de referência, sem índice
    AGENTICO = "agentico"  # o artefato avaliado
    SEM_A3 = "sem-a3"  # ablação da classe Decisão e do seu caminho
    CRUZADO = "cruzado"  # controle negativo: o escopo do outro projeto

    @property
    def variante(self) -> Variante:
        return {Configuracao.BASE: Variante.SEM_INDICE, Configuracao.SEM_A3: Variante.SEM_RACIOCINIO}.get(
            self, Variante.COMPLETA
        )

    @property
    def com_contexto(self) -> bool:
        """Consulta o índice: entra na fidelidade."""
        return self is not Configuracao.BASE


class SituacaoRodada(StrEnum):
    EM_ANDAMENTO = "em_andamento"
    CONCLUIDA = "concluida"
    INVALIDA = "invalida"  # o índice, os documentos ou o perfil mudaram durante a rodada


def escopos(perguntas: Sequence[PerguntaGolden]) -> dict[str, dict[Configuracao, tuple[str, ...]]]:
    """Os repositórios de cada pergunta em cada configuração.

    No Cruzado, a pergunta vai ao escopo do outro projeto do golden, que precisa
    ter exatamente dois projetos.
    """
    por_projeto: dict[str, list[str]] = {}
    for p in perguntas:
        lista = por_projeto.setdefault(p.projeto, [])
        lista.extend(r for r in p.repositorios if r not in lista)
    if len(por_projeto) != 2:
        raise ValueError(f"O Cruzado precisa de dois projetos no golden; há {len(por_projeto)}")
    outro = dict(zip(por_projeto, reversed(list(por_projeto)), strict=True))
    return {
        p.id: {c: tuple(por_projeto[outro[p.projeto]]) if c is Configuracao.CRUZADO else p.repositorios
               for c in Configuracao}
        for p in perguntas
    }


def projeto_do_escopo(pergunta: PerguntaGolden, configuracao: Configuracao, projetos: Sequence[str]) -> str:
    """O projeto cujos documentos entram no escopo: no Cruzado, o outro."""
    if configuracao is not Configuracao.CRUZADO:
        return pergunta.projeto
    return next(p for p in projetos if p != pergunta.projeto)


@dataclass(frozen=True)
class RamoCongelado:
    nome: str
    sha: str | None
    classe: str | None  # principal, integração ou em andamento (ADR-0027)
    no_indice: bool


@dataclass(frozen=True)
class RepositorioCongelado:
    nome: str
    sha: str
    colecao: str
    ramos: tuple[RamoCongelado, ...] = ()


@dataclass(frozen=True)
class DocumentoCongelado:
    id: int
    versao: int
    hash: str


@dataclass(frozen=True)
class Congelamento:
    """A fotografia do que a rodada consulta: repositórios, documentos e versão do perfil."""

    repositorios: tuple[RepositorioCongelado, ...]
    documentos: tuple[DocumentoCongelado, ...]
    perfil_versao: int

    def divergencias(self, fim: "Congelamento") -> list[str]:
        """O que mudou entre o início e o fim da rodada."""
        mudancas = []
        if self.perfil_versao != fim.perfil_versao:
            mudancas.append(f"perfil: versão {self.perfil_versao} → {fim.perfil_versao}")
        antes = {r.nome: r for r in self.repositorios}
        depois = {r.nome: r for r in fim.repositorios}
        for nome in sorted(antes.keys() | depois.keys()):
            a, d = antes.get(nome), depois.get(nome)
            if a is None or d is None:
                mudancas.append(f"{nome}: {'entrou no' if a is None else 'saiu do'} índice")
            elif (a.sha, a.colecao, a.ramos) != (d.sha, d.colecao, d.ramos):
                mudancas.append(f"{nome}: SHA {a.sha[:12]} → {d.sha[:12]}" if a.sha != d.sha else f"{nome}: ramos ou collection")
        if set(self.documentos) != set(fim.documentos):
            mudancas.append("documentos: id, versão ou hash")
        return mudancas

    @classmethod
    def de_dict(cls, dados: Mapping[str, Any]) -> "Congelamento":
        return cls(
            repositorios=tuple(
                RepositorioCongelado(
                    r["nome"], r["sha"], r["colecao"], tuple(RamoCongelado(**x) for x in r.get("ramos", ()))
                )
                for r in dados["repositorios"]
            ),
            documentos=tuple(DocumentoCongelado(**d) for d in dados["documentos"]),
            perfil_versao=dados["perfil_versao"],
        )


@dataclass(frozen=True)
class RegistroRodada:
    """Tudo o que reproduz a rodada (RNF03); vai para `registro.json`."""

    rodada: str
    iniciada_em: str  # ISO 8601
    codigo_sha: str  # o commit do código avaliado
    perfil_versao: int
    limiar: float
    top_k: int
    temperatura: float
    modelos: Mapping[str, list[str]]  # papel → cadeia; a rodada usa só o primeiro de cada (sem fallback)
    instrucoes: Mapping[str, str]  # configuração → hash das instruções
    bibliotecas: Mapping[str, str]
    hnsw: Mapping[str, Any]  # collection → parâmetros do índice
    embedder: Mapping[str, Any]
    coleta_discussoes: Mapping[str, str | None]  # repositório → data de coleta das issues e dos PRs
    escopos: Mapping[str, Mapping[str, list[str]]]  # pergunta → configuração → repositórios
    congelamento: Congelamento
    politica: str | None = None  # o texto, quando não é vazio
    situacao: SituacaoRodada = SituacaoRodada.EM_ANDAMENTO
    concluida_em: str | None = None
    congelamento_fim: Congelamento | None = None
    divergencias: tuple[str, ...] = field(default=())

    def conferir(self, fim: Congelamento, em: str) -> "RegistroRodada":
        """Fecha a rodada: concluída se nada mudou; inválida, com as divergências, senão."""
        mudancas = tuple(self.congelamento.divergencias(fim))
        situacao = SituacaoRodada.INVALIDA if mudancas else SituacaoRodada.CONCLUIDA
        return replace(self, situacao=situacao, concluida_em=em, congelamento_fim=fim, divergencias=mudancas)

    def como_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def de_dict(cls, dados: Mapping[str, Any]) -> "RegistroRodada":
        campos = dict(dados)
        campos["congelamento"] = Congelamento.de_dict(dados["congelamento"])
        if dados.get("congelamento_fim"):
            campos["congelamento_fim"] = Congelamento.de_dict(dados["congelamento_fim"])
        campos["situacao"] = SituacaoRodada(dados.get("situacao", SituacaoRodada.EM_ANDAMENTO))
        campos["divergencias"] = tuple(dados.get("divergencias", ()))
        return cls(**campos)
