"""API dos adaptadores SQLite do banco operacional (ADR-0008)."""

from .catalogo import CatalogoSqlite
from .perfis import PerfisSqlite
from .agenda import AgendaSqlite
from .usuarios import UsuariosSqlite
from .fila import FilaSqlite
from .conversas import ConversasSqlite
from .feedback import FeedbacksSqlite
from .documentos import DocumentosSqlite

__all__ = ['CatalogoSqlite', 'PerfisSqlite', 'AgendaSqlite', 'UsuariosSqlite', 'FilaSqlite', 'ConversasSqlite', 'FeedbacksSqlite', 'DocumentosSqlite']
