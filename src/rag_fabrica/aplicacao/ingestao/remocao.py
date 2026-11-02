"""Caso de uso do worker: remove um repositório do índice (RF02, SPEC-005).

Só o worker chama este módulo, porque apaga a collection. O catálogo sai
primeiro: se a collection falhar, o repositório já está fora do escopo e o
erro fica no job. A camada bruta fica no disco.
"""

from typing import Any

from rag_fabrica.dominio import Repositorio
from rag_fabrica.portas import CatalogoRepositorios, IndiceVetorial


class RemoverRepositorio:
    def __init__(self, indice: IndiceVetorial, catalogo: CatalogoRepositorios):
        self._indice = indice
        self._catalogo = catalogo

    def __call__(self, repositorio: Repositorio) -> dict[str, Any]:
        colecao = self._catalogo.remover_repositorio(repositorio)
        if colecao:
            self._indice.remover(colecao)
        return {"colecao": colecao, "removida": colecao is not None}
