"""Índice vetorial no ChromaDB local, uma collection por repositório (ADR-0003)."""

from collections.abc import Sequence
from pathlib import Path

import chromadb
from chromadb.errors import NotFoundError

from rag_fabrica.dominio import Chunk, ClasseAtivo, Repositorio, TipoFonte, Trecho

# Congelados em todas as configurações, para não mexer no recall do índice.
HNSW = {"space": "cosine", "max_neighbors": 16, "ef_construction": 100, "ef_search": 100}


class IndiceChroma:
    def __init__(self, caminho: Path):
        self._cliente = chromadb.PersistentClient(path=str(caminho))

    def substituir(
        self, colecao: str, chunks: Sequence[Chunk], vetores: Sequence[list[float]]
    ) -> None:
        self.remover(colecao)
        # Sem embedding_function: os vetores vêm prontos do Embedder, e o padrão
        # do Chroma baixaria um modelo ONNX.
        collection = self._cliente.create_collection(
            colecao, configuration={"hnsw": HNSW}, embedding_function=None
        )
        lote = self._cliente.get_max_batch_size()
        for i in range(0, len(chunks), lote):
            parte = chunks[i : i + lote]
            collection.add(
                ids=[c.id for c in parte],
                embeddings=[list(v) for v in vetores[i : i + lote]],
                documents=[c.texto for c in parte],
                metadatas=[_metadados(c) for c in parte],
            )

    def remover(self, colecao: str) -> None:
        """Apaga a collection; a que não existe já está removida."""
        try:
            self._cliente.delete_collection(colecao)
        except NotFoundError:
            pass

    def buscar(self, colecao: str, vetor: list[float], k: int) -> list[Trecho]:
        resultado = self._collection(colecao).query(
            query_embeddings=[vetor],
            n_results=k,
            include=["documents", "metadatas", "distances"],
        )
        return [
            Trecho(_chunk(texto, meta), distancia)
            for texto, meta, distancia in zip(
                resultado["documents"][0],
                resultado["metadatas"][0],
                resultado["distances"][0],
                strict=True,
            )
        ]

    def configuracao(self, colecao: str) -> dict:
        """O HNSW gravado na collection, para o registro da ingestão (RNF03)."""
        return {"hnsw": dict(self._collection(colecao).configuration["hnsw"])}

    def _collection(self, colecao: str):
        try:
            return self._cliente.get_collection(colecao, embedding_function=None)
        except NotFoundError as erro:
            raise LookupError(f"Collection inexistente: {colecao}") from erro


def _metadados(chunk: Chunk) -> dict:
    metadados = {
        "owner": chunk.repositorio.owner,
        "repositorio": chunk.repositorio.nome,
        "caminho": chunk.caminho,
        "classe": chunk.classe.value,
        "tipo_fonte": chunk.tipo_fonte.value,
        "sha": chunk.sha,
        "linha_inicial": chunk.linha_inicial,
        "linha_final": chunk.linha_final,
        "hash_ativo": chunk.hash_ativo,
        "blob": chunk.blob,
        "ramo_citado": chunk.ramo,
    }
    # O Chroma recusa lista vazia: issue, PR e commit ficam sem `ramos`.
    if chunk.ramos:
        metadados["ramos"] = list(chunk.ramos)
    if chunk.autores:
        metadados["autores"] = list(chunk.autores)
    return metadados


def _chunk(texto: str, meta: dict) -> Chunk:
    return Chunk(
        repositorio=Repositorio(meta["owner"], meta["repositorio"]),
        caminho=meta["caminho"],
        classe=ClasseAtivo(meta["classe"]),
        sha=meta["sha"],
        linha_inicial=meta["linha_inicial"],
        linha_final=meta["linha_final"],
        texto=texto,
        hash_ativo=meta["hash_ativo"],
        tipo_fonte=TipoFonte(meta["tipo_fonte"]),
        # Collections anteriores à SPEC-024 não têm estes metadados.
        blob=meta.get("blob", ""),
        ramos=tuple(meta.get("ramos", ())),
        ramo=meta.get("ramo_citado", ""),
        autores=tuple(meta.get("autores", ())),  # anteriores à SPEC-008 vêm sem
    )
