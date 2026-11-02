"""Reindexação completa pela camada bruta: só o worker (SPEC-032, ADR-0009).

Depois de trocar o embedder, as collections antigas não servem à consulta, que
só usa o índice do mesmo modelo. Este caso de uso refaz os repositórios e os
documentos sem chamar o GitHub, e as collections antigas ficam (SPEC-033).
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from rag_fabrica.aplicacao.ingestao.ingerir import Ingerir, Progresso
from rag_fabrica.portas import CatalogoRepositorios, Documentos, Embedder


@dataclass
class ResultadoReindexacao:
    repositorios: list[str] = field(default_factory=list)
    documentos: list[int] = field(default_factory=list)
    pausados: list[str] = field(default_factory=list)
    falhas: dict[str, str] = field(default_factory=dict)  # item e mensagem (RNF02)


class ReindexarTudo:
    def __init__(
        self,
        ingerir: Ingerir,
        indexar_documento: Callable[[int], dict[str, Any]],
        catalogo: CatalogoRepositorios,
        documentos: Documentos,
        embedder: Embedder,
    ):
        self._ingerir = ingerir
        self._indexar_documento = indexar_documento
        self._catalogo = catalogo
        self._documentos = documentos
        self._embedder = embedder

    def __call__(self, progresso: Progresso | None = None) -> ResultadoReindexacao:
        # Carrega o modelo antes de tudo: se não carrega, nada é refeito, e não
        # há troca para outro embedder, cujos vetores não se comparam (ADR-0023).
        self._embedder.embeddar_consulta("reindexação")
        resultado = ResultadoReindexacao()
        pausados = self._catalogo.pausados()
        for registro in self._catalogo.listar_repositorios():
            nome = registro.repositorio.nome_completo
            if registro.repositorio in pausados:
                resultado.pausados.append(nome)
                continue
            try:
                self._ingerir(registro.repositorio, reprocessar=True, progresso=progresso)
            except Exception as erro:  # um item não para os outros (RNF02)
                resultado.falhas[nome] = str(erro) or type(erro).__name__
            else:
                resultado.repositorios.append(nome)
        for documento in self._documentos.listar():
            try:
                self._indexar_documento(documento.id)
            except Exception as erro:
                resultado.falhas[f"documento {documento.id}"] = str(erro) or type(erro).__name__
            else:
                resultado.documentos.append(documento.id)
        return resultado
