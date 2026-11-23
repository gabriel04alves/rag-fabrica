"""O catálogo do índice e a conferência do golden contra ele (RF08, SPEC-057).

O catálogo sai dos chunks que o índice guarda: o validador confere que cada
ativo de referência existe no índice que a rodada vai consultar, sem chamar o
GitHub. O que falta é apontado, não corrigido: o golden é do autor.
"""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field

from rag_fabrica.dominio.avaliacao.golden import (
    AtivoReferencia,
    Esperado,
    PerguntaGolden,
    ShaAmbiguo,
    TipoReferencia,
    resolver_sha,
)
from rag_fabrica.dominio.ingestao.chunk import Chunk
from rag_fabrica.dominio.ingestao.fontes import TipoFonte
from rag_fabrica.dominio.ingestao.inventario import Ramo

# Os tipos que guardam ramo: com `esperado = fora_do_indice`, o deles pode faltar.
_DO_RAMO = frozenset({TipoReferencia.ARQUIVO, TipoReferencia.COMMIT, TipoReferencia.PR})


@dataclass(frozen=True)
class CatalogoRepositorio:
    """O que o índice tem de um repositório, por tipo de ativo."""

    nome: str
    arquivos: Mapping[str, frozenset[str]] = field(default_factory=dict)  # caminho → ramos
    issues: frozenset[int] = frozenset()
    prs: frozenset[int] = frozenset()
    commits: frozenset[str] = frozenset()
    periodos: tuple[tuple[str, str], ...] = ()  # da linha do tempo, `AAAA-MM`
    autoria: frozenset[str] = frozenset()  # diretórios; vazio é o repositório
    mapa: bool = False
    ramos: Mapping[str, bool] = field(default_factory=dict)  # nome → no índice

    @classmethod
    def de_chunks(cls, nome: str, chunks: Iterable[Chunk], ramos: Sequence[Ramo] = ()) -> "CatalogoRepositorio":
        arquivos: dict[str, set[str]] = {}
        issues, prs, commits, periodos, autoria, mapa = set(), set(), set(), set(), set(), False
        for c in chunks:
            match c.tipo_fonte:
                case TipoFonte.CODIGO | TipoFonte.DOC:
                    arquivos.setdefault(c.caminho, set()).update(c.ramos)
                case TipoFonte.ISSUE:
                    issues.add(_numero(c.caminho))
                case TipoFonte.PR:
                    prs.add(_numero(c.caminho))
                case TipoFonte.COMMIT:
                    commits.add(c.caminho.rsplit("/", 1)[-1])
                case TipoFonte.LINHA_DO_TEMPO:
                    _, inicio, fim = c.caminho.split("/")
                    periodos.add((inicio, fim))
                case TipoFonte.AUTORIA:
                    autoria.add(c.caminho.removeprefix("autoria").strip("/"))
                case TipoFonte.MAPA:
                    mapa = True
        return cls(
            nome=nome,
            arquivos={k: frozenset(v) for k, v in arquivos.items()},
            issues=frozenset(issues),
            prs=frozenset(prs),
            commits=frozenset(commits),
            periodos=tuple(sorted(periodos)),
            autoria=frozenset(autoria),
            mapa=mapa,
            ramos={r.nome: r.no_indice for r in ramos},
        )


@dataclass(frozen=True)
class CatalogoIndice:
    repositorios: Mapping[str, CatalogoRepositorio]
    documentos: frozenset[str] = frozenset()  # nomes dos documentos indexados

    def commits(self) -> dict[str, frozenset[str]]:
        """Os SHAs de cada repositório, para resolver o prefixo do golden."""
        return {nome: repo.commits for nome, repo in self.repositorios.items()}


@dataclass(frozen=True)
class Problema:
    """Um ativo ou ramo do golden que o índice não tem; o aviso (não grave) não impede a rodada."""

    pergunta: str
    motivo: str
    grave: bool = True


def conferir_golden(perguntas: Sequence[PerguntaGolden], catalogo: CatalogoIndice) -> list[Problema]:
    """Cada ativo de referência e cada ramo nomeado contra o catálogo do índice."""
    problemas: list[Problema] = []
    for pergunta in perguntas:
        # O ramo só se confere nos repositórios do escopo que estão no índice; a falta deles já é apontada.
        escopo = [catalogo.repositorios[r] for r in pergunta.repositorios if r in catalogo.repositorios]
        if pergunta.ramo and escopo and not any(pergunta.ramo in r.ramos for r in escopo):
            problemas.append(Problema(pergunta.id, f"o ramo {pergunta.ramo} não existe no escopo"))
        for ativo in pergunta.ativos:
            motivo = _faltando(ativo, catalogo)
            if motivo is None:
                continue
            # A pergunta mira o aviso do ramo fora do índice: o que é do ramo pode faltar.
            pode_faltar = pergunta.esperado is Esperado.FORA_DO_INDICE and ativo.tipo in _DO_RAMO
            problema = Problema(pergunta.id, motivo, grave=not pode_faltar)
            if problema not in problemas:
                problemas.append(problema)
    return problemas


def _faltando(ativo: AtivoReferencia, catalogo: CatalogoIndice) -> str | None:
    """Por que o ativo não está no índice; `None` se está."""
    if ativo.tipo is TipoReferencia.DOCUMENTO:
        return None if ativo.nome in catalogo.documentos else f"documento {ativo.nome} fora do índice"
    repo = catalogo.repositorios.get(ativo.repositorio or "")
    if repo is None:
        return f"repositório {ativo.repositorio} fora do índice"
    match ativo.tipo:
        case TipoReferencia.ARQUIVO:
            ok, oque = ativo.caminho in repo.arquivos, f"arquivo {ativo.caminho}"
        case TipoReferencia.MAPA:
            ok, oque = repo.mapa, "mapa"
        case TipoReferencia.ISSUE:
            ok, oque = ativo.numero in repo.issues, f"issue {ativo.numero}"
        case TipoReferencia.PR:
            ok, oque = ativo.numero in repo.prs, f"PR {ativo.numero}"
        case TipoReferencia.COMMIT:
            try:
                resolver_sha(ativo.sha, repo.commits)
                ok, oque = True, ""
            except ShaAmbiguo as erro:
                return f"commit {ativo.sha}: {erro}"
            except LookupError:
                ok, oque = False, f"commit {ativo.sha}"
        case TipoReferencia.LINHA_DO_TEMPO:
            ok = any(inicio <= ativo.fim and ativo.inicio <= fim for inicio, fim in repo.periodos)
            oque = f"linha do tempo de {ativo.inicio} a {ativo.fim}"
        case TipoReferencia.AUTORIA:
            ok = ativo.diretorio in repo.autoria
            oque = f"autoria de {ativo.diretorio}/" if ativo.diretorio else "autoria do repositório"
        case _:  # pragma: no cover - o esquema não deixa outro tipo
            return None
    return None if ok else f"{oque} não está no índice de {repo.nome}"


def _numero(caminho: str) -> int:
    return int(caminho.rsplit("/", 1)[-1])
