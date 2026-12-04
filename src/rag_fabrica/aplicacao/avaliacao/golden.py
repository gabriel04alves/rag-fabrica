"""Carrega o golden e monta o catálogo do índice que a rodada vai consultar (RF08, SPEC-057).

Só lê: o índice, o catálogo de repositórios e o de documentos (RF19).
"""

from collections.abc import Iterable

from rag_fabrica.dominio.avaliacao import CatalogoIndice, CatalogoRepositorio, PerguntaGolden, ler_golden
from rag_fabrica.portas import ArmazemAvaliacao, CatalogoRepositorios, Documentos, IndiceVetorial


def carregar_golden(armazem: ArmazemAvaliacao) -> list[PerguntaGolden]:
    """As perguntas do golden; `GoldenInvalido` aponta a linha fora do esquema."""
    return ler_golden(armazem.linhas_do_golden())


def catalogo_do_indice(
    repositorios: Iterable[str],
    catalogo: CatalogoRepositorios,
    indice: IndiceVetorial,
    documentos: Documentos | None = None,
) -> CatalogoIndice:
    """O que o índice tem dos repositórios pedidos; o que não foi ingerido fica de fora."""
    pedidos = set(repositorios)
    indexados = {r.repositorio.nome_completo: r for r in catalogo.listar_repositorios()}
    por_repositorio = {
        nome: CatalogoRepositorio.de_chunks(nome, indice.chunks(r.colecao), r.ramos)
        for nome, r in indexados.items()
        if nome in pedidos
    }
    nomes = frozenset(d.nome for d in documentos.listar() if d.indexado) if documentos else frozenset()
    return CatalogoIndice(por_repositorio, nomes)
