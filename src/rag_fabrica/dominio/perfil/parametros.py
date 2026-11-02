"""Perfil versionado: a configuração do `responder` (RF09, RNF03).

Uma versão nunca muda; alterar um parâmetro cria a versão seguinte, e cada
consulta registra a versão que a respondeu. Desde a SPEC-026, a versão também
guarda o mapa de modelos por papel e, desde a SPEC-017, a política de resposta.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime

from rag_fabrica.dominio.resposta.agentes import PapelAgente

# Distância cosseno: 0 é idêntico, 2 é oposto.
DISTANCIA_MAXIMA = 2.0

# A política entra em toda chamada que escreve a resposta final (SPEC-017).
POLITICA_MAXIMO = 2000


def _identificador(item: str) -> str:
    """`provedor:modelo`, com o provedor em minúsculas; o núcleo não conhece os nomes (ADR-0021)."""
    provedor, separador, modelo = item.partition(":")
    if not separador or not provedor.strip() or not modelo.strip():
        raise ValueError(f"Cada modelo da cadeia é provedor:modelo: {item!r}")
    return f"{provedor.strip().lower()}:{modelo.strip()}"


@dataclass(frozen=True)
class MapaModelos:
    """A cadeia `provedor:modelo` de cada papel, na ordem de tentativa (SPEC-026, ADR-0028).

    Os papéis ficam na ordem do fluxo, para que o mesmo mapa compare igual. O
    papel fora do mapa usa o modelo do perfil.
    """

    cadeias: tuple[tuple[PapelAgente, tuple[str, ...]], ...]

    def __post_init__(self) -> None:
        papeis = [papel for papel, _ in self.cadeias]
        if repetidos := {p.value for p in papeis if papeis.count(p) > 1}:
            raise ValueError(f"Papel repetido no mapa de modelos: {', '.join(sorted(repetidos))}")
        normalizadas = []
        for papel, cadeia in self.cadeias:
            if not cadeia:
                raise ValueError(f"A cadeia de {papel.value} precisa de ao menos um modelo")
            modelos = tuple(_identificador(m) for m in cadeia)
            if len(set(modelos)) < len(modelos):
                raise ValueError(f"Modelo repetido na cadeia de {papel.value}")
            normalizadas.append((papel, modelos))
        ordem = list(PapelAgente)
        normalizadas.sort(key=lambda par: ordem.index(par[0]))
        object.__setattr__(self, "cadeias", tuple(normalizadas))

    @classmethod
    def de(cls, cadeias: Mapping[PapelAgente, Sequence[str]]) -> "MapaModelos":
        return cls(tuple((papel, tuple(cadeia)) for papel, cadeia in cadeias.items()))

    @classmethod
    def de_dict(cls, dados: Mapping[str, Sequence[str]]) -> "MapaModelos":
        """O inverso de `como_dict`, como o mapa fica gravado no perfil."""
        cadeias = {}
        for nome, cadeia in dados.items():
            try:
                cadeias[PapelAgente(nome)] = cadeia
            except ValueError:
                raise ValueError(f"O mapa de modelos tem um papel desconhecido: {nome!r}") from None
        return cls.de(cadeias)

    def para(self, papel: PapelAgente) -> tuple[str, ...] | None:
        return dict(self.cadeias).get(papel)

    def como_dict(self) -> dict[str, list[str]]:
        return {papel.value: list(cadeia) for papel, cadeia in self.cadeias}

    def provedores(self) -> set[str]:
        return {m.partition(":")[0] for _, cadeia in self.cadeias for m in cadeia}


@dataclass(frozen=True)
class ProvedorGeracao:
    """Um provedor de geração da composição e se a chave dele existe, nunca o valor (RNF05)."""

    nome: str
    variavel_chave: str | None  # nula quando o provedor não usa chave, como um servidor local
    configurado: bool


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
