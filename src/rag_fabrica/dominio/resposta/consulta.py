"""Registro da pergunta e das etapas da resposta (RF16, RNF03, RNF04)."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Any

from rag_fabrica.dominio.resposta.agentes import Etapa
from rag_fabrica.dominio.resposta.resposta import Resposta
from rag_fabrica.dominio.resposta.trecho import Trecho


class OrigemConsulta(StrEnum):
    """Quem fez a pergunta: o chat ou a rodada de avaliação, que fica fora do painel (SPEC-057)."""

    CHAT = "chat"
    AVALIACAO = "avaliacao"


@dataclass(frozen=True)
class Consulta:
    """Registro de uma pergunta, respondida ou não (RF16, RNF03, RNF04, RNF09)."""

    pergunta: str
    repositorios: list[str]
    trechos: list[Trecho]
    modelo: str
    latencia_ms: int
    criada_em: datetime = field(compare=False)
    usuario: str = ""  # id pseudônimo, nunca o e-mail (RNF04)
    perfil_versao: int | None = None
    embedder: str = ""  # o modelo que gerou o índice consultado
    embedder_revisao: str | None = None  # a revisão fixa dos pesos (SPEC-032)
    embedder_dimensao: int | None = None
    resposta: Resposta | None = None
    tokens_entrada: int | None = None
    tokens_saida: int | None = None
    erro: str | None = None  # a falha também fica registrada (KM B4)
    projeto_id: int | None = None
    projeto: str | None = None  # o nome na hora da consulta: projetos podem ser renomeados
    conversa_id: int | None = None
    pergunta_reescrita: str | None = None  # a pergunta autônoma que foi à busca (RF06)
    # Desde a SPEC-039: o modo que respondeu e o rastro do modo multiagente (RNF03).
    modo: str | None = None  # um `ModoResposta`
    plano: dict[str, Any] | None = None
    veredito: str | None = None  # uma `SituacaoVeredito`
    chamadas: int | None = None
    instrucoes_hash: str | None = None
    marcas_gerais: int | None = None  # marcas [geral] da resposta (ADR-0026)
    # Desde a SPEC-044: o ramo que a pergunta nomeia e onde estava o conteúdo.
    ramo: str | None = None
    ramo_situacao: str | None = None  # uma `SituacaoRamo`
    etapas: list["Etapa"] = field(default_factory=list)
    # Desde a SPEC-057: a origem, o contexto fixo lido (mapa e linha do tempo), fora dos
    # trechos recuperados, e as notas fixas que o núcleo acrescentou ao texto (ramo).
    origem: OrigemConsulta = OrigemConsulta.CHAT
    contexto: list[Trecho] = field(default_factory=list)
    notas: list[str] = field(default_factory=list)
