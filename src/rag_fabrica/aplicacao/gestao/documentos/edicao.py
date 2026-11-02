"""Vínculo com projetos, descrição, remoção e reindexação de um documento já enviado (RF04, RF02)."""

from collections.abc import Sequence

from rag_fabrica.aplicacao.acesso import exigir_admin
from rag_fabrica.aplicacao.gestao.documentos.regras import (
    conferir_descricao,
    enfileirar,
    exigir_documento,
    exigir_projeto,
    exigir_sem_remocao,
)
from rag_fabrica.dominio import Job, StatusJob, TipoJob, Usuario
from rag_fabrica.portas import CatalogoProjetos, Documentos, Fila, Relogio


class VincularDocumento:
    """Vincula vários documentos já enviados a um projeto; todos existem, ou nenhum entra."""

    def __init__(self, documentos: Documentos, catalogo: CatalogoProjetos):
        self._documentos = documentos
        self._catalogo = catalogo

    def __call__(self, usuario: Usuario, projeto_id: int, documento_ids: Sequence[int]) -> None:
        exigir_admin(usuario)
        exigir_projeto(self._catalogo, projeto_id)
        for documento_id in documento_ids:
            exigir_documento(self._documentos, documento_id)
        for documento_id in documento_ids:
            self._documentos.vincular(documento_id, projeto_id)


class DesvincularDocumento:
    """Tira documentos do projeto. Sem projeto, um documento sai da busca; o índice fica."""

    def __init__(self, documentos: Documentos):
        self._documentos = documentos

    def __call__(self, usuario: Usuario, projeto_id: int, documento_ids: Sequence[int]) -> None:
        exigir_admin(usuario)
        for documento_id in documento_ids:
            self._documentos.desvincular(documento_id, projeto_id)


class EditarDescricao:
    """Troca a descrição e reindexa, porque ela vai no cabeçalho dos chunks."""

    def __init__(self, documentos: Documentos, fila: Fila, relogio: Relogio):
        self._documentos = documentos
        self._fila = fila
        self._relogio = relogio

    def __call__(self, usuario: Usuario, documento_id: int, descricao: str) -> Job | None:
        """O job novo, ou `None` se um job pendente já vai ler a descrição nova."""
        exigir_admin(usuario)
        documento = exigir_documento(self._documentos, documento_id)
        ultimo = exigir_sem_remocao(self._fila, documento)
        self._documentos.atualizar_descricao(documento_id, conferir_descricao(descricao))
        if ultimo is not None and ultimo.status is StatusJob.PENDENTE:
            return None
        return enfileirar(self._fila, self._relogio, usuario, documento)


class SolicitarRemocaoDocumento:
    """Pede ao worker para tirar o documento do índice, do catálogo e do disco (RF02)."""

    def __init__(self, documentos: Documentos, fila: Fila, relogio: Relogio):
        self._documentos = documentos
        self._fila = fila
        self._relogio = relogio

    def __call__(self, usuario: Usuario, documento_id: int) -> Job:
        exigir_admin(usuario)
        documento = exigir_documento(self._documentos, documento_id)
        ultimo = self._fila.ultimos_por_documento().get(documento_id)
        if ultimo is not None and ultimo.ativo:
            raise ValueError(f"{documento.nome} já está na fila do worker")
        return enfileirar(self._fila, self._relogio, usuario, documento, TipoJob.REMOCAO_DOCUMENTO)


class ReindexarDocumento:
    """Põe o documento de novo na fila, como depois de um erro do job."""

    def __init__(self, documentos: Documentos, fila: Fila, relogio: Relogio):
        self._documentos = documentos
        self._fila = fila
        self._relogio = relogio

    def __call__(self, usuario: Usuario, documento_id: int) -> Job:
        exigir_admin(usuario)
        documento = exigir_documento(self._documentos, documento_id)
        ultimo = self._fila.ultimos_por_documento().get(documento_id)
        if ultimo is not None and ultimo.ativo:
            raise ValueError(f"{documento.nome} já está na fila do worker")
        return enfileirar(self._fila, self._relogio, usuario, documento)
