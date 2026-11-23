"""Papéis, especialidades e esforço do modo multiagente (ADR-0025)."""

from enum import StrEnum

from rag_fabrica.dominio.ingestao.fontes import TipoFonte


class PapelAgente(StrEnum):
    REESCRITA = "reescrita"
    RESPOSTA = "resposta"  # a chamada única do modo simples
    ORQUESTRADOR = "orquestrador"
    CODIGO = "codigo"  # A1, com o mapa
    DOCUMENTACAO = "documentacao"  # A2 e os documentos enviados (A2/A4)
    PORQUE = "porque"  # A3, com a linha do tempo
    AUTORIA = "autoria"  # A5
    COMPOSITOR = "compositor"
    VERIFICADOR = "verificador"
    REVALIDACAO = "revalidacao"  # o especialista que o verificador aciona, uma vez


ESPECIALISTAS = (PapelAgente.CODIGO, PapelAgente.DOCUMENTACAO, PapelAgente.PORQUE, PapelAgente.AUTORIA)


# Cada especialista busca só nestes tipos de fonte; juntos, cobrem todos.
ESPECIALIDADES: dict[PapelAgente, frozenset[TipoFonte]] = {
    PapelAgente.CODIGO: frozenset({TipoFonte.CODIGO, TipoFonte.MAPA}),
    PapelAgente.DOCUMENTACAO: frozenset({TipoFonte.DOC, TipoFonte.DOCUMENTO}),
    PapelAgente.PORQUE: frozenset({TipoFonte.ISSUE, TipoFonte.PR, TipoFonte.COMMIT, TipoFonte.LINHA_DO_TEMPO}),
    PapelAgente.AUTORIA: frozenset({TipoFonte.AUTORIA}),
}


class Esforco(StrEnum):
    LEVE = "leve"
    MEDIO = "medio"
    FORTE = "forte"


ESFORCO_POR_PAPEL: dict[PapelAgente, Esforco] = {
    PapelAgente.REESCRITA: Esforco.LEVE,
    PapelAgente.ORQUESTRADOR: Esforco.LEVE,
    PapelAgente.CODIGO: Esforco.MEDIO,
    PapelAgente.DOCUMENTACAO: Esforco.MEDIO,
    PapelAgente.PORQUE: Esforco.MEDIO,
    PapelAgente.AUTORIA: Esforco.MEDIO,
    PapelAgente.VERIFICADOR: Esforco.MEDIO,
    PapelAgente.REVALIDACAO: Esforco.MEDIO,
    PapelAgente.COMPOSITOR: Esforco.FORTE,
}


class ModoResposta(StrEnum):
    SIMPLES = "simples"
    MULTIAGENTE = "multiagente"
    # O orquestrador falhou ou devolveu plano inválido, e o modo simples respondeu.
    SIMPLES_POR_FALHA = "simples-por-falha"
    # A configuração Base da avaliação: uma chamada, sem índice (SPEC-057).
    BASE = "base"


class Estilo(StrEnum):
    """O tom do compositor. A SPEC-040 acrescenta o técnico, pela persona."""

    DIDATICO = "didatico"


class Risco(StrEnum):
    """O que o orquestrador acha que pode dar errado na resposta."""

    VERSAO = "versao"  # versões de ramos diferentes
    ESTRUTURA = "estrutura"  # estrutura ou diagrama sem apoio
    NENHUM = "nenhum"
