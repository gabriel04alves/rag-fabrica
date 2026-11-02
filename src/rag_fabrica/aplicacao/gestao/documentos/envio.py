"""Envio de um documento novo ou de uma versão nova: guarda o original e enfileira a indexação (RF04, SPEC-016)."""

import hashlib
from dataclasses import dataclass

from rag_fabrica.aplicacao.acesso import exigir_admin
from rag_fabrica.aplicacao.gestao.documentos.formato import formato_do_arquivo, nome_do_arquivo
from rag_fabrica.aplicacao.gestao.documentos.regras import (
    conferir_descricao,
    enfileirar,
    exigir_documento,
    exigir_projeto,
    exigir_sem_remocao,
)
from rag_fabrica.dominio import CLASSES_DE_DOCUMENTO, ClasseAtivo, Documento, Job, Usuario
from rag_fabrica.portas import ArmazemDocumentos, CatalogoProjetos, Documentos, Fila, Relogio


@dataclass(frozen=True)
class Envio:
    documento: Documento
    novo: bool  # falso quando o mesmo conteúdo já tinha sido enviado
    job: Job | None  # o job de indexação; nenhum para o documento repetido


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
        exigir_projeto(self._catalogo, projeto_id)
        if classe not in CLASSES_DE_DOCUMENTO:
            raise ValueError("A classe do documento é documentação (A2) ou atas e planos (A4)")
        descricao = conferir_descricao(descricao)
        formato = formato_do_arquivo(nome, conteudo)
        hash = hashlib.sha256(conteudo).hexdigest()
        if existente := self._documentos.por_hash(hash):
            # O mesmo conteúdo já está guardado: fica o primeiro, com seu nome e classe.
            self._documentos.vincular(existente.id, projeto_id)
            return Envio(exigir_documento(self._documentos, existente.id), novo=False, job=None)
        self._armazem.guardar_original(hash, formato, conteudo)
        documento = self._documentos.registrar(
            nome_do_arquivo(nome), formato, classe, hash, len(conteudo), self._relogio.agora(), descricao
        )
        self._documentos.vincular(documento.id, projeto_id)
        job = enfileirar(self._fila, self._relogio, usuario, documento)
        return Envio(exigir_documento(self._documentos, documento.id), novo=True, job=job)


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
        documento = exigir_documento(self._documentos, documento_id)
        exigir_sem_remocao(self._fila, documento)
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
        return Envio(nova, novo=False, job=enfileirar(self._fila, self._relogio, usuario, nova))
