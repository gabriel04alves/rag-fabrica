"""Casos de uso dos documentos enviados pelo admin (RF04, RF11, RF15).

O app só confere o formato e guarda o original; a extração, a máscara e o
embedding ficam com o worker, num job `documento` (RF02). O documento é
guardado uma vez, pelo hash do conteúdo, e vinculado a vários projetos.
"""

import hashlib
import io
import zipfile
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import PureWindowsPath

from rag_fabrica.aplicacao.acesso import exigir_admin
from rag_fabrica.aplicacao.segredos import sem_segredos
from rag_fabrica.dominio import (
    CLASSES_DE_DOCUMENTO,
    DESCRICAO_MAXIMA,
    ClasseAtivo,
    Documento,
    FormatoDocumento,
    FormatoRecusado,
    Job,
    Parte,
    StatusJob,
    TipoJob,
    Usuario,
)
from rag_fabrica.portas import ArmazemDocumentos, CatalogoProjetos, Documentos, Fila, Relogio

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


def _exigir_projeto(catalogo: CatalogoProjetos, projeto_id: int) -> None:
    if not any(p.id == projeto_id for p in catalogo.listar_projetos()):
        raise ValueError(f"Projeto {projeto_id} não existe")


def _enfileirar(
    fila: Fila, relogio: Relogio, usuario: Usuario, documento: Documento, tipo: TipoJob = TipoJob.DOCUMENTO
) -> Job:
    return fila.enfileirar(tipo, {"documento_id": documento.id}, usuario.id, relogio.agora())


def _descricao(descricao: str) -> str:
    """Opcional, curta e sem segredos: ela aparece na tela e vai para o índice (RF18)."""
    descricao = " ".join(descricao.split())
    if len(descricao) > DESCRICAO_MAXIMA:
        raise ValueError(f"A descrição passa de {DESCRICAO_MAXIMA} caracteres")
    return sem_segredos(descricao)


def _exigir_sem_remocao(fila: Fila, documento: Documento) -> Job | None:
    """O último job do documento; recusa se a remoção está na fila."""
    ultimo = fila.ultimos_por_documento().get(documento.id)
    if ultimo is not None and ultimo.ativo and ultimo.tipo is TipoJob.REMOCAO_DOCUMENTO:
        raise ValueError(f"{documento.nome} está sendo removido")
    return ultimo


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

    @property
    def removendo(self) -> bool:
        return self.ocupado and self.ultimo_job.tipo is TipoJob.REMOCAO_DOCUMENTO


class EnviarDocumento:
    def __init__(
        self, documentos: Documentos, armazem: ArmazemDocumentos, fila: Fila, catalogo: CatalogoProjetos, relogio: Relogio
    ):
        self._documentos = documentos
        self._armazem = armazem
        self._fila = fila
        self._catalogo = catalogo
        self._relogio = relogio

    def __call__(
        self,
        usuario: Usuario,
        projeto_id: int,
        nome: str,
        conteudo: bytes,
        classe: ClasseAtivo,
        descricao: str = "",
    ) -> Envio:
        """O documento repetido só ganha o vínculo; a descrição dele não muda."""
        exigir_admin(usuario)
        _exigir_projeto(self._catalogo, projeto_id)
        if classe not in CLASSES_DE_DOCUMENTO:
            raise ValueError("A classe do documento é documentação (A2) ou atas e planos (A4)")
        descricao = _descricao(descricao)
        formato = formato_do_arquivo(nome, conteudo)
        hash = hashlib.sha256(conteudo).hexdigest()
        if existente := self._documentos.por_hash(hash):
            # O mesmo conteúdo já está guardado: fica o primeiro, com seu nome e classe.
            self._documentos.vincular(existente.id, projeto_id)
            return Envio(_exigir_documento(self._documentos, existente.id), novo=False, job=None)
        self._armazem.guardar_original(hash, formato, conteudo)
        documento = self._documentos.registrar(
            _nome(nome), formato, classe, hash, len(conteudo), self._relogio.agora(), descricao
        )
        self._documentos.vincular(documento.id, projeto_id)
        job = _enfileirar(self._fila, self._relogio, usuario, documento)
        return Envio(_exigir_documento(self._documentos, documento.id), novo=True, job=job)


class VincularDocumento:
    """Vincula vários documentos já enviados a um projeto; todos existem, ou nenhum entra."""

    def __init__(self, documentos: Documentos, catalogo: CatalogoProjetos):
        self._documentos = documentos
        self._catalogo = catalogo

    def __call__(self, usuario: Usuario, projeto_id: int, documento_ids: Sequence[int]) -> None:
        exigir_admin(usuario)
        _exigir_projeto(self._catalogo, projeto_id)
        for documento_id in documento_ids:
            _exigir_documento(self._documentos, documento_id)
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
        documento = _exigir_documento(self._documentos, documento_id)
        ultimo = _exigir_sem_remocao(self._fila, documento)
        self._documentos.atualizar_descricao(documento_id, _descricao(descricao))
        if ultimo is not None and ultimo.status is StatusJob.PENDENTE:
            return None
        return _enfileirar(self._fila, self._relogio, usuario, documento)


class EnviarVersao:
    """Versão nova do mesmo documento: id, nome, classe e vínculos ficam (SPEC-016).

    O original anterior fica no disco, para reproduzir consultas antigas (RNF03).
    """

    def __init__(self, documentos: Documentos, armazem: ArmazemDocumentos, fila: Fila, relogio: Relogio):
        self._documentos = documentos
        self._armazem = armazem
        self._fila = fila
        self._relogio = relogio

    def __call__(self, usuario: Usuario, documento_id: int, nome: str, conteudo: bytes) -> Envio:
        exigir_admin(usuario)
        documento = _exigir_documento(self._documentos, documento_id)
        _exigir_sem_remocao(self._fila, documento)
        formato = formato_do_arquivo(nome, conteudo)
        hash = hashlib.sha256(conteudo).hexdigest()
        if hash == documento.hash:
            raise ValueError(f"O arquivo é igual à versão atual de {documento.nome}")
        if (outro := self._documentos.por_hash(hash)) is not None:
            raise ValueError(f"Esse conteúdo já está guardado como {outro.nome}")
        self._armazem.guardar_original(hash, formato, conteudo)
        nova = self._documentos.registrar_versao(
            documento_id, formato, hash, len(conteudo), self._relogio.agora()
        )
        return Envio(nova, novo=False, job=_enfileirar(self._fila, self._relogio, usuario, nova))


class SolicitarRemocaoDocumento:
    """Pede ao worker para tirar o documento do índice, do catálogo e do disco (RF02)."""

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
        return _enfileirar(self._fila, self._relogio, usuario, documento, TipoJob.REMOCAO_DOCUMENTO)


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
        documento = _exigir_documento(self._documentos, documento_id)
        return self._armazem.ler_original(documento.hash, documento.formato)
