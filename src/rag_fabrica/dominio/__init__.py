"""Domínio: entidades e taxonomia, sem dependência de tecnologia."""

from rag_fabrica.dominio.acesso import AcessoNegado, Papel, Usuario
from rag_fabrica.dominio.inventario import (
    Atividade,
    Commit,
    Discussoes,
    LinhaInventario,
    MetadadosRepositorio,
    Ramo,
    ano,
    atividade_por_periodo,
    semestre,
)
from rag_fabrica.dominio.jobs import Job, Projeto, StatusJob, TipoJob
from rag_fabrica.dominio.modelos import (
    Arquivo,
    Captura,
    Chunk,
    Consulta,
    Fonte,
    Repositorio,
    RepositorioIndexado,
    Resposta,
    Trecho,
)
from rag_fabrica.dominio.taxonomia import ClasseAtivo

__all__ = [
    "AcessoNegado",
    "Arquivo",
    "Atividade",
    "Captura",
    "Chunk",
    "ClasseAtivo",
    "Commit",
    "Consulta",
    "Discussoes",
    "Fonte",
    "Job",
    "LinhaInventario",
    "MetadadosRepositorio",
    "Papel",
    "Projeto",
    "Ramo",
    "Repositorio",
    "RepositorioIndexado",
    "Resposta",
    "StatusJob",
    "TipoJob",
    "Trecho",
    "Usuario",
    "ano",
    "atividade_por_periodo",
    "semestre",
]
