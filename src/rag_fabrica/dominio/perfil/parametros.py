"""Parâmetros e política versionados da resposta (RF09, RF10, RNF03)."""

from dataclasses import dataclass
from datetime import datetime

from rag_fabrica.dominio.perfil.modelos import MapaModelos


# Distância cosseno: 0 é idêntico, 2 é oposto.
DISTANCIA_MAXIMA = 2.0


# A política entra em toda chamada que escreve a resposta final (SPEC-017).
POLITICA_MAXIMO = 2000


@dataclass(frozen=True)
class ParametrosPerfil:
    modelo: str  # o nome vem da configuração, nunca do núcleo (ADR-0021)
    temperatura: float
    top_k: int
    limiar: float  # distância máxima de um trecho para entrar no contexto
    # Nulo nas versões anteriores à SPEC-026: vale o modelo do perfil em todos os papéis.
    modelos: MapaModelos | None = None
    # Texto do admin anexado às instruções depois das regras fixas (SPEC-017, RF10); vazio nas
    # versões anteriores.
    politica: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "politica", self.politica.strip())
        if len(self.politica) > POLITICA_MAXIMO:
            raise ValueError(f"A política passa de {POLITICA_MAXIMO} caracteres: {len(self.politica)}")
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
