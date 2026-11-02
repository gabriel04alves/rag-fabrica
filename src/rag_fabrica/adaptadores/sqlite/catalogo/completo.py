"""Catálogo SQLite completo como soma dos quatro agregados."""

from .repositorios import RepositoriosSqlite
from .inventario import InventarioSqlite
from .projetos import ProjetosSqlite
from .consultas import ConsultasSqlite


class CatalogoSqlite(RepositoriosSqlite, InventarioSqlite, ProjetosSqlite, ConsultasSqlite):
    """As quatro portas do catálogo, sobre o mesmo Banco e construtor."""
