"""O modo desenvolvedor: o rastro de cada passo de uma pergunta, só para admin (SPEC-039)."""

import pytest

from rag_fabrica.aplicacao.chamadas import Chamadas
from rag_fabrica.dominio.agentes import PapelAgente, SituacaoEtapa
from rag_fabrica.dominio.depuracao import TipoEvento
from rag_fabrica.portas import ModeloEscolhido
from tests import fakes

TOKEN = "ghp_" + "a1B2c3D4e5" * 3 + "f6G7h8"


def _escolhido(gerador):
    return ModeloEscolhido(gerador, "modelo-x", "prov:modelo-x")


def test_cada_chamada_avisa_o_observador_com_entrada_saida_e_etapa():
    observador = fakes.ObservadorFalso()
    chamadas = Chamadas(fakes.RelogioFalso(passo=0.5), observador=observador)

    chamadas.gerar(PapelAgente.ORQUESTRADOR, _escolhido(fakes.GeradorFalso("{}")), "instr", "conteudo", 0.0)

    [evento] = observador.eventos
    assert evento.tipo is TipoEvento.CHAMADA and evento.papel is PapelAgente.ORQUESTRADOR
    assert (evento.instrucoes, evento.entrada, evento.saida) == ("instr", "conteudo", "{}")
    assert evento.etapa == chamadas.etapas[0]
    assert evento.etapa.latencia_ms == 500 and evento.etapa.modelo == "prov:modelo-x"


def test_entrada_e_saida_saem_com_os_segredos_mascarados():
    observador = fakes.ObservadorFalso()
    chamadas = Chamadas(observador=observador)

    chamadas.gerar(PapelAgente.RESPOSTA, _escolhido(fakes.GeradorFalso(f"o token é {TOKEN}")), "i", TOKEN, 0.0)

    [evento] = observador.eventos
    assert TOKEN not in evento.entrada and TOKEN not in evento.saida


def test_falha_e_orcamento_tambem_avisam():
    observador = fakes.ObservadorFalso()
    gerador = fakes.GeradorFalso("ok")
    gerador.erro = RuntimeError("cota")
    chamadas = Chamadas(fakes.RelogioFalso(), teto=1, observador=observador)

    with pytest.raises(RuntimeError):
        chamadas.gerar(PapelAgente.ORQUESTRADOR, _escolhido(gerador), "i", "c", 0.0)
    with pytest.raises(Exception):
        chamadas.gerar(PapelAgente.COMPOSITOR, _escolhido(gerador), "i", "c", 0.0)

    situacoes = [e.etapa.situacao for e in observador.eventos]
    assert situacoes == [SituacaoEtapa.FALHA, SituacaoEtapa.ORCAMENTO]
    assert observador.eventos[0].saida == "" and "cota" in observador.eventos[0].etapa.erro


def test_observador_que_falha_nao_muda_a_chamada():
    chamadas = Chamadas(observador=fakes.ObservadorFalso(erro=RuntimeError("painel")))

    geracao = chamadas.gerar(PapelAgente.RESPOSTA, _escolhido(fakes.GeradorFalso("ok")), "i", "c", 0.0)

    assert geracao.texto == "ok" and chamadas.etapas[0].situacao is SituacaoEtapa.OK
