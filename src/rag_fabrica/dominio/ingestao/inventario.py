"""Inventário da organização: a parte de descoberta do KM B2.

As métricas alimentam o diagnóstico do Cap. 5. Nada aqui guarda e-mail ou nome
de pessoa: o autor de um commit é um id opaco, e os contribuidores entram só
como contagem (RNF04).
"""

from collections import defaultdict
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field, replace
from datetime import datetime
from enum import StrEnum

from rag_fabrica.dominio.ingestao.repositorio import Repositorio


@dataclass(frozen=True)
class MetadadosRepositorio:
    """O que a API do GitHub diz de um repositório da organização."""

    repositorio: Repositorio
    visibilidade: str  # "publico", "privado" ou "interno"
    linguagem: str | None


@dataclass(frozen=True)
class Commit:
    data: datetime
    autor: str  # id opaco, nunca o e-mail


class ClasseRamo(StrEnum):
    """O papel do ramo no projeto, que decide se ele entra no índice (ADR-0027)."""

    PRINCIPAL = "principal"  # o padrão, `main` e `master`: o que o projeto é
    INTEGRACAO = "integracao"  # `dev`, `develop` e `development`
    EM_ANDAMENTO = "em_andamento"  # os demais: implementação que ainda não chegou


NOMES_PRINCIPAIS = ("main", "master")
NOMES_INTEGRACAO = ("dev", "develop", "development")
# Quantos ramos em andamento entram no índice: os de commit mais recente.
LIMITE_EM_ANDAMENTO = 5


@dataclass(frozen=True)
class Ramo:
    nome: str
    ultimo_commit: datetime
    padrao: bool = False
    sha: str | None = None  # ponta do ramo, para reproduzir as contagens (RNF03)
    # Desde a SPEC-043; o ramo ainda sem classe vem do inventário ou de um registro antigo.
    classe: ClasseRamo | None = None
    no_indice: bool = True

    @staticmethod
    def mais_recente(ramos: Iterable["Ramo"]) -> "Ramo | None":
        """O ramo com o commit mais recente: onde o trabalho está acontecendo."""
        return max(ramos, key=lambda r: r.ultimo_commit, default=None)


def _classe(ramo: Ramo) -> ClasseRamo:
    nome = ramo.nome.casefold()
    if ramo.padrao or nome in NOMES_PRINCIPAIS:
        return ClasseRamo.PRINCIPAL
    if nome in NOMES_INTEGRACAO:
        return ClasseRamo.INTEGRACAO
    return ClasseRamo.EM_ANDAMENTO


def _mais_recente_primeiro(ramo: Ramo) -> tuple[float, str]:
    # Empate decidido pelo nome, para que a escolha seja reproduzível.
    return -ramo.ultimo_commit.timestamp(), ramo.nome


def classificar_ramos(ramos: Iterable[Ramo], limite: int = LIMITE_EM_ANDAMENTO) -> list[Ramo]:
    """Os ramos com a classe e se entram no índice, na ordem em que vieram (ADR-0027).

    Principal e integração entram sempre; dos em andamento, só os `limite` de
    commit mais recente.
    """
    ramos = list(ramos)
    em_andamento = sorted((r for r in ramos if _classe(r) is ClasseRamo.EM_ANDAMENTO), key=_mais_recente_primeiro)
    recentes = {r.nome for r in em_andamento[:limite]}
    return [
        replace(r, classe=(classe := _classe(r)), no_indice=classe is not ClasseRamo.EM_ANDAMENTO or r.nome in recentes)
        for r in ramos
    ]


_ORDEM_CITACAO = {ClasseRamo.PRINCIPAL: 0, ClasseRamo.INTEGRACAO: 1, ClasseRamo.EM_ANDAMENTO: 2}


def ramo_citavel(nomes: Iterable[str], ramos: Iterable[Ramo]) -> Ramo:
    """O ramo cujo SHA a citação usa: um onde o arquivo existe (RF12, ADR-0017).

    O padrão, se contém o blob; senão, outro principal, depois a integração e
    depois o em andamento de ponta mais recente (SPEC-043), com empate decidido
    pelo nome para que a escolha seja reproduzível.
    """
    nomes = set(nomes)
    candidatos = [r for r in ramos if r.nome in nomes]
    if not candidatos:
        raise ValueError(f"Nenhum ramo conhecido entre {sorted(nomes)}")
    if padrao := next((r for r in candidatos if r.padrao), None):
        return padrao
    return min(candidatos, key=lambda r: (_ORDEM_CITACAO[r.classe or _classe(r)], *_mais_recente_primeiro(r)))


@dataclass(frozen=True)
class Discussoes:
    """Issues e PRs com comentários suficientes para guardar um porquê."""

    issues: int
    prs: int


@dataclass(frozen=True)
class Atividade:
    commits: int
    contribuidores: int


def semestre(data: datetime) -> str:
    """`AAAA.1` de janeiro a junho, `AAAA.2` de julho a dezembro."""
    return f"{data.year}.{1 if data.month <= 6 else 2}"


def ano(data: datetime) -> str:
    """O ano conta à parte porque os bolsistas do ensino médio seguem o ano letivo."""
    return str(data.year)


def atividade_por_periodo(
    commits: Iterable[Commit], periodo: Callable[[datetime], str]
) -> dict[str, Atividade]:
    total: dict[str, int] = defaultdict(int)
    autores: dict[str, set[str]] = defaultdict(set)
    for commit in commits:
        chave = periodo(commit.data)
        total[chave] += 1
        autores[chave].add(commit.autor)
    return {chave: Atividade(total[chave], len(autores[chave])) for chave in sorted(total)}


@dataclass(frozen=True)
class LinhaInventario:
    repositorio: Repositorio
    visibilidade: str
    linguagem: str | None
    arquivos: int
    linhas_codigo: int
    tem_readme: bool
    tem_docs: bool
    tem_adr: bool
    issues_discutidas: int
    prs_discutidos: int
    primeiro_commit: datetime | None
    ultimo_commit: datetime | None
    semestres: dict[str, Atividade]
    anos: dict[str, Atividade]
    levantado_em: datetime = field(compare=False)
    erro: str | None = None
    # Commits e contribuidores vêm de todos os ramos; arquivos e linhas, do ramo
    # padrão, até a ingestão de todos os ramos (ADR-0017).
    ramos: int = 0
    ramo_padrao: str | None = None
    ramo_mais_recente: str | None = None
    sha: str | None = None  # SHA do ramo padrão medido (RNF03)
    pontas: list[Ramo] = field(default_factory=list)

    @classmethod
    def com_erro(
        cls, metadados: MetadadosRepositorio, erro: str, levantado_em: datetime
    ) -> "LinhaInventario":
        """Repositório que não pôde ser medido: entra na tabela com o motivo (RNF02)."""
        return cls(
            repositorio=metadados.repositorio,
            visibilidade=metadados.visibilidade,
            linguagem=metadados.linguagem,
            arquivos=0,
            linhas_codigo=0,
            tem_readme=False,
            tem_docs=False,
            tem_adr=False,
            issues_discutidas=0,
            prs_discutidos=0,
            primeiro_commit=None,
            ultimo_commit=None,
            semestres={},
            anos={},
            levantado_em=levantado_em,
            erro=erro,
        )
