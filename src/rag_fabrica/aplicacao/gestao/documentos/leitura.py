"""Leitura dos documentos: estado na página do projeto, abertura da citação e download do original (RF12, RF18)."""

from dataclasses import dataclass

from rag_fabrica.aplicacao.acesso import exigir_admin
from rag_fabrica.aplicacao.gestao.documentos.regras import exigir_documento
from rag_fabrica.dominio import Documento, Job, Parte, TipoJob, Usuario
from rag_fabrica.portas import ArmazemDocumentos, CatalogoProjetos, Documentos, Fila


@dataclass(frozen=True)
class EstadoDocumento:
    """O que a página do projeto mostra de um documento."""

    documento: Documento
    ultimo_job: Job | None = None

    @property
    def ocupado(self) -> bool:
        return self.ultimo_job is not None and self.ultimo_job.ativo

    @property
    def erro(self) -> str | None:
        return self.ultimo_job.erro if self.ultimo_job else None

    @property
    def removendo(self) -> bool:
        return self.ocupado and self.ultimo_job.tipo is TipoJob.REMOCAO_DOCUMENTO


class ListarDocumentos:
    def __init__(self, documentos: Documentos, fila: Fila):
        self._documentos = documentos
        self._fila = fila

    def __call__(self, usuario: Usuario, projeto_id: int | None = None) -> list[EstadoDocumento]:
        """Os do projeto, ou todos, com o último job de cada um."""
        exigir_admin(usuario)
        jobs = self._fila.ultimos_por_documento()
        return [EstadoDocumento(d, jobs.get(d.id)) for d in self._documentos.listar(projeto_id)]


class AbrirDocumento:
    """O documento e as partes já mascaradas, para a página da citação (RF12, RF18).

    Quem entrou no app abre um documento vinculado a algum projeto que ele vê
    (ADR-0016); o admin abre qualquer um. Para os outros, o documento sem
    projeto permitido não existe: a recusa não revela que ele está lá.
    """

    def __init__(self, documentos: Documentos, armazem: ArmazemDocumentos, catalogo: CatalogoProjetos):
        self._documentos = documentos
        self._armazem = armazem
        self._catalogo = catalogo

    def __call__(self, usuario: Usuario, documento_id: int) -> tuple[Documento, list[Parte]]:
        documento = self._documentos.obter(documento_id)
        permitidos = {p.id for p in self._catalogo.listar_projetos() if p.permitido(usuario)}
        if documento is None or not (usuario.e_admin or permitidos & set(documento.projetos)):
            raise ValueError(f"Documento {documento_id} não existe")
        return documento, self._armazem.ler_partes(documento.hash)


class BaixarOriginal:
    """O original, como foi enviado, sem máscara: só para o admin (RF18)."""

    def __init__(self, documentos: Documentos, armazem: ArmazemDocumentos):
        self._documentos = documentos
        self._armazem = armazem

    def __call__(self, usuario: Usuario, documento_id: int) -> bytes:
        exigir_admin(usuario)
        documento = exigir_documento(self._documentos, documento_id)
        return self._armazem.ler_original(documento.hash, documento.formato)
