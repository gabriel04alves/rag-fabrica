"""Caso de uso `ingerir`: código, documentação, issues, PRs e commits no índice.

Só o worker chama este caso de uso, porque só o worker escreve no índice. As
camadas seguem o ADR-0009: a coleta grava a camada bruta em disco; os ativos
da prata saem classificados e mascarados (`ativos.py`); o índice recebe os
chunks. Reprocessar refaz prata e índice só a partir do disco.
"""

import hashlib
import re
from collections import Counter

from rag_fabrica.aplicacao.ativos import montar_ativos
from rag_fabrica.aplicacao.chunking import JANELA_PADRAO, Janela, janelas_com_cabecalho
from rag_fabrica.dominio import Ativo, Chunk, Repositorio, RepositorioIndexado, ResultadoIngestao
from rag_fabrica.portas import (
    Catalogo,
    Coletor,
    Embedder,
    Historico,
    IndiceVetorial,
    Rastreador,
    Relogio,
)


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
        *,
        historico: Historico,
        rastreador: Rastreador,
        janela: Janela = JANELA_PADRAO,
    ):
        self._coletor = coletor
        self._embedder = embedder
        self._indice = indice
        self._catalogo = catalogo
        self._relogio = relogio
        self._historico = historico
        self._rastreador = rastreador
        self._janela = janela

    def __call__(self, repositorio: Repositorio, reprocessar: bool = False) -> ResultadoIngestao:
        """Com `reprocessar`, não chama a rede: lê clone e JSON da camada bruta."""
        atualizar = not reprocessar
        # As discussões vêm antes do clone: sem token, a falha chega antes do trabalho longo.
        discussoes = self._rastreador.discussoes(repositorio, atualizar=atualizar)
        captura = self._coletor.capturar(repositorio, atualizar=atualizar)
        mensagens = self._historico.mensagens(repositorio)

        ativos, segredos = montar_ativos(captura, discussoes, mensagens)
        chunks = [chunk for ativo in ativos for chunk in self._chunks(repositorio, ativo)]
        if not chunks:
            raise ValueError(f"{repositorio.nome_completo}: nenhum ativo ingerível")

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
        return ResultadoIngestao(
            indexado=indexado,
            ativos_por_classe=dict(Counter(a.classe for a in ativos)),
            ativos_por_tipo=dict(Counter(a.tipo_fonte for a in ativos)),
            segredos_mascarados=segredos,
            discussoes_truncadas=sum(not d.completa for d in discussoes),
            parametros_indice=self._indice.configuracao(colecao),
        )

    def _chunks(self, repositorio: Repositorio, ativo: Ativo) -> list[Chunk]:
        hash_ativo = hashlib.sha256(ativo.texto.encode("utf-8")).hexdigest()
        return [
            Chunk(
                repositorio=repositorio,
                caminho=ativo.caminho,
                classe=ativo.classe,
                sha=ativo.sha,
                linha_inicial=inicio,
                linha_final=fim,
                texto=texto,
                hash_ativo=hash_ativo,
                tipo_fonte=ativo.tipo_fonte,
            )
            for inicio, fim, texto in janelas_com_cabecalho(ativo.texto, self._janela, ativo.cabecalho)
        ]
