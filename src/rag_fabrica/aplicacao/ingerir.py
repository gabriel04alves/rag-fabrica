"""Caso de uso `ingerir`: código e documentação de um repositório no índice.

Só o worker chama este caso de uso, porque só o worker escreve no índice.
"""

import hashlib
import re
from collections import Counter

from rag_fabrica.aplicacao.chunking import JANELA_PADRAO, Janela, janelas
from rag_fabrica.aplicacao.selecao import classificar
from rag_fabrica.dominio import (
    Captura,
    Chunk,
    ClasseAtivo,
    Repositorio,
    RepositorioIndexado,
    TipoFonte,
)
from rag_fabrica.portas import Catalogo, Coletor, Embedder, IndiceVetorial, Relogio


def nome_colecao(repositorio: Repositorio, embedder: str, chunking: str) -> str:
    """Uma collection por repositório e configuração (ADR-0003).

    Trocar o embedding ou o chunking gera outro nome, e as configurações nunca
    se misturam numa collection.
    """
    slug = re.sub(r"[^a-z0-9]+", "-", f"{repositorio.owner}-{repositorio.nome}".lower())
    return f"repo-{slug.strip('-')}__{embedder}__{chunking}"


class Ingerir:
    def __init__(
        self,
        coletor: Coletor,
        embedder: Embedder,
        indice: IndiceVetorial,
        catalogo: Catalogo,
        relogio: Relogio,
        janela: Janela = JANELA_PADRAO,
    ):
        self._coletor = coletor
        self._embedder = embedder
        self._indice = indice
        self._catalogo = catalogo
        self._relogio = relogio
        self._janela = janela

    def __call__(self, repositorio: Repositorio) -> RepositorioIndexado:
        captura = self._coletor.capturar(repositorio)
        chunks = self._chunks(captura)
        if not chunks:
            raise ValueError(f"{repositorio.nome_completo}: nenhum arquivo ingerível")

        colecao = nome_colecao(repositorio, self._embedder.nome, self._janela.nome)
        vetores = self._embedder.embeddar_documentos([c.texto for c in chunks])
        self._indice.substituir(colecao, chunks, vetores)

        indexado = RepositorioIndexado(
            repositorio=repositorio,
            sha=captura.sha,
            colecao=colecao,
            chunks_por_classe=dict(Counter(c.classe for c in chunks)),
            ingerido_em=self._relogio.agora(),
        )
        self._catalogo.registrar_repositorio(indexado)
        return indexado

    def _chunks(self, captura: Captura) -> list[Chunk]:
        chunks = []
        for arquivo in captura.arquivos:
            classe = classificar(arquivo.caminho, arquivo.conteudo)
            if classe is None:
                continue
            hash_ativo = hashlib.sha256(arquivo.conteudo.encode("utf-8")).hexdigest()
            for inicio, fim, texto in janelas(arquivo.conteudo, self._janela):
                chunks.append(
                    Chunk(
                        repositorio=captura.repositorio,
                        caminho=arquivo.caminho,
                        classe=classe,
                        sha=captura.sha,
                        linha_inicial=inicio,
                        linha_final=fim,
                        texto=texto,
                        hash_ativo=hash_ativo,
                        tipo_fonte=(
                            TipoFonte.DOC
                            if classe is ClasseAtivo.DOCUMENTACAO
                            else TipoFonte.CODIGO
                        ),
                    )
                )
        return chunks
