"""Perfil versionado: a configuração do `responder` (RF09, RNF03).

Uma versão nunca muda; alterar um parâmetro cria a versão seguinte, e cada
consulta registra a versão que a respondeu.
"""

from dataclasses import dataclass
from datetime import datetime

# Distância cosseno: 0 é idêntico, 2 é oposto.
DISTANCIA_MAXIMA = 2.0


@dataclass(frozen=True)
class ParametrosPerfil:
    modelo: str  # o nome vem da configuração, nunca do núcleo (ADR-0021)
    temperatura: float
    top_k: int
    limiar: float  # distância máxima de um trecho para entrar no contexto

    def __post_init__(self) -> None:
        if not self.modelo.strip():
            raise ValueError("O perfil precisa de um modelo gerador")
        if not 0.0 <= self.temperatura <= 2.0:
            raise ValueError(f"Temperatura fora de 0 a 2: {self.temperatura}")
        if self.top_k < 1:
            raise ValueError(f"O top-k precisa ser ao menos 1: {self.top_k}")
        if not 0.0 <= self.limiar <= DISTANCIA_MAXIMA:
            raise ValueError(f"Limiar fora de 0 a {DISTANCIA_MAXIMA}: {self.limiar}")


@dataclass(frozen=True)
class Perfil:
    versao: int
    parametros: ParametrosPerfil
    criado_em: datetime

    def __post_init__(self) -> None:
        if self.versao < 1:
            raise ValueError(f"A versão do perfil começa em 1: {self.versao}")
