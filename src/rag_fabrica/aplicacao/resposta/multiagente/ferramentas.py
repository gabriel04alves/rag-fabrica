"""Ferramentas de leitura do modo multiagente, executadas pelo núcleo (SPEC-039, ADR-0025).

O modelo não chama ferramenta: o plano as escolhe, e o núcleo as executa uma
vez. Todas só leem o índice; nenhuma escreve no Chroma nem chama o GitHub.
"""

import math
from collections.abc import Sequence
from dataclasses import replace

from rag_fabrica.aplicacao.resposta.recuperacao import buscar_nos_repositorios, com_mapa, juntar_trechos, por_colecao
from rag_fabrica.dominio import Chunk, Documento, Perfil, RepositorioIndexado, TipoFonte, Trecho
from rag_fabrica.dominio.resposta.agentes import ESPECIALIDADES, PapelAgente
from rag_fabrica.dominio.resposta.ramos import sem_ramo_no_texto
from rag_fabrica.portas import Embedder, IndiceVetorial


class Ferramentas:
    def __init__(self, embedder: Embedder, indice: IndiceVetorial):
        self._embedder = embedder
        self._indice = indice

    def buscar(
        self,
        papel: PapelAgente,
        subpergunta: str,
        escopo: Sequence[RepositorioIndexado],
        documentos: Sequence[Documento],
        perfil: Perfil,
        ramo: str | None = None,
    ) -> tuple[list[Trecho], list[Trecho]]:
        """A evidência da classe do especialista e os mais próximos dela, para a sugestão.

        Cada especialista tem as suas k vagas: a classe não disputa com as
        outras (o diagnóstico da consulta 54). O limiar e a junção são os do
        modo simples (RF14, RF06). Com `ramo`, os arquivos vêm só desse ramo e o
        citam (SPEC-044); sem ele, o em andamento só entra sem arquivo do
        principal ou da integração (SPEC-043).
        """
        k, limiar = perfil.parametros.top_k, perfil.parametros.limiar
        tipos = ESPECIALIDADES[papel]
        dos_repositorios = sorted(tipos - {TipoFonte.DOCUMENTO})
        vetor = self._embedder.embeddar_consulta(sem_ramo_no_texto(subpergunta, ramo) if ramo else subpergunta)
        todos = []
        if dos_repositorios:
            # Principal e integração primeiro, como no modo simples (SPEC-043).
            todos = buscar_nos_repositorios(self._indice, escopo, vetor, k, limiar, dos_repositorios, ramo)
        com_documentos = TipoFonte.DOCUMENTO in tipos and bool(documentos)
        if com_documentos:
            for colecao, ids in por_colecao(documentos).items():
                todos += self._indice.buscar(colecao, vetor, k, documentos=ids, tipos=[TipoFonte.DOCUMENTO])
        todos = [replace(t, agente=papel.value) for t in todos]
        origens = len(escopo) + (1 if com_documentos else 0)
        evidencia = juntar_trechos([t for t in todos if t.distancia <= limiar], k, origens)
        return evidencia, juntar_trechos(todos, k, origens)

    def mapa(self, escopo: Sequence[RepositorioIndexado], ramo: str | None = None) -> list[Trecho]:
        """O mapa de cada repositório do escopo. Contexto, não evidência (SPEC-038).

        O mapa é do ramo padrão: com outro ramo pedido, fica fora (SPEC-044).
        """
        return self._inteiro(com_mapa(escopo, ramo), TipoFonte.MAPA)

    def linha_do_tempo(self, escopo: Sequence[RepositorioIndexado]) -> list[Trecho]:
        """A linha do tempo inteira do escopo, em ordem de data (SPEC-025). Contexto, não evidência."""
        trechos = self._inteiro(escopo, TipoFonte.LINHA_DO_TEMPO)
        return sorted(trechos, key=lambda t: (t.chunk.data, t.chunk.linha_inicial))

    def _inteiro(self, escopo: Sequence[RepositorioIndexado], tipo: TipoFonte) -> list[Trecho]:
        # Sem distância: não veio da busca.
        return [
            Trecho(chunk, math.nan) for repositorio in escopo for chunk in self._indice.por_tipo(repositorio.colecao, tipo)
        ]


class Fontes:
    """O conjunto numerado de 1 a N de tudo que os agentes leram, sem repetir chunk.

    Agentes, compositor e verificador citam estes números, e o `com_fontes`
    renumera contra esta lista: nenhuma fonte fora dela vira link (RF12).
    """

    def __init__(self) -> None:
        self._trechos: list[Trecho] = []
        self._numeros: dict[Chunk, int] = {}

    @property
    def trechos(self) -> list[Trecho]:
        return list(self._trechos)

    def numero(self, chunk: Chunk) -> int:
        return self._numeros[chunk]

    def acrescentar(self, trechos: Sequence[Trecho]) -> list[tuple[int, Trecho]]:
        """O número de cada trecho; o chunk já numerado fica com o número e o trecho de antes."""
        numerados = []
        for trecho in trechos:
            if trecho.chunk not in self._numeros:
                self._trechos.append(trecho)
                self._numeros[trecho.chunk] = len(self._trechos)
            n = self._numeros[trecho.chunk]
            numerados.append((n, self._trechos[n - 1]))
        return numerados
