"""Casos de uso do worker: indexa e remove um documento enviado (RF04, RF18).

Só o worker chama, porque escreve no índice. Lê o original da camada bruta,
extrai as partes, mascara os segredos antes de gravar e de embeddar e troca os
chunks do documento na collection de documentos. O resultado vai para `jobs`,
só com contagens (RNF02). A descrição opcional vai no cabeçalho de cada chunk,
e a versão, no metadado (SPEC-016).
"""

import hashlib
from dataclasses import replace
from typing import Any

from rag_fabrica.aplicacao.ingestao.chunking import JANELA_PADRAO, Janela, janelas
from rag_fabrica.aplicacao.ingestao.colecoes import identificacao
from rag_fabrica.aplicacao.segredos import mascarar
from rag_fabrica.dominio import (
    Chunk,
    Documento,
    DocumentoSemTexto,
    FormatoDocumento,
    Parte,
    TipoFonte,
)
from rag_fabrica.portas import ArmazemDocumentos, Documentos, Embedder, Extrator, IndiceVetorial, Relogio

# O lote do adaptador e a cota gratuita por minuto, como na ingestão.
LOTE_EMBEDDING = 100


def nome_colecao_documentos(embedder: str, chunking: str = JANELA_PADRAO.nome) -> str:
    """Uma collection de documentos por configuração, como as dos repositórios (ADR-0003)."""
    return f"documentos__{embedder}__{chunking}"


class IndexarDocumento:
    def __init__(
        self,
        documentos: Documentos,
        armazem: ArmazemDocumentos,
        extrator: Extrator,
        embedder: Embedder,
        indice: IndiceVetorial,
        relogio: Relogio,
        janela: Janela = JANELA_PADRAO,
    ):
        self._documentos = documentos
        self._armazem = armazem
        self._extrator = extrator
        self._embedder = embedder
        self._indice = indice
        self._relogio = relogio
        self._janela = janela

    def __call__(self, documento_id: int) -> dict[str, Any]:
        documento = self._documentos.obter(documento_id)
        if documento is None:
            raise ValueError(f"Documento {documento_id} não existe")
        partes = self._extrator.extrair(
            documento.formato, self._armazem.ler_original(documento.hash, documento.formato)
        )
        if not any(p.texto.strip() for p in partes):
            raise DocumentoSemTexto(
                f"PDF sem camada de texto: {documento.nome} parece escaneado, e o OCR fica fora do escopo"
                if documento.formato is FormatoDocumento.PDF
                else f"{documento.nome} não tem texto"
            )
        segredos = 0
        mascaradas = []
        for parte in partes:
            texto, n = mascarar(parte.texto)
            titulo, m = mascarar(parte.titulo)
            segredos += n + m
            mascaradas.append(replace(parte, texto=texto, titulo=titulo))
        # A página do documento mostra só o texto mascarado (RF18).
        self._armazem.guardar_partes(documento.hash, mascaradas)

        chunks = [c for parte in mascaradas if parte.texto.strip() for c in self._chunks(documento, parte)]
        textos = list(dict.fromkeys(c.texto for c in chunks))
        vetores = []
        for inicio in range(0, len(textos), LOTE_EMBEDDING):
            vetores += self._embedder.embeddar_documentos(textos[inicio : inicio + LOTE_EMBEDDING])
        vetor_do_texto = dict(zip(textos, vetores, strict=True))

        colecao = nome_colecao_documentos(self._embedder.nome, self._janela.nome)
        self._indice.gravar_documento(colecao, documento.id, chunks, [vetor_do_texto[c.texto] for c in chunks])
        self._documentos.registrar_indexacao(
            documento.id, colecao, len(partes), len(chunks), self._relogio.agora()
        )
        return {
            "documento_id": documento.id,
            "versao": documento.versao,
            "colecao": colecao,
            "classe": documento.classe.value,
            "partes": len(partes),
            "partes_sem_texto": sum(not p.texto.strip() for p in partes),
            "chunks": len(chunks),
            "segredos_mascarados": segredos,
            "textos_embeddados": len(textos),
            "indice": self._indice.configuracao(colecao),
            "embedder": identificacao(self._embedder),
        }

    def _chunks(self, documento: Documento, parte: Parte) -> list[Chunk]:
        """Janelas da parte, todas abertas pelo nome e pelo rótulo da parte.

        O primeiro chunk também leva o cabeçalho: diferente de uma issue, a
        página não diz sozinha de que documento é. A descrição, já mascarada no
        envio, completa o que o texto da parte não diz.
        """
        cabecalho = f"{documento.nome} · {parte.rotulo}" if parte.rotulo else documento.nome
        if documento.descricao:
            cabecalho += f"\nDescrição: {documento.descricao}"
        menor = replace(self._janela, max_caracteres=self._janela.max_caracteres - len(cabecalho) - 1)
        hash_ativo = hashlib.sha256(parte.texto.encode("utf-8")).hexdigest()
        return [
            Chunk(
                repositorio=None,
                caminho=documento.nome,
                classe=documento.classe,
                sha="",
                linha_inicial=inicio,
                linha_final=fim,
                texto=f"{cabecalho}\n{texto}",
                hash_ativo=hash_ativo,
                tipo_fonte=TipoFonte.DOCUMENTO,
                documento_id=documento.id,
                documento=documento.nome,
                parte=parte.numero,
                rotulo_parte=parte.rotulo,
                documento_versao=documento.versao,
            )
            for inicio, fim, texto in janelas(parte.texto, menor)
        ]


class RemoverDocumento:
    """Tira o documento do índice, do catálogo e do disco, com todas as versões.

    Diferente do repositório, a camada bruta do documento também sai: o pedido
    de remover costuma vir de conteúdo que não devia estar lá.
    """

    def __init__(self, documentos: Documentos, armazem: ArmazemDocumentos, indice: IndiceVetorial):
        self._documentos = documentos
        self._armazem = armazem
        self._indice = indice

    def __call__(self, documento_id: int) -> dict[str, Any]:
        documento = self._documentos.obter(documento_id)
        if documento is None:
            return {"documento_id": documento_id, "removido": False, "versoes_apagadas": 0}
        if documento.colecao:
            self._indice.remover_documento(documento.colecao, documento.id)
        versoes = self._documentos.versoes(documento.id)
        for versao in versoes:
            self._armazem.apagar(versao.hash, versao.formato)
        self._documentos.remover(documento.id)
        return {"documento_id": documento.id, "removido": True, "versoes_apagadas": len(versoes)}
