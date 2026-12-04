"""O que vai ao juiz do RAGAS, a chave do cache e as médias com juiz (SPEC-057, ADR-0035).

O juiz julga a resposta final como caixa-preta: na fidelidade, a resposta
tratada contra os trechos de todos os agentes mais o contexto fixo; na correção
factual, a resposta inteira contra a referência do golden. A abstenção não vai
ao juiz: na correção factual conta 0, e na fidelidade fica de fora.
"""

import hashlib
import json
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass, field
from enum import StrEnum
from statistics import fmean
from typing import Any

from rag_fabrica.dominio.avaliacao.golden import Categoria, PerguntaGolden
from rag_fabrica.dominio.avaliacao.metricas import TOTAL, Media
from rag_fabrica.dominio.avaliacao.rodada import Configuracao
from rag_fabrica.dominio.avaliacao.saida import Saida, SituacaoSaida
from rag_fabrica.dominio.avaliacao.tratamento import Tratada, tratar


class Metrica(StrEnum):
    FIDELIDADE = "fidelidade"
    CORRECAO_FACTUAL = "correcao_factual"


@dataclass(frozen=True)
class ItemJulgamento:
    pergunta: str
    configuracao: Configuracao
    metrica: Metrica
    pergunta_texto: str
    resposta: str  # tratada na fidelidade; inteira na correção factual
    contextos: tuple[str, ...] = ()
    referencia: str = ""
    tratada: Tratada | None = None
    sem_juiz: float | None = None  # o valor decidido sem chamar o juiz (abstenção conta 0)
    dispensado: bool = False  # nada a julgar (resposta vazia depois do tratamento)

    @property
    def chave(self) -> str:
        """A entrada do julgamento: pergunta, resposta e contexto ou referência (o cache soma o juiz)."""
        entrada = [self.metrica.value, self.pergunta, self.resposta, *self.contextos, self.referencia]
        return hashlib.sha256("\n\0\n".join(entrada).encode()).hexdigest()

    @property
    def chamadas_previstas(self) -> int:
        """Chamadas do RAGAS 0.4.3: afirmações e NLI na fidelidade; nos dois sentidos na correção F1."""
        if self.sem_juiz is not None or self.dispensado:
            return 0
        return 2 if self.metrica is Metrica.FIDELIDADE else 4

    @property
    def caracteres(self) -> int:
        return len(self.pergunta_texto) + len(self.resposta) + sum(map(len, self.contextos)) + len(self.referencia)


@dataclass(frozen=True)
class Julgamento:
    """Uma linha de `julgamentos.jsonl`: o cache por entrada e por juiz."""

    chave: str
    pergunta: str
    configuracao: Configuracao
    metrica: Metrica
    valor: float | None
    juiz: str
    versao: Mapping[str, str]
    em: str
    sem_juiz: bool = False
    removido: Mapping[str, Any] | None = None  # o que o tratamento tirou, na fidelidade
    extras: Mapping[str, Any] = field(default_factory=dict)

    @property
    def chave_cache(self) -> tuple[str, str, str]:
        return self.chave, self.juiz, json.dumps(dict(self.versao), sort_keys=True)

    def como_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def de_dict(cls, dados: Mapping[str, Any]) -> "Julgamento":
        campos = dict(dados)
        campos["configuracao"] = Configuracao(dados["configuracao"])
        campos["metrica"] = Metrica(dados["metrica"])
        return cls(**campos)


def itens_a_julgar(
    perguntas: Sequence[PerguntaGolden], saidas: Mapping[tuple[str, Configuracao], Saida]
) -> list[ItemJulgamento]:
    itens = []
    for p in perguntas:
        for c in Configuracao:
            s = saidas.get((p.id, c))
            if s is None or s.situacao is not SituacaoSaida.OK:
                continue
            if c.com_contexto and not s.abstencao:
                itens.append(_fidelidade(p, s))
            if p.respondivel:
                # A correção factual vale nas 45 com referência; a que se absteve conta 0 sem o juiz.
                itens.append(ItemJulgamento(
                    p.id, c, Metrica.CORRECAO_FACTUAL, p.pergunta, s.texto, referencia=p.resposta_referencia,
                    sem_juiz=0.0 if s.abstencao else None,
                ))
    return itens


def _fidelidade(pergunta: PerguntaGolden, saida: Saida) -> ItemJulgamento:
    tratada = tratar(saida.texto, saida.notas)
    contextos = tuple(dict.fromkeys(t.texto for t in (*saida.trechos, *saida.contexto) if t.texto.strip()))
    return ItemJulgamento(
        pergunta.id, saida.configuracao, Metrica.FIDELIDADE, pergunta.pergunta, tratada.texto, contextos,
        tratada=tratada, dispensado=not tratada.texto or not contextos,
    )


def julgamentos_do_juiz(julgamentos: Iterable[Julgamento], juiz: str | None = None) -> dict[str, Julgamento]:
    """Os julgamentos de um juiz e versão, pela chave de entrada; sem `juiz`, os do mais recente."""
    lista = list(julgamentos)
    if not lista:
        return {}
    alvo = next((j for j in reversed(lista) if juiz is None or j.juiz == juiz), None)
    if alvo is None:
        return {}
    _, nome, versao = alvo.chave_cache
    return {j.chave: j for j in lista if j.chave_cache[1:] == (nome, versao)}


def metricas_com_juiz(
    perguntas: Sequence[PerguntaGolden],
    itens: Sequence[ItemJulgamento],
    julgados: Mapping[str, Julgamento],
) -> dict[str, dict[str, dict[str, Media]]]:
    """Fidelidade; correção factual com as abstenções (0) e só nas respondidas; por configuração e categoria."""
    categorias = {p.id: p.categoria.value for p in perguntas}
    grupos: dict[str, dict[str, dict[str, list[float]]]] = {}

    def somar(nome: str, item: ItemJulgamento, valor: float) -> None:
        por_config = grupos.setdefault(nome, {}).setdefault(item.configuracao.value, {})
        for chave in (categorias[item.pergunta], TOTAL):
            por_config.setdefault(chave, []).append(valor)

    for item in itens:
        julgado = julgados.get(item.chave)
        if julgado is None or julgado.valor is None:
            continue
        if item.metrica is Metrica.FIDELIDADE:
            somar("fidelidade", item, julgado.valor)
            continue
        somar("correcao_factual", item, julgado.valor)
        if not julgado.sem_juiz:
            somar("correcao_factual_respondidas", item, julgado.valor)
    return {
        nome: {c: {k: Media(len(v), fmean(v)) for k, v in sorted(cats.items())} for c, cats in configs.items()}
        for nome, configs in grupos.items()
    }


def removido_por_configuracao(julgados: Iterable[Julgamento]) -> dict[str, dict[str, float]]:
    """Quanto o tratamento tirou das respostas julgadas na fidelidade, por configuração."""
    grupos: dict[str, list[Mapping[str, Any]]] = {}
    for j in julgados:
        if j.metrica is Metrica.FIDELIDADE and j.removido:
            grupos.setdefault(j.configuracao.value, []).append(j.removido)
    return {
        c: {
            "respostas": len(v),
            "fracao_media": fmean(r["fracao"] for r in v),
            "frases_gerais": sum(r["frases_gerais"] for r in v),
            "diagramas": sum(r["diagramas"] for r in v),
            "notas": sum(r["notas"] for r in v),
        }
        for c, v in sorted(grupos.items())
    }


def central(perguntas: Sequence[PerguntaGolden]) -> list[str]:
    """As perguntas do resultado central: as de A3 sem `esperado`, pontuadas pelo aviso ou rótulo."""
    return [p.id for p in perguntas if p.categoria is Categoria.A3 and p.esperado is None]
