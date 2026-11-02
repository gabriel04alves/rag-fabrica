"""Ferramentas de leitura do modo multiagente, executadas pelo núcleo (SPEC-039)."""

import math
import threading
from dataclasses import replace
from datetime import UTC, datetime

import pytest

from rag_fabrica.aplicacao.resposta.chamadas import Chamadas, OrcamentoEsgotado
from rag_fabrica.aplicacao.resposta.multiagente.ferramentas import Ferramentas, Fontes
from rag_fabrica.dominio import ClasseAtivo, Documento, FormatoDocumento, TipoFonte, Trecho
from rag_fabrica.dominio.resposta.agentes import PapelAgente, SituacaoEtapa
from rag_fabrica.portas import ModeloEscolhido
from tests import fakes
from tests.aplicacao.resposta.multiagente import mundo

PERGUNTA = "por que jwt no login token"


@pytest.fixture
def ambiente():
    embedder, indice = fakes.EmbedderFalso(), fakes.IndiceFalso()
    repositorio = mundo.indexar(indice, embedder)
    return Ferramentas(embedder, indice), [repositorio]


def _perfil(**campos):
    return fakes.PerfisFalso(replace(fakes.PARAMETROS, **campos)).ativo()


@pytest.mark.parametrize(
    ("papel", "tipos"),
    [
        (PapelAgente.CODIGO, {TipoFonte.CODIGO, TipoFonte.MAPA}),
        (PapelAgente.DOCUMENTACAO, {TipoFonte.DOC}),
        (PapelAgente.PORQUE, {TipoFonte.ISSUE, TipoFonte.COMMIT, TipoFonte.LINHA_DO_TEMPO}),
        (PapelAgente.AUTORIA, {TipoFonte.AUTORIA}),
    ],
)
def test_cada_especialista_busca_so_na_sua_classe(ambiente, papel, tipos):
    ferramentas, escopo = ambiente

    evidencia, _ = ferramentas.buscar(papel, PERGUNTA, escopo, [], _perfil())

    assert evidencia and {t.chunk.tipo_fonte for t in evidencia} == tipos
    assert {t.agente for t in evidencia} == {papel.value}


def test_busca_respeita_o_limiar_e_guarda_os_proximos(ambiente):
    ferramentas, escopo = ambiente

    evidencia, proximos = ferramentas.buscar(PapelAgente.PORQUE, PERGUNTA, escopo, [], _perfil(limiar=0.0))

    assert evidencia == []
    assert proximos and all(t.agente == "porque" for t in proximos)


def test_busca_respeita_o_top_k(ambiente):
    ferramentas, escopo = ambiente

    evidencia, _ = ferramentas.buscar(PapelAgente.PORQUE, PERGUNTA, escopo, [], _perfil(top_k=1))

    assert len(evidencia) == 1


def test_documentacao_busca_os_documentos_do_projeto():
    embedder, indice = fakes.EmbedderFalso(), fakes.IndiceFalso()
    repositorio = mundo.indexar(indice, embedder)
    manual = fakes.chunk_documento(3, "manual do login jwt token")
    outro = fakes.chunk_documento(4, "manual do login jwt token de outro projeto")
    colecao = "documentos__falso-64__janela-60-15"
    indice.gravar_documento(colecao, 3, [manual], embedder.embeddar_documentos([manual.texto]))
    indice.gravar_documento(colecao, 4, [outro], embedder.embeddar_documentos([outro.texto]))
    documento = Documento(
        id=3, nome="Manual.pdf", formato=FormatoDocumento.PDF, classe=ClasseAtivo.DOCUMENTACAO, hash="h",
        tamanho=1, enviado_em=datetime(2026, 1, 1, tzinfo=UTC), colecao=colecao,
        indexado_em=datetime(2026, 1, 1, tzinfo=UTC),
    )

    evidencia, _ = Ferramentas(embedder, indice).buscar(
        PapelAgente.DOCUMENTACAO, "login jwt token", [repositorio], [documento], _perfil()
    )

    assert manual in [t.chunk for t in evidencia]
    assert outro not in [t.chunk for t in evidencia]


def test_mapa_e_linha_do_tempo_vem_inteiros_e_fora_da_evidencia(ambiente):
    ferramentas, escopo = ambiente

    mapa = ferramentas.mapa(escopo)
    linha = ferramentas.linha_do_tempo(escopo)

    assert [t.chunk for t in mapa] == [mundo.MAPA]
    assert [t.chunk for t in linha] == [mundo.LINHA_1, mundo.LINHA_2]
    assert all(math.isnan(t.distancia) for t in mapa + linha)


def test_fontes_numeram_sem_repetir_chunk():
    fontes = Fontes()
    a, b, c = (Trecho(fakes.chunk(n, n), 0.1) for n in ("a.py", "b.py", "c.py"))

    assert fontes.acrescentar([replace(a, agente="codigo"), b]) == [(1, replace(a, agente="codigo")), (2, b)]
    assert fontes.acrescentar([replace(b, agente="porque"), c]) == [(2, b), (3, c)]
    assert [t.chunk for t in fontes.trechos] == [a.chunk, b.chunk, c.chunk]
    assert fontes.numero(c.chunk) == 3


def test_teto_de_chamadas_vale_entre_threads():
    chamadas = Chamadas(fakes.RelogioFalso(), teto=3)
    escolhido = ModeloEscolhido(fakes.GeradorFalso("ok"), "m", "p:m")
    esgotadas = []

    def chamar():
        try:
            chamadas.gerar(PapelAgente.CODIGO, escolhido, "i", "c", 0.0)
        except OrcamentoEsgotado:
            esgotadas.append(1)

    threads = [threading.Thread(target=chamar) for _ in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert chamadas.usadas == 3 and len(esgotadas) == 7
    situacoes = [e.situacao for e in chamadas.etapas]
    assert situacoes.count(SituacaoEtapa.OK) == 3 and situacoes.count(SituacaoEtapa.ORCAMENTO) == 7
    assert [e.ordem for e in chamadas.etapas] == list(range(1, 11))
    assert chamadas.restantes == 0
