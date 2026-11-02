"""Documentos enviados, armazenamento e extração em partes (RF04)."""

from collections.abc import Sequence
from datetime import datetime
from typing import Protocol, runtime_checkable

from rag_fabrica.dominio import (
    ClasseAtivo,
    Documento,
    FormatoDocumento,
    Parte,
    VersaoDocumento,
)


@runtime_checkable
class Documentos(Protocol):
    """As tabelas `documentos` e `documentos_projetos` (RF04)."""

    def registrar(
        self,
        nome: str,
        formato: FormatoDocumento,
        classe: ClasseAtivo,
        hash: str,
        tamanho: int,
        enviado_em: datetime,
        descricao: str = "",
    ) -> Documento:
        """Grava a versão 1. Levanta `ValueError` se já há documento com o hash."""
        ...

    def registrar_versao(
        self, documento_id: int, formato: FormatoDocumento, hash: str, tamanho: int, enviada_em: datetime
    ) -> Documento:
        """Versão seguinte do mesmo documento; id, nome, classe e vínculos ficam.

        Levanta `ValueError` se outro documento já tem o hash.
        """
        ...

    def versoes(self, documento_id: int) -> list[VersaoDocumento]:
        """Da primeira à atual."""
        ...

    def atualizar_descricao(self, documento_id: int, descricao: str) -> None: ...

    def remover(self, documento_id: int) -> None:
        """Apaga o documento, as versões e os vínculos."""
        ...

    def obter(self, documento_id: int) -> Documento | None: ...

    def por_hash(self, hash: str) -> Documento | None: ...

    def listar(self, projeto_id: int | None = None) -> list[Documento]:
        """Os do projeto, ou todos; em ordem de nome."""
        ...

    def vincular(self, documento_id: int, projeto_id: int) -> None:
        """Sem efeito se o vínculo já existe."""
        ...

    def desvincular(self, documento_id: int, projeto_id: int) -> None: ...

    def registrar_indexacao(
        self, documento_id: int, colecao: str, partes: int, chunks: int, em: datetime
    ) -> None: ...


@runtime_checkable
class ArmazemDocumentos(Protocol):
    """O original e as partes mascaradas, em disco, pelo hash (ADR-0009)."""

    def guardar_original(self, hash: str, formato: FormatoDocumento, conteudo: bytes) -> None: ...

    def ler_original(self, hash: str, formato: FormatoDocumento) -> bytes: ...

    def guardar_partes(self, hash: str, partes: Sequence[Parte]) -> None:
        """Só o texto já mascarado (RF18): é o que a página do documento mostra."""
        ...

    def ler_partes(self, hash: str) -> list[Parte]:
        """Vazio antes da indexação."""
        ...

    def apagar(self, hash: str, formato: FormatoDocumento) -> None:
        """Apaga o original e as partes desta versão; o que não existe já está apagado."""
        ...


@runtime_checkable
class Extrator(Protocol):
    """Texto de um documento, em partes: página do PDF, seção do DOCX e do Markdown."""

    def extrair(self, formato: FormatoDocumento, conteudo: bytes) -> list[Parte]:
        """Levanta `FormatoRecusado` se o arquivo não se lê no formato."""
        ...
