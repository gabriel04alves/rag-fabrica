"""Índice vetorial no ChromaDB local, uma collection por repositório (ADR-0003).

Os documentos enviados ficam numa collection só, com o `documento_id` no
metadado; a busca filtra pelos documentos do projeto (RF04).
"""

from collections.abc import Sequence
from pathlib import Path

import chromadb
from chromadb.errors import NotFoundError

from rag_fabrica.dominio import Chunk, ClasseAtivo, DiferencaIndice, Repositorio, TipoFonte, Trecho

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
        self._acrescentar(collection, chunks, vetores)

    def chunks(self, colecao: str) -> list[Chunk]:
        resultado = self._collection(colecao).get(include=["documents", "metadatas"])
        return [_chunk(t, m) for t, m in zip(resultado["documents"], resultado["metadatas"], strict=True)]

    def aplicar(self, colecao: str, diferenca: DiferencaIndice, vetores: Sequence[list[float]]) -> None:
        collection = self._collection(colecao)
        lote = self._cliente.get_max_batch_size()
        # O `upsert` e o `update` do Chroma mesclam o metadado e não tiram a chave que sumiu
        # (`ramos` vazio): o chunk que muda sai e volta, o atualizado com o vetor que já tinha.
        guardados: dict[str, list[float]] = {}
        for i in range(0, len(diferenca.atualizar), lote):
            ids = [c.id for c in diferenca.atualizar[i : i + lote]]
            gravados = collection.get(ids=ids, include=["embeddings"])
            guardados |= {id_: list(v) for id_, v in zip(gravados["ids"], gravados["embeddings"], strict=True)}
        saem = [*diferenca.apagar, *(c.id for c in diferenca.substituir), *(c.id for c in diferenca.atualizar)]
        for i in range(0, len(saem), lote):
            collection.delete(ids=saem[i : i + lote])
        entram = [*diferenca.precisa_de_embedding, *diferenca.atualizar]
        todos = [*vetores, *(guardados[c.id] for c in diferenca.atualizar)]
        self._acrescentar(collection, entram, todos)

    def _acrescentar(self, collection, chunks: Sequence[Chunk], vetores: Sequence[list[float]]) -> None:
        lote = self._cliente.get_max_batch_size()
        for i in range(0, len(chunks), lote):
            parte = chunks[i : i + lote]
            collection.add(
                ids=[c.id for c in parte],
                embeddings=[list(v) for v in vetores[i : i + lote]],
                documents=[c.texto for c in parte],
                metadatas=[_metadados(c) for c in parte],
            )

    def gravar_documento(
        self, colecao: str, documento_id: int, chunks: Sequence[Chunk], vetores: Sequence[list[float]]
    ) -> None:
        collection = self._cliente.get_or_create_collection(
            colecao, configuration={"hnsw": HNSW}, embedding_function=None
        )
        collection.delete(where={"documento_id": documento_id})
        self._acrescentar(collection, chunks, vetores)

    def remover_documento(self, colecao: str, documento_id: int) -> None:
        try:
            collection = self._cliente.get_collection(colecao, embedding_function=None)
        except NotFoundError:
            return
        collection.delete(where={"documento_id": documento_id})

    def remover(self, colecao: str) -> None:
        """Apaga a collection; a que não existe já está removida."""
        try:
            self._cliente.delete_collection(colecao)
        except NotFoundError:
            pass

    def buscar(
        self,
        colecao: str,
        vetor: list[float],
        k: int,
        documentos: Sequence[int] | None = None,
        tipos: Sequence[TipoFonte] | None = None,
        ramo: str | None = None,
        em_andamento: bool | None = None,
    ) -> list[Trecho]:
        condicoes = []
        if documentos is not None:
            if not documentos:
                return []
            condicoes.append({"documento_id": {"$in": list(documentos)}})
        if tipos is not None:
            if not tipos:
                return []
            condicoes.append({"tipo_fonte": {"$in": [t.value for t in tipos]}})
        if ramo is not None:
            # Arquivo, commit e PR têm `ramos` (SPEC-043); issue, mapa, linha do tempo,
            # autoria e documento são do repositório e passam. O PR de bruto antigo, sem ramo, sai.
            com_ramo = [t.value for t in TipoFonte if t.tem_ramo]
            condicoes.append({"$or": [{"ramos": {"$contains": ramo}}, {"tipo_fonte": {"$nin": com_ramo}}]})
        if em_andamento is not None:
            # O `$ne` casa também a chave ausente: a collection anterior à SPEC-043
            # fica toda estável até a reindexação, e a busca não volta vazia.
            condicoes.append({"em_andamento": True} if em_andamento else {"em_andamento": {"$ne": True}})
        # O Chroma recusa `$and` com uma condição só.
        filtro = {"$and": condicoes} if len(condicoes) > 1 else (condicoes[0] if condicoes else None)
        resultado = self._collection(colecao).query(
            query_embeddings=[vetor],
            n_results=k,
            where=filtro,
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

    def mapa(self, colecao: str) -> list[Chunk]:
        return self.por_tipo(colecao, TipoFonte.MAPA)

    def por_tipo(self, colecao: str, tipo: TipoFonte) -> list[Chunk]:
        resultado = self._collection(colecao).get(
            where={"tipo_fonte": tipo.value}, include=["documents", "metadatas"]
        )
        chunks = [_chunk(t, m) for t, m in zip(resultado["documents"], resultado["metadatas"], strict=True)]
        return sorted(chunks, key=lambda c: c.linha_inicial)

    def configuracao(self, colecao: str) -> dict:
        """O HNSW gravado na collection, para o registro da ingestão (RNF03)."""
        return {"hnsw": dict(self._collection(colecao).configuration["hnsw"])}

    def _collection(self, colecao: str):
        try:
            return self._cliente.get_collection(colecao, embedding_function=None)
        except NotFoundError as erro:
            raise LookupError(f"Collection inexistente: {colecao}") from erro


def _metadados(chunk: Chunk) -> dict:
    metadados: dict = {}
    if chunk.repositorio:
        metadados |= {"owner": chunk.repositorio.owner, "repositorio": chunk.repositorio.nome}
        metadados["em_andamento"] = chunk.em_andamento  # SPEC-043
    if chunk.documento_id is not None:
        metadados |= {
            "documento_id": chunk.documento_id,
            "documento": chunk.documento,
            "parte": chunk.parte,
            "rotulo_parte": chunk.rotulo_parte,
            "documento_versao": chunk.documento_versao,
        }
    metadados |= {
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
    if chunk.data:
        metadados["data"] = chunk.data
    return metadados


def _chunk(texto: str, meta: dict) -> Chunk:
    return Chunk(
        repositorio=Repositorio(meta["owner"], meta["repositorio"]) if "owner" in meta else None,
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
        em_andamento=meta.get("em_andamento", False),  # anteriores à SPEC-043 vêm sem
        autores=tuple(meta.get("autores", ())),  # anteriores à SPEC-008 vêm sem
        data=meta.get("data", ""),  # anteriores à SPEC-025 vêm sem
        documento_id=meta.get("documento_id"),
        documento=meta.get("documento", ""),
        parte=meta.get("parte", 0),
        rotulo_parte=meta.get("rotulo_parte", ""),
        documento_versao=meta.get("documento_versao", 0),
    )
