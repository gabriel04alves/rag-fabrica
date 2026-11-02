"""Leitura tolerante do JSON e dos nomes de especialistas."""

import json
from typing import Any

from rag_fabrica.dominio.resposta.agentes.papeis import ESPECIALISTAS, PapelAgente


def ler_json(texto: str) -> Any:
    """O JSON do modelo, mesmo dentro de um bloco ```json."""
    texto = texto.strip()
    if texto.startswith("```"):
        texto = texto.split("\n", 1)[-1].rsplit("```", 1)[0]
    return json.loads(texto)


def especialista(nome: Any) -> PapelAgente | None:
    try:
        papel = PapelAgente(str(nome).strip().lower())
    except ValueError:
        return None
    return papel if papel in ESPECIALISTAS else None
