"""Casos de uso de leitura do catálogo, para a interface."""

from rag_fabrica.dominio import RepositorioIndexado
from rag_fabrica.portas import CatalogoRepositorios


class ListarRepositorios:
    def __init__(self, catalogo: CatalogoRepositorios):
        self._catalogo = catalogo

    def __call__(self) -> list[RepositorioIndexado]:
        return self._catalogo.listar_repositorios()
