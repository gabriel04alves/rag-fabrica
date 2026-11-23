"""As instruções de cada papel do modo multiagente, com as regras fixas do RAG (SPEC-039, ADR-0025, ADR-0026)."""

from .compositor import (
    ESTILOS,
    ROTULOS_PARTES,
    instrucoes_compositor,
    instrucoes_sem_evidencia,
    montar_composicao,
    montar_sem_evidencia,
)
from .especialistas import INSTRUCOES_ESPECIALISTA, montar_especialista
from .orquestrador import INSTRUCOES_ORQUESTRADOR, instrucoes_orquestrador, montar_plano
from .verificador import INSTRUCOES_REVALIDACAO, INSTRUCOES_VERIFICADOR, montar_revalidacao, montar_verificacao

__all__ = [
    "ESTILOS",
    "INSTRUCOES_ESPECIALISTA",
    "INSTRUCOES_ORQUESTRADOR",
    "INSTRUCOES_REVALIDACAO",
    "INSTRUCOES_VERIFICADOR",
    "ROTULOS_PARTES",
    "instrucoes_compositor",
    "instrucoes_orquestrador",
    "instrucoes_sem_evidencia",
    "montar_composicao",
    "montar_especialista",
    "montar_plano",
    "montar_revalidacao",
    "montar_sem_evidencia",
    "montar_verificacao",
]
