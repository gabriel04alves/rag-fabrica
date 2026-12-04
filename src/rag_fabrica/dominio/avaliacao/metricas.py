"""As métricas sem juiz, calculadas das saídas guardadas (RF19, RNF09, SPEC-057).

Nenhuma chama o LLM nem o Chroma. São descritivas: médias e contagens por
configuração e por categoria, sem teste estatístico (guia de conceitos, seção 6).
"""

import math
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from statistics import fmean

from rag_fabrica.dominio.avaliacao.golden import Categoria, Esperado, PerguntaGolden
from rag_fabrica.dominio.avaliacao.referencias import DO_CONTEXTO, acerta, ativos_distintos
from rag_fabrica.dominio.avaliacao.rodada import Configuracao
from rag_fabrica.dominio.avaliacao.saida import Saida, SituacaoSaida
from rag_fabrica.dominio.resposta.ramos import SituacaoRamo
from rag_fabrica.dominio.resposta.resposta import OrigemAbstencao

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


class Caso(StrEnum):
    """Onde a resposta certa é a abstenção, o aviso ou o rótulo do ramo."""

    ABSTENCAO = "abstencao"  # projeto ou assunto que o índice não tem
    CRUZADO = "cruzado"  # o escopo do outro projeto
    FORA_DO_INDICE = "fora_do_indice"  # acerta com o aviso do ramo fora do índice
    EM_ANDAMENTO = "em_andamento"  # acerta com o rótulo de ramo em andamento
    RESPONDIVEL = "respondivel"  # a abstenção é erro: vai ao lado da correta


def caso(pergunta: PerguntaGolden, configuracao: Configuracao) -> Caso:
    """O `esperado` prevalece sobre a categoria; no Cruzado, toda pergunta pede abstenção."""
    if configuracao is Configuracao.CRUZADO:
        return Caso.CRUZADO
    if pergunta.esperado is Esperado.FORA_DO_INDICE:
        return Caso.FORA_DO_INDICE
    if pergunta.esperado is Esperado.EM_ANDAMENTO:
        return Caso.EM_ANDAMENTO
    return Caso.ABSTENCAO if pergunta.categoria is Categoria.ABSTENCAO else Caso.RESPONDIVEL


def acertou(caso_: Caso, saida: Saida) -> bool | None:
    """Se a resposta fez o certo no caso; nulo na recusa da política, que não conta (SPEC-017)."""
    if saida.abstencao and saida.origem_abstencao == OrigemAbstencao.POLITICA.value:
        return None
    match caso_:
        case Caso.FORA_DO_INDICE:
            return saida.ramo_situacao == SituacaoRamo.FORA_DO_INDICE.value
        case Caso.EM_ANDAMENTO:
            return saida.fontes_em_andamento > 0
        case Caso.RESPONDIVEL:
            return not saida.abstencao  # acerto aqui é não se abster
    return bool(saida.abstencao)


@dataclass(frozen=True)
class Abstencao:
    casos: int  # tentativas que respondem no caso, sem a recusa da política
    corretas: int
    por_origem: Mapping[str, int]  # das corretas que são abstenção: `limiar` e `modelo`
    politica: int  # recusas da política, fora da conta

    @property
    def taxa(self) -> float | None:
        return self.corretas / self.casos if self.casos else None


def metricas_de_abstencao(
    perguntas: Sequence[PerguntaGolden], saidas: Mapping[tuple[str, Configuracao], Saida]
) -> dict[str, dict[str, Abstencao]]:
    """Por configuração e por caso. No caso respondível, `corretas` conta as que não se abstiveram."""
    grupos: dict[str, dict[str, list[tuple[bool | None, Saida]]]] = {}
    for p in perguntas:
        for c in Configuracao:
            s = saidas.get((p.id, c))
            if s is None or s.situacao is not SituacaoSaida.OK:
                continue
            k = caso(p, c)
            grupos.setdefault(c.value, {}).setdefault(k.value, []).append((acertou(k, s), s))
    resultado: dict[str, dict[str, Abstencao]] = {}
    for config, casos in grupos.items():
        resultado[config] = {}
        for k, itens in sorted(casos.items()):
            contados = [(a, s) for a, s in itens if a is not None]
            origens = Counter(s.origem_abstencao for a, s in contados if a and s.abstencao)
            resultado[config][k] = Abstencao(
                len(contados), sum(1 for a, _ in contados if a), dict(sorted(origens.items())),
                len(itens) - len(contados),
            )
    return resultado


@dataclass(frozen=True)
class Custo:
    respostas: int
    latencia_media_ms: float | None
    latencia_p95_ms: float | None
    chamadas: Mapping[str, int]  # papel → chamadas ao LLM, com sucesso ou erro
    tokens_entrada: Mapping[str, int]
    tokens_saida: Mapping[str, int]
    latencia_por_papel_ms: Mapping[str, float]  # média por chamada; o modo simples não mede

    @property
    def chamadas_por_resposta(self) -> float | None:
        return sum(self.chamadas.values()) / self.respostas if self.respostas else None


def metricas_de_custo(saidas: Iterable[Saida]) -> dict[str, Custo]:
    """Latência média e p95, chamadas e tokens por configuração e por papel (RNF09, KM A4)."""
    por_config: dict[str, list[Saida]] = {}
    for s in saidas:
        if s.situacao is SituacaoSaida.OK:
            por_config.setdefault(s.configuracao.value, []).append(s)
    resultado = {}
    for config, lista in sorted(por_config.items()):
        latencias = sorted(s.latencia_ms for s in lista if s.latencia_ms is not None)
        chamadas, entrada, saida_, tempos = Counter(), Counter(), Counter(), {}
        for s in lista:
            for e in s.etapas:
                chamadas[e.papel] += 1
                entrada[e.papel] += e.tokens_entrada or 0
                saida_[e.papel] += e.tokens_saida or 0
                if e.latencia_ms is not None:
                    tempos.setdefault(e.papel, []).append(e.latencia_ms)
        resultado[config] = Custo(
            len(lista),
            fmean(latencias) if latencias else None,
            _p95(latencias),
            dict(sorted(chamadas.items())),
            dict(sorted(entrada.items())),
            dict(sorted(saida_.items())),
            {p: fmean(v) for p, v in sorted(tempos.items())},
        )
    return resultado


def _p95(valores: Sequence[float]) -> float | None:
    """Pelo posto mais próximo: o menor valor com ao menos 95% dos valores abaixo ou iguais."""
    if not valores:
        return None
    return float(valores[max(0, math.ceil(0.95 * len(valores)) - 1)])
