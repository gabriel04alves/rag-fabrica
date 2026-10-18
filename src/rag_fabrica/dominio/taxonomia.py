"""Taxonomia de ativos de conhecimento (ADR-0015).

Este é o único lugar com os nomes das classes. No texto da tese, as classes
aparecem como A1 a A5, na ordem abaixo.
"""

from enum import StrEnum


class ClasseAtivo(StrEnum):
    CODIGO = "codigo"  # classe A1: onde está
    DOCUMENTACAO = "documentacao"  # classe A2: como fazer
    RACIOCINIO = "raciocinio"  # classe A3: por que foi assim
    REUNIOES = "reunioes"  # classe A4: atas e planos
    AUTORIA = "autoria"  # classe A5: quem trabalhou
