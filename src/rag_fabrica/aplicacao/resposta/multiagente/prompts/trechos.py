"""O rótulo de origem de um trecho nas instruções dos agentes (SPEC-039)."""

from collections.abc import Mapping

from rag_fabrica.dominio import Trecho


def rotulo(trecho: Trecho, ramos_padrao: Mapping[str, str]) -> str:
    chunk = trecho.chunk
    fonte = chunk.fonte(ramos_padrao.get(chunk.origem, ""))
    return f"{chunk.origem} · {fonte.rotulo()} (classe {chunk.classe.value})"
