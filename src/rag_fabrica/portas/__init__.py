"""Portas do núcleo, reexportadas por área (ADR-0005)."""

from .agenda import Agenda
from .avaliacao import Ambiente, ArmazemAvaliacao, Juiz, LeituraUso
from .catalogo import (
    Catalogo,
    CatalogoInventario,
    CatalogoProjetos,
    CatalogoRepositorios,
    RegistroConsultas,
)
from .coleta import (
    Coletor,
    Historico,
    Identidades,
    Organizacao,
    Rastreador,
)
from .conversas import Compartilhamentos, Conversas, Feedbacks
from .documentos import ArmazemDocumentos, Documentos, Extrator
from .fila import Fila
from .geracao import (
    CadeiaModelos,
    Gerador,
    ModeloEscolhido,
    Observador,
    ProvedorIndisponivel,
    ProvedoresGeracao,
)
from .indice import Embedder, IndiceVetorial, Vetor
from .perfis import Perfis
from .relogio import Relogio
from .usuarios import Pseudonimizador, Usuarios

__all__ = [
    "Agenda",
    "Ambiente",
    "ArmazemAvaliacao",
    "ArmazemDocumentos",
    "CadeiaModelos",
    "Catalogo",
    "CatalogoInventario",
    "CatalogoProjetos",
    "CatalogoRepositorios",
    "Coletor",
    "Compartilhamentos",
    "Conversas",
    "Documentos",
    "Embedder",
    "Extrator",
    "Feedbacks",
    "Fila",
    "Gerador",
    "Historico",
    "Identidades",
    "IndiceVetorial",
    "Juiz",
    "LeituraUso",
    "ModeloEscolhido",
    "Observador",
    "Organizacao",
    "Perfis",
    "ProvedorIndisponivel",
    "ProvedoresGeracao",
    "Pseudonimizador",
    "Rastreador",
    "RegistroConsultas",
    "Relogio",
    "Usuarios",
    "Vetor",
]
