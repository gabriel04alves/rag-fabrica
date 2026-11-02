"""Painel de uso: o que o admin vê das consultas registradas (RF16, KM B4)."""

from dataclasses import dataclass, field
from datetime import date, datetime

from rag_fabrica.dominio.chat.feedback import Voto
from rag_fabrica.dominio.resposta.resposta import OrigemAbstencao
from rag_fabrica.dominio.taxonomia import ClasseAtivo


@dataclass(frozen=True)
class ConsultaRegistrada:
    """Uma linha de `consultas` como o painel a lê. Sem o usuário e sem o texto da pergunta:
    o admin não vê o conteúdo do que foi perguntado, nem e-mail ou segredo digitado nele (RNF04, RF18)."""

    criada_em: datetime
    escopo: tuple[str, ...]
    latencia_ms: int
    classes: frozenset[ClasseAtivo] = frozenset()  # classes recuperadas, distintas
    projeto_id: int | None = None
    projeto: str | None = None  # o nome na hora da consulta
    abstencao: bool | None = None  # nula quando houve erro ou na fatia vertical
    origem_abstencao: OrigemAbstencao | None = None
    erro: bool = False
    tokens_entrada: int | None = None
    tokens_saida: int | None = None
    # O feedback da resposta (RF17), sem o texto do comentário nem quem votou.
    voto: Voto | None = None
    comentada: bool = False


@dataclass(frozen=True)
class Painel:
    """Os números e as séries do período, já agregados no núcleo."""

    total: int
    abstencoes: int
    erros: int
    taxa_abstencao: float | None  # sobre as consultas com abstenção conhecida
    mediana_latencia_ms: float | None
    mediana_tokens_entrada: float | None
    mediana_tokens_saida: float | None
    avaliadas: int = 0  # respostas com voto (RF17)
    comentadas: int = 0
    taxa_positiva: float | None = None  # sobre as avaliadas
    por_dia: list[tuple[date, int]] = field(default_factory=list)
    por_projeto: list[tuple[str, int]] = field(default_factory=list)
    por_classe: list[tuple[ClasseAtivo, int]] = field(default_factory=list)
    sem_resposta: list[ConsultaRegistrada] = field(default_factory=list)  # mais recente primeiro
