"""Ícones por ação e o selo do conhecimento geral (SPEC-030, ADR-0026).

O mesmo ícone para a mesma ação em todas as telas.
"""

import re


# Material Symbols por ação; o mesmo ícone para a mesma ação em todas as telas.
ICONES = {
    "criar": ":material/add:",
    "salvar": ":material/save:",
    "renomear": ":material/edit:",
    "remover": ":material/delete:",
    "sincronizar": ":material/sync:",
    "reindexar": ":material/refresh:",
    "pausar": ":material/pause:",
    "retomar": ":material/play_arrow:",
    "enviar": ":material/upload_file:",
    "baixar": ":material/download:",
    "ingerir": ":material/upload:",
    "vincular": ":material/link:",
    "acesso": ":material/lock:",
    "feito": ":material/check:",
    "na_fila": ":material/schedule:",
    "erro": ":material/error:",
    "vazio": ":material/inbox:",
    "ir": ":material/arrow_forward:",
}


# A marca de conhecimento do modelo vira um selo, diferente das citações, que são
# números com link: não é fonte da Fábrica (ADR-0026, SPEC-039).
SELO_GERAL = ":gray-badge[:material/school: conhecimento geral]"


_MARCA_GERAL = re.compile(r"\[geral\]", re.IGNORECASE)


def com_selos(texto: str) -> str:
    return _MARCA_GERAL.sub(SELO_GERAL, texto)
