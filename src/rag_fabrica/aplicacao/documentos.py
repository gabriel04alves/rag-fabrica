"""Casos de uso dos documentos enviados pelo admin (RF04, RF11, RF15).

O app só confere o formato e guarda o original; a extração, a máscara e o
embedding ficam com o worker, num job `documento` (RF02). O documento é
guardado uma vez, pelo hash do conteúdo, e vinculado a vários projetos.
"""

import hashlib
import io
import zipfile
from dataclasses import dataclass
from pathlib import PureWindowsPath

from rag_fabrica.aplicacao.acesso import exigir_admin
from rag_fabrica.dominio import (
    CLASSES_DE_DOCUMENTO,
    ClasseAtivo,
    Documento,
    FormatoDocumento,
    FormatoRecusado,
    Job,
    Parte,
    TipoJob,
    Usuario,
)
from rag_fabrica.portas import ArmazemDocumentos, Catalogo, Documentos, Fila, Relogio

TAMANHO_MAXIMO = 20 * 1024 * 1024
FORMATOS_ACEITOS = "PDF com camada de texto, DOCX ou Markdown"

_EXTENSOES = {
    ".pdf": FormatoDocumento.PDF,
    ".docx": FormatoDocumento.DOCX,
    ".md": FormatoDocumento.MARKDOWN,
    ".markdown": FormatoDocumento.MARKDOWN,
}


def formato_do_arquivo(nome: str, conteudo: bytes) -> FormatoDocumento:
    """O formato pela extensão, conferido pela assinatura do conteúdo.

    Ler o texto fica com o worker; aqui só se recusa o que claramente não serve.
    """
    sufixo = PureWindowsPath(nome).suffix.lower()
    formato = _EXTENSOES.get(sufixo)
    if formato is None:
        raise FormatoRecusado(f"Formato não aceito ({sufixo or 'sem extensão'}): envie {FORMATOS_ACEITOS}.")
    if not conteudo:
        raise FormatoRecusado("O arquivo está vazio.")
    if len(conteudo) > TAMANHO_MAXIMO:
        raise FormatoRecusado(f"O arquivo passa de {TAMANHO_MAXIMO // (1024 * 1024)} MB.")
    match formato:
        case FormatoDocumento.PDF if not conteudo.startswith(b"%PDF-"):
            raise FormatoRecusado(f"{_nome(nome)} não é um PDF.")
        case FormatoDocumento.DOCX if not _e_docx(conteudo):
            raise FormatoRecusado(f"{_nome(nome)} não é um DOCX.")
        case FormatoDocumento.MARKDOWN:
            try:
                conteudo.decode("utf-8")
            except UnicodeDecodeError as erro:
                raise FormatoRecusado(f"{_nome(nome)} precisa estar em UTF-8.") from erro
    return formato


def _e_docx(conteudo: bytes) -> bool:
    try:
        with zipfile.ZipFile(io.BytesIO(conteudo)) as arquivo:
            return "word/document.xml" in arquivo.namelist()
    except zipfile.BadZipFile:
        return False


def _nome(nome: str) -> str:
    """Só o nome do arquivo, sem pastas, como o navegador às vezes manda."""
    return PureWindowsPath(nome).name.strip()[:200]


def _exigir_documento(documentos: Documentos, documento_id: int) -> Documento:
    documento = documentos.obter(documento_id)
    if documento is None:
        raise ValueError(f"Documento {documento_id} não existe")
    return documento


def _exigir_projeto(catalogo: Catalogo, projeto_id: int) -> None:
    if not any(p.id == projeto_id for p in catalogo.listar_projetos()):
        raise ValueError(f"Projeto {projeto_id} não existe")


def _enfileirar(fila: Fila, relogio: Relogio, usuario: Usuario, documento: Documento) -> Job:
    return fila.enfileirar(TipoJob.DOCUMENTO, {"documento_id": documento.id}, usuario.id, relogio.agora())


@dataclass(frozen=True)
class Envio:
    documento: Documento
    novo: bool  # falso quando o mesmo conteúdo já tinha sido enviado
    job: Job | None  # o job de indexação; nenhum para o documento repetido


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


class EnviarDocumento:
    def __init__(
        self, documentos: Documentos, armazem: ArmazemDocumentos, fila: Fila, catalogo: Catalogo, relogio: Relogio
    ):
        self._documentos = documentos
        self._armazem = armazem
        self._fila = fila
        self._catalogo = catalogo
        self._relogio = relogio

    def __call__(
        self, usuario: Usuario, projeto_id: int, nome: str, conteudo: bytes, classe: ClasseAtivo
    ) -> Envio:
        exigir_admin(usuario)
        _exigir_projeto(self._catalogo, projeto_id)
        if classe not in CLASSES_DE_DOCUMENTO:
            raise ValueError("A classe do documento é documentação (A2) ou atas e planos (A4)")
        formato = formato_do_arquivo(nome, conteudo)
        hash = hashlib.sha256(conteudo).hexdigest()
        if existente := self._documentos.por_hash(hash):
            # O mesmo conteúdo já está guardado: fica o primeiro, com seu nome e classe.
            self._documentos.vincular(existente.id, projeto_id)
            return Envio(_exigir_documento(self._documentos, existente.id), novo=False, job=None)
        self._armazem.guardar_original(hash, formato, conteudo)
        documento = self._documentos.registrar(
            _nome(nome), formato, classe, hash, len(conteudo), self._relogio.agora()
        )
        self._documentos.vincular(documento.id, projeto_id)
        job = _enfileirar(self._fila, self._relogio, usuario, documento)
        return Envio(_exigir_documento(self._documentos, documento.id), novo=True, job=job)


class VincularDocumento:
    def __init__(self, documentos: Documentos, catalogo: Catalogo):
        self._documentos = documentos
        self._catalogo = catalogo

    def __call__(self, usuario: Usuario, documento_id: int, projeto_id: int) -> None:
        exigir_admin(usuario)
        _exigir_documento(self._documentos, documento_id)
        _exigir_projeto(self._catalogo, projeto_id)
        self._documentos.vincular(documento_id, projeto_id)


class DesvincularDocumento:
    """Tira o documento do projeto. Sem projeto, ele sai da busca; o índice fica."""

    def __init__(self, documentos: Documentos):
        self._documentos = documentos

    def __call__(self, usuario: Usuario, documento_id: int, projeto_id: int) -> None:
        exigir_admin(usuario)
        self._documentos.desvincular(documento_id, projeto_id)


class ListarDocumentos:
    def __init__(self, documentos: Documentos, fila: Fila):
        self._documentos = documentos
        self._fila = fila

    def __call__(self, usuario: Usuario, projeto_id: int | None = None) -> list[EstadoDocumento]:
        """Os do projeto, ou todos, com o último job de cada um."""
        exigir_admin(usuario)
        jobs = self._fila.ultimos_por_documento()
        return [EstadoDocumento(d, jobs.get(d.id)) for d in self._documentos.listar(projeto_id)]


class ReindexarDocumento:
    """Põe o documento de novo na fila, como depois de um erro do job."""

    def __init__(self, documentos: Documentos, fila: Fila, relogio: Relogio):
        self._documentos = documentos
        self._fila = fila
        self._relogio = relogio

    def __call__(self, usuario: Usuario, documento_id: int) -> Job:
        exigir_admin(usuario)
        documento = _exigir_documento(self._documentos, documento_id)
        ultimo = self._fila.ultimos_por_documento().get(documento_id)
        if ultimo is not None and ultimo.ativo:
            raise ValueError(f"{documento.nome} já está na fila do worker")
        return _enfileirar(self._fila, self._relogio, usuario, documento)


class AbrirDocumento:
    """O documento e as partes já mascaradas, para a página da citação (RF12, RF18).

    Quem entrou no app abre um documento vinculado a algum projeto; até a
    permissão por projeto (SPEC-022), todo projeto é aberto.
    """

    def __init__(self, documentos: Documentos, armazem: ArmazemDocumentos):
        self._documentos = documentos
        self._armazem = armazem

    def __call__(self, usuario: Usuario, documento_id: int) -> tuple[Documento, list[Parte]]:
        documento = self._documentos.obter(documento_id)
        if documento is None or not (documento.projetos or usuario.e_admin):
            raise ValueError(f"Documento {documento_id} não existe")
        return documento, self._armazem.ler_partes(documento.hash)


class BaixarOriginal:
    """O original, como foi enviado, sem máscara: só para o admin (RF18)."""

    def __init__(self, documentos: Documentos, armazem: ArmazemDocumentos):
        self._documentos = documentos
        self._armazem = armazem

    def __call__(self, usuario: Usuario, documento_id: int) -> bytes:
        exigir_admin(usuario)
        documento = _exigir_documento(self._documentos, documento_id)
        return self._armazem.ler_original(documento.hash, documento.formato)
