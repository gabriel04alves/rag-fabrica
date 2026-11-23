"""Serviços da avaliação: validação do golden, rodada, julgamento e relatórios (SPEC-057).

A avaliação só lê o índice (RF19): nada aqui monta a ingestão nem o worker, e o
import-linter confere.
"""

from rag_fabrica.adaptadores.avaliacao import ArquivosAvaliacao
from rag_fabrica.adaptadores.chroma import IndiceChroma
from rag_fabrica.aplicacao.avaliacao.validacao import ValidarGolden
from rag_fabrica.composicao import factories
from rag_fabrica.composicao.settings import Configuracao


def montar_validacao(config: Configuracao) -> ValidarGolden:
    """Sem embedder: a validação só lê os chunks do índice."""
    return ValidarGolden(
        ArquivosAvaliacao(config.golden),
        factories.catalogo(config),
        IndiceChroma(config.dir_dados / "chroma"),
        factories.documentos(config),
    )
