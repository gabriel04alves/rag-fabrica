"""As métricas sem juiz, calculadas das saídas guardadas (RF19, RNF09, SPEC-057).

Nenhuma chama o LLM nem o Chroma. São descritivas: médias e contagens por
configuração e por categoria, sem teste estatístico (guia de conceitos, seção 6).
"""

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from statistics import fmean

from rag_fabrica.dominio.avaliacao.golden import Categoria, PerguntaGolden
from rag_fabrica.dominio.avaliacao.referencias import DO_CONTEXTO, acerta, ativos_distintos
from rag_fabrica.dominio.avaliacao.rodada import Configuracao
from rag_fabrica.dominio.avaliacao.saida import Saida, SituacaoSaida

TOTAL = "total"


@dataclass(frozen=True)
class RecuperacaoDaPergunta:
    pergunta: str
    configuracao: Configuracao
    categoria: Categoria
    referencias: int
    acertos: int
    tamanho: int  # ativos distintos recuperados: o k efetivo do conjunto registrado
    rr: float | None  # 1/posição do primeiro acerto; nulo sem referência com posição

    @property
    def recall(self) -> float:
        return self.acertos / self.referencias


@dataclass(frozen=True)
class Media:
    n: int
    valor: float | None


def recuperacao(pergunta: PerguntaGolden, saida: Saida) -> RecuperacaoDaPergunta | None:
    """Recall e posição de uma resposta; nulo onde a recuperação não se aplica.

    Ficam fora a Base (sem índice), a pergunta sem ativo de referência, a de
    `esperado` (pontuada pelo aviso ou pelo rótulo) e a tentativa sem resposta.
    """
    if (
        not saida.configuracao.com_contexto
        or saida.situacao is not SituacaoSaida.OK
        or not pergunta.ativos
        or pergunta.esperado is not None
    ):
        return None
    recuperados = ativos_distintos(saida.trechos)
    lidos = recuperados + list(saida.contexto)
    acertos = sum(1 for ref in pergunta.ativos if any(acerta(ref, t) for t in lidos))
    com_posicao = [ref for ref in pergunta.ativos if ref.tipo not in DO_CONTEXTO]
    rr = None
    if com_posicao:
        posicao = next(
            (i for i, t in enumerate(recuperados, start=1) if any(acerta(ref, t) for ref in com_posicao)), None
        )
        rr = 1 / posicao if posicao else 0.0
    return RecuperacaoDaPergunta(
        pergunta.id, saida.configuracao, pergunta.categoria, len(pergunta.ativos), acertos, len(recuperados), rr
    )


def por_grupo(
    itens: Iterable, valor: Callable[[object], float | None], categoria: Callable[[object], str]
) -> dict[str, dict[str, Media]]:
    """A média de `valor` por configuração e por categoria, com o total de cada configuração."""
    grupos: dict[str, dict[str, list[float]]] = {}
    for item in itens:
        v = valor(item)
        if v is None:
            continue
        por_categoria = grupos.setdefault(item.configuracao.value, {})
        por_categoria.setdefault(categoria(item), []).append(v)
        por_categoria.setdefault(TOTAL, []).append(v)
    return {
        config: {cat: Media(len(vs), fmean(vs)) for cat, vs in sorted(cats.items())}
        for config, cats in grupos.items()
    }


def metricas_de_recuperacao(
    perguntas: Sequence[PerguntaGolden], saidas: Mapping[tuple[str, Configuracao], Saida]
) -> dict[str, dict[str, dict[str, Media]]]:
    """Recall@k, MRR e tamanho efetivo por configuração e por categoria."""
    itens = [
        r for p in perguntas for c in Configuracao
        if (s := saidas.get((p.id, c))) and (r := recuperacao(p, s))
    ]
    def categoria(r):
        return r.categoria.value
    return {
        "recall": por_grupo(itens, lambda r: r.recall, categoria),
        "mrr": por_grupo(itens, lambda r: r.rr, categoria),
        "tamanho": por_grupo(itens, lambda r: float(r.tamanho), categoria),
    }
