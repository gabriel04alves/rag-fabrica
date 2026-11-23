"""Origem, contexto fixo, notas e `rastrear` no registro da consulta (SPEC-057, RF16, RF19)."""

from dataclasses import replace

from rag_fabrica.aplicacao.resposta.responder import Responder
from rag_fabrica.dominio import OrigemConsulta, Papel, TipoFonte, Usuario
from rag_fabrica.dominio.resposta.agentes import ModoResposta
from tests import fakes
from tests.aplicacao.resposta.multiagente import mundo
from tests.aplicacao.resposta.multiagente.test_fluxo import RESPOSTAS, GeradorDosPapeis, plano

USUARIO = Usuario("ana@ifc.edu.br", Papel.USUARIO)


def _caso(modo, respostas=None, gerador=None, limiar=2.0):
    embedder, indice, catalogo = fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso()
    escopo = [mundo.indexar(indice, embedder)]
    gerador = gerador or GeradorDosPapeis(RESPOSTAS | (respostas or {}))
    caso = Responder(
        embedder, indice, gerador, catalogo, fakes.RelogioFalso(), fakes.PerfisFalso(replace(fakes.PARAMETROS, limiar=limiar)),
        fakes.PseudonimizadorFalso(), modo=modo, provedores=fakes.ProvedoresFalsos({}),
    )
    return caso, catalogo, escopo


def test_chat_por_padrao_e_rastrear_devolve_a_consulta_registrada():
    caso, catalogo, escopo = _caso(ModoResposta.MULTIAGENTE)
    resposta = caso(USUARIO, "Por que o login usa JWT?", escopo)
    assert catalogo.consultas[-1].origem is OrigemConsulta.CHAT
    rastreada, consulta = caso.rastrear(USUARIO, "Por que o login usa JWT?", escopo, origem=OrigemConsulta.AVALIACAO)
    assert consulta is catalogo.consultas[-1] and consulta.origem is OrigemConsulta.AVALIACAO
    assert rastreada.consulta_id == 2 and rastreada.texto == resposta.texto
    assert consulta.resposta.texto == rastreada.texto


def test_multiagente_guarda_mapa_e_linha_do_tempo_fora_dos_trechos():
    caso, catalogo, escopo = _caso(ModoResposta.MULTIAGENTE, {"orquestrador": plano("codigo", historico=True)})
    caso(USUARIO, "Qual o histórico do projeto?", escopo)
    consulta = catalogo.consultas[-1]
    tipos = [t.chunk.tipo_fonte for t in consulta.contexto]
    assert TipoFonte.MAPA in tipos and tipos.count(TipoFonte.LINHA_DO_TEMPO) == 2


def test_simples_guarda_o_mapa_como_contexto():
    gerador = fakes.GeradorFalso("O login fica em src/login.py [1].")
    caso, catalogo, escopo = _caso(ModoResposta.SIMPLES, gerador=gerador, limiar=0.3)
    caso(USUARIO, "def login token jwt autenticar usuario", escopo)
    consulta = catalogo.consultas[-1]
    assert consulta.trechos and [t.chunk.tipo_fonte for t in consulta.contexto] == [TipoFonte.MAPA]
    assert all(t.chunk.tipo_fonte is not TipoFonte.MAPA for t in consulta.trechos)


def test_nota_em_andamento_fica_registrada_a_parte():
    gerador = fakes.GeradorFalso("O login fica em src/login.py [1].")
    caso, catalogo, escopo = _caso(ModoResposta.SIMPLES, gerador=gerador)
    login = replace(mundo.CODIGO, em_andamento=True, ramo="feat-x", ramos=("feat-x",))
    caso._indice.substituir(mundo.COLECAO, [login], caso._embedder.embeddar_documentos([login.texto]))
    resposta = caso(USUARIO, "login jwt token", escopo)
    [nota] = catalogo.consultas[-1].notas
    assert "ramos em andamento" in nota and resposta.texto.endswith(nota)
