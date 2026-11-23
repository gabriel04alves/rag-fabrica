"""O que sai da resposta antes do juiz da fidelidade, e quanto saiu (SPEC-057, ADR-0026).

Decisão do humano no roadmap de 2026-11-22: saem as frases com `[geral]`, que
por desenho não têm fonte; o bloco mermaid; e as notas fixas que o núcleo
acrescenta (o rótulo de ramo em andamento e os avisos do ramo nomeado), que
não são afirmação do modelo. A correção factual julga a resposta inteira.
"""

import re
from collections.abc import Sequence
from dataclasses import dataclass

from rag_fabrica.dominio.resposta.agentes import MARCA_GERAL
from rag_fabrica.dominio.resposta.diagramas import separar_diagramas

# Uma frase termina em ponto, exclamação ou interrogação seguidos de espaço, ou na quebra de linha.
_FRASES = re.compile(r"(?<=[.!?])\s+|\n+")


@dataclass(frozen=True)
class Tratada:
    texto: str
    frases_gerais: int
    diagramas: int
    notas: int
    removidos: int  # caracteres que saíram
    original: int  # caracteres antes

    @property
    def fracao_removida(self) -> float:
        return self.removidos / self.original if self.original else 0.0


def tratar(texto: str, notas: Sequence[str] = ()) -> Tratada:
    """A resposta sem as notas do núcleo, sem os diagramas e sem as frases com `[geral]`."""
    original = len(texto)
    restante, n_notas = texto, 0
    for nota in notas:
        if nota and nota in restante:
            restante = restante.replace(nota, "", 1)
            n_notas += 1
    segmentos = separar_diagramas(restante)
    diagramas = sum(1 for s in segmentos if s.diagrama)
    restante = "\n".join(s.bruto for s in segmentos if not s.diagrama)
    frases = [f for f in _FRASES.split(restante) if f.strip()]
    gerais = [f for f in frases if MARCA_GERAL in f.lower()]
    final = " ".join(f.strip() for f in frases if f not in gerais).strip()
    return Tratada(final, len(gerais), diagramas, n_notas, original - len(final), original)
