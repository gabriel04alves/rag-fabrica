"""API dos adaptadores de extração e armazenamento dos documentos."""

from .extrator import ExtratorDocumentos, MAXIMO_XML
from .armazem import ArmazemEmDisco

__all__ = ["ExtratorDocumentos", "ArmazemEmDisco", "MAXIMO_XML"]
