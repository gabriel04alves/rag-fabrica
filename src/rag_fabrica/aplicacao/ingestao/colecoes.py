"""Nome e identificação das collections do índice (ADR-0003, RNF03)."""

import re
from typing import Any

from rag_fabrica.dominio import Repositorio
from rag_fabrica.portas import Embedder


def identificacao(embedder: Embedder) -> dict[str, Any]:
    """O que registra o embedder de um índice: trocar a revisão é trocar de modelo (RNF03)."""
    return {"nome": embedder.nome, "revisao": embedder.revisao, "dimensao": embedder.dimensao}


def nome_colecao(repositorio: Repositorio, embedder: str, chunking: str) -> str:
    """Uma collection por repositório e configuração (ADR-0003).

    Trocar o embedding ou o chunking gera outro nome, e as configurações nunca
    se misturam numa collection.
    """
    slug = re.sub(r"[^a-z0-9]+", "-", f"{repositorio.owner}-{repositorio.nome}".lower())
    return f"repo-{slug.strip('-')}__{embedder}__{chunking}"
