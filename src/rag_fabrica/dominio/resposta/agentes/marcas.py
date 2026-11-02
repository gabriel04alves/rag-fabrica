"""Marca e contagem das afirmações de conhecimento geral (ADR-0026)."""

import re


# Afirmação que vem do conhecimento do modelo, não do material da Fábrica (ADR-0026).
MARCA_GERAL = "[geral]"


_MARCA_GERAL = re.compile(r"\[geral\]", re.IGNORECASE)


def contar_marcas_gerais(texto: str) -> int:
    return len(_MARCA_GERAL.findall(texto))
