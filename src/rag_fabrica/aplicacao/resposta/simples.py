"""O modo simples do `responder`: uma busca e uma chamada (SPEC-001 a SPEC-038).

Sem trecho abaixo do limiar, o sistema se abstém sem chamar a resposta; com
trechos que não respondem, o modelo abre com o marcador, e a resposta vira
abstenção (RF14). O modo multiagente só usa esta estratégia na queda, quando o
plano falha (SPEC-039).
"""

import math
from collections.abc import Sequence

from rag_fabrica.aplicacao.resposta.estrategia import Pedido, Registro
from rag_fabrica.aplicacao.resposta.prompt import (
    INSTRUCOES,
    INSTRUCOES_REESCRITA,
    com_politica,
    hash_instrucoes,
    montar_conteudo,
)
from rag_fabrica.aplicacao.resposta.recuperacao import (
    abaixo_do_limiar,
    buscar_nos_repositorios,
    com_mapa,
    em_ordem_cronologica,
    juntar_trechos,
    por_colecao,
)
from rag_fabrica.aplicacao.resposta.saida import (
    RESPOSTA_SEM_TRECHOS,
    abstencao_do_modelo,
    com_fontes,
    recusa_da_politica,
)
from rag_fabrica.aplicacao.segredos import contem_segredo
from rag_fabrica.dominio import Documento, OrigemAbstencao, Perfil, RepositorioIndexado, Resposta, TipoFonte, Trecho
from rag_fabrica.dominio.resposta.agentes import PapelAgente
from rag_fabrica.dominio.resposta.depuracao import TipoEvento
from rag_fabrica.dominio.resposta.ramos import sem_ramo_no_texto
from rag_fabrica.portas import Embedder, IndiceVetorial

# O comportamento fixo do modo simples, para o registro de cada consulta (RNF03).
def hash_simples(politica: str = "") -> str:
    """Com política, entra a moldura; o texto é identificado pela versão do perfil (SPEC-017)."""
    return hash_instrucoes(INSTRUCOES_REESCRITA, INSTRUCOES, politica=politica)


HASH_SIMPLES = hash_simples()


class EstrategiaSimples:
    def __init__(self, embedder: Embedder, indice: IndiceVetorial):
        self._embedder = embedder
        self._indice = indice

    def __call__(self, pedido: Pedido, registro: Registro) -> Resposta:
        politica = pedido.perfil.parametros.politica
        registro.instrucoes_hash = hash_simples(politica)
        registro.trechos, registro.proximos = self.recuperar(
            pedido.busca, pedido.escopo, pedido.documentos, pedido.perfil, pedido.ramo, pedido.variante.tipos_fora
        )
        registro.avisar(
            TipoEvento.BUSCA, "Busca",
            detalhe=f"{pedido.busca} · {abaixo_do_limiar(registro.trechos, pedido.perfil)}",
            trechos=tuple(registro.trechos),
        )
        if not registro.trechos:
            return Resposta(
                RESPOSTA_SEM_TRECHOS,
                fontes=[],
                fontes_citadas=False,
                abstencao=True,
                origem_abstencao=OrigemAbstencao.LIMIAR,
            )
        # O registro fica na ordem da busca, que o MRR mede (SPEC-031).
        mapas = self.mapas(pedido.escopo, registro.trechos, pedido.ramo)
        registro.contexto = mapas  # contexto fixo, fora dos trechos (SPEC-057)
        if mapas:
            registro.avisar(TipoEvento.BUSCA, "Mapa do repositório", detalhe="contexto, não evidência", trechos=tuple(mapas))
        contexto = em_ordem_cronologica(registro.trechos) + mapas
        geracao = registro.chamadas.gerar(
            PapelAgente.RESPOSTA,
            pedido.modelo(PapelAgente.RESPOSTA),
            com_politica(INSTRUCOES, politica),
            montar_conteudo(
                pedido.busca,
                contexto,
                pedido.ramos_padrao,
                pedido.historico,
                segredo_na_pergunta=contem_segredo(pedido.pergunta),
                ramo=pedido.ramo,
            ),
            pedido.perfil.parametros.temperatura,
            trechos=len(registro.trechos),
        )
        # A recusa da política vem antes da falta de evidência; sem política, o marcador não vale.
        recusa = recusa_da_politica(geracao.texto) if politica else None
        return recusa or abstencao_do_modelo(geracao.texto) or com_fontes(geracao.texto, contexto, pedido.ramos_padrao)

    def mapas(
        self, escopo: Sequence[RepositorioIndexado], trechos: Sequence[Trecho], ramo: str | None = None
    ) -> list[Trecho]:
        """O mapa de cada repositório do escopo que a busca não trouxe (SPEC-038).

        Vai de antemão para o modelo situar a estrutura; não é evidência (a
        abstenção pelo limiar já passou) nem entra no registro da consulta, que
        mede a busca (RF19). Sem distância: não veio da busca. O mapa é do ramo
        padrão: com outro ramo pedido, fica fora, para o diagrama não misturar
        ramos (SPEC-044).
        """
        recuperados = {t.chunk for t in trechos}
        return [
            Trecho(chunk, math.nan)
            for repositorio in com_mapa(escopo, ramo)
            for chunk in self._indice.mapa(repositorio.colecao)
            if chunk not in recuperados
        ]

    def recuperar(
        self,
        pergunta: str,
        escopo: Sequence[RepositorioIndexado],
        documentos: Sequence[Documento],
        perfil: Perfil,
        ramo: str | None = None,
        fora: frozenset[TipoFonte] = frozenset(),
    ) -> tuple[list[Trecho], list[Trecho]]:
        """Os trechos abaixo do limiar e, para a sugestão de autores, os mais próximos de todos.

        Com `ramo`, os arquivos vêm só desse ramo e o citam (SPEC-044). Os tipos em
        `fora` não entram na busca: a variante sem raciocínio tira os da classe A3 (SPEC-057).
        """
        k, limiar = perfil.parametros.top_k, perfil.parametros.limiar
        # Com o filtro, o nome do ramo não vai ao embedding: o ramo já está na busca.
        vetor = self._embedder.embeddar_consulta(sem_ramo_no_texto(pergunta, ramo) if ramo else pergunta)
        # Top-k de cada collection; acima do limiar, o trecho não é evidência e
        # fica fora do contexto (RF14).
        tipos = sorted(set(TipoFonte) - fora - {TipoFonte.DOCUMENTO}) if fora else None
        todos = buscar_nos_repositorios(self._indice, escopo, vetor, k, limiar, tipos, ramo)
        # A collection de documentos é uma só; o filtro deixa só os do projeto.
        for colecao, ids in por_colecao(documentos).items():
            todos += self._indice.buscar(colecao, vetor, k, documentos=ids)
        origens = len(escopo) + (1 if documentos else 0)
        evidencia = juntar_trechos([t for t in todos if t.distancia <= limiar], k, origens)
        return evidencia, juntar_trechos(todos, k, origens)
