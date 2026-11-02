"""Resposta citada, origem da abstenção e resultado da geração (RF12, RF14)."""

from dataclasses import dataclass
from enum import StrEnum

from rag_fabrica.dominio.ingestao.fontes import Fonte


class OrigemAbstencao(StrEnum):
    """De onde veio a abstenção (RF14, revisão da SPEC-007)."""

    LIMIAR = "limiar"  # nenhum trecho abaixo do limiar do perfil; o LLM não foi chamado
    MODELO = "modelo"  # o modelo abriu a resposta com o marcador de falta de evidência
    POLITICA = "politica"  # o modelo recusou a pergunta por um tema que a política proíbe (SPEC-017)


@dataclass(frozen=True)
class Resposta:
    texto: str
    fontes: list[Fonte]
    # Falso quando o modelo não citou nada e as fontes são os trechos consultados.
    fontes_citadas: bool = True
    abstencao: bool = False  # sem evidência que responda (RF14)
    origem_abstencao: OrigemAbstencao | None = None
    autores_sugeridos: tuple[str, ...] = ()  # na abstenção, quem trabalhou na área (RF14)
    consulta_id: int | None = None  # a linha de `consultas`, para o feedback (RF17)


@dataclass(frozen=True)
class Geracao:
    """Texto gerado e tokens gastos, quando o provedor informa (RF16)."""

    texto: str
    tokens_entrada: int | None = None
    tokens_saida: int | None = None
