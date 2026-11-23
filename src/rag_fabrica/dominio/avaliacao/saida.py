"""As saídas guardadas da rodada: uma linha por tentativa de configuração e pergunta (RF19, SPEC-057).

Guardam o que as métricas e o juiz precisam sem chamar o LLM nem o Chroma: a
resposta bruta, os trechos recuperados por agente com o texto, o contexto fixo
(mapa e linha do tempo) separado dos trechos, as notas do núcleo, o plano e as
etapas. O texto dos trechos já vem mascarado da ingestão (RF18), e a autoria
aparece pelo handle (RNF04).
"""

import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass, field
from enum import StrEnum
from typing import Any

from rag_fabrica.dominio.avaliacao.rodada import Configuracao
from rag_fabrica.dominio.ingestao.fontes import TipoFonte
from rag_fabrica.dominio.resposta.consulta import Consulta
from rag_fabrica.dominio.resposta.trecho import Trecho


class SituacaoSaida(StrEnum):
    OK = "ok"
    PENDENTE = "pendente"  # cota ou sobrecarga: refeita na execução seguinte, com os mesmos modelos
    ERRO = "erro"  # outra falha: fica registrada e não é refeita


@dataclass(frozen=True)
class TrechoGuardado:
    repositorio: str | None
    caminho: str
    tipo_fonte: TipoFonte
    classe: str
    linha_inicial: int
    linha_final: int
    texto: str
    distancia: float | None = None  # nula no contexto fixo, que não veio da busca
    agente: str = ""
    ramo: str = ""
    ramos: tuple[str, ...] = ()
    autores: tuple[str, ...] = ()
    documento: str = ""

    @classmethod
    def de_trecho(cls, trecho: Trecho) -> "TrechoGuardado":
        c = trecho.chunk
        return cls(
            repositorio=c.repositorio.nome_completo if c.repositorio else None,
            caminho=c.caminho,
            tipo_fonte=c.tipo_fonte,
            classe=c.classe.value,
            linha_inicial=c.linha_inicial,
            linha_final=c.linha_final,
            texto=c.texto,
            distancia=None if math.isnan(trecho.distancia) else trecho.distancia,
            agente=trecho.agente,
            ramo=c.ramo,
            ramos=c.ramos,
            autores=c.autores,
            documento=c.documento,
        )

    @classmethod
    def de_dict(cls, dados: Mapping[str, Any]) -> "TrechoGuardado":
        campos = dict(dados)
        campos["tipo_fonte"] = TipoFonte(dados["tipo_fonte"])
        campos["ramos"] = tuple(dados.get("ramos", ()))
        campos["autores"] = tuple(dados.get("autores", ()))
        return cls(**campos)


@dataclass(frozen=True)
class EtapaGuardada:
    papel: str
    modelo: str
    situacao: str
    latencia_ms: int | None = None
    tokens_entrada: int | None = None
    tokens_saida: int | None = None


@dataclass(frozen=True)
class Saida:
    pergunta: str  # o id no golden
    configuracao: Configuracao
    tentativa: int
    situacao: SituacaoSaida
    em: str  # ISO 8601
    escopo: tuple[str, ...]
    projeto: str  # cujos documentos entraram no escopo
    erro: str | None = None
    texto: str = ""  # a resposta bruta, com as notas do núcleo, mascarada (RF18)
    abstencao: bool | None = None
    origem_abstencao: str | None = None
    fontes: tuple[str, ...] = ()  # os permalinks citados
    trechos: tuple[TrechoGuardado, ...] = ()  # na ordem do registro: os especialistas na ordem do plano
    contexto: tuple[TrechoGuardado, ...] = ()  # mapa e linha do tempo lidos
    notas: tuple[str, ...] = ()
    plano: Mapping[str, Any] | None = None
    veredito: str | None = None
    modo: str | None = None
    chamadas: int | None = None
    instrucoes_hash: str | None = None
    ramo: str | None = None
    ramo_situacao: str | None = None
    etapas: tuple[EtapaGuardada, ...] = ()
    latencia_ms: int | None = None
    tokens_entrada: int | None = None
    tokens_saida: int | None = None
    consulta_id: int | None = None
    marcas_gerais: int | None = None
    autores_sugeridos: tuple[str, ...] = field(default=())
    fontes_em_andamento: int = 0  # fontes citadas de ramo em andamento: o rótulo do `em_andamento`

    @property
    def chave(self) -> tuple[str, Configuracao]:
        return self.pergunta, self.configuracao

    @classmethod
    def de_consulta(
        cls, base: "Saida", consulta: Consulta, consulta_id: int | None, fontes: Sequence[str]
    ) -> "Saida":
        """A saída de uma tentativa que respondeu, a partir da consulta que o `Responder` registrou."""
        resposta = consulta.resposta
        assert resposta is not None
        return cls(
            **{**_campos_base(base), "situacao": SituacaoSaida.OK},
            texto=resposta.texto,
            abstencao=resposta.abstencao,
            origem_abstencao=resposta.origem_abstencao.value if resposta.origem_abstencao else None,
            fontes=tuple(fontes),
            trechos=tuple(TrechoGuardado.de_trecho(t) for t in consulta.trechos),
            contexto=tuple(TrechoGuardado.de_trecho(t) for t in consulta.contexto),
            notas=tuple(consulta.notas),
            plano=consulta.plano,
            veredito=consulta.veredito,
            modo=consulta.modo,
            chamadas=consulta.chamadas,
            instrucoes_hash=consulta.instrucoes_hash,
            ramo=consulta.ramo,
            ramo_situacao=consulta.ramo_situacao,
            etapas=tuple(
                EtapaGuardada(e.papel.value, e.modelo, e.situacao.value, e.latencia_ms, e.tokens_entrada, e.tokens_saida)
                for e in consulta.etapas
            ),
            latencia_ms=consulta.latencia_ms,
            tokens_entrada=consulta.tokens_entrada,
            tokens_saida=consulta.tokens_saida,
            consulta_id=consulta_id,
            marcas_gerais=consulta.marcas_gerais,
            autores_sugeridos=resposta.autores_sugeridos,
            fontes_em_andamento=sum(1 for f in resposta.fontes if f.em_andamento),
        )

    def como_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def de_dict(cls, dados: Mapping[str, Any]) -> "Saida":
        campos = dict(dados)
        campos["configuracao"] = Configuracao(dados["configuracao"])
        campos["situacao"] = SituacaoSaida(dados["situacao"])
        for nome in ("escopo", "fontes", "notas", "autores_sugeridos"):
            campos[nome] = tuple(dados.get(nome, ()))
        for nome in ("trechos", "contexto"):
            campos[nome] = tuple(TrechoGuardado.de_dict(t) for t in dados.get(nome, ()))
        campos["etapas"] = tuple(EtapaGuardada(**e) for e in dados.get("etapas", ()))
        return cls(**campos)


def ultimas(saidas: Iterable[Saida]) -> dict[tuple[str, Configuracao], Saida]:
    """A última tentativa de cada pergunta em cada configuração."""
    por_chave: dict[tuple[str, Configuracao], Saida] = {}
    for saida in saidas:
        atual = por_chave.get(saida.chave)
        if atual is None or saida.tentativa >= atual.tentativa:
            por_chave[saida.chave] = saida
    return por_chave


def _campos_base(base: "Saida") -> dict[str, Any]:
    nomes = ("pergunta", "configuracao", "tentativa", "em", "escopo", "projeto")
    return {n: getattr(base, n) for n in nomes}
