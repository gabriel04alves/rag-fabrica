"""As chamadas ao LLM de uma pergunta viram etapas do registro (SPEC-039)."""

import pytest

from rag_fabrica.aplicacao.chamadas import Chamadas
from rag_fabrica.dominio.agentes import Esforco, PapelAgente, SituacaoEtapa
from rag_fabrica.portas import ModeloEscolhido
from tests import fakes


def _escolhido(gerador):
    return ModeloEscolhido(gerador, "modelo-x", "prov:modelo-x")


def test_cada_chamada_vira_uma_etapa_com_modelo_tokens_e_latencia():
    gerador = fakes.GeradorFalso("ok")
    chamadas = Chamadas(fakes.RelogioFalso(passo=0.5))

    geracao = chamadas.gerar(PapelAgente.RESPOSTA, _escolhido(gerador), "i", "c", 0.2, trechos=3)

    assert geracao.texto == "ok"
    assert gerador.chamadas == [("i", "c", "modelo-x", 0.2)]
    [etapa] = chamadas.etapas
    assert (etapa.ordem, etapa.papel, etapa.esforco, etapa.modelo) == (1, PapelAgente.RESPOSTA, None, "prov:modelo-x")
    assert (etapa.situacao, etapa.tokens_entrada, etapa.tokens_saida, etapa.trechos) == (SituacaoEtapa.OK, 100, 20, 3)
    assert etapa.latencia_ms == 500
    assert chamadas.geracoes == [geracao] and chamadas.usadas == 1


def test_falha_vira_etapa_com_erro_e_segue_a_excecao():
    gerador = fakes.GeradorFalso("ok")
    gerador.erro = RuntimeError("cota")
    chamadas = Chamadas(fakes.RelogioFalso())

    with pytest.raises(RuntimeError):
        chamadas.gerar(PapelAgente.ORQUESTRADOR, _escolhido(gerador), "i", "c", 0.0, esforco=Esforco.LEVE)

    [etapa] = chamadas.etapas
    assert etapa.situacao is SituacaoEtapa.FALHA and etapa.erro == "RuntimeError: cota"
    assert etapa.esforco is Esforco.LEVE
    assert chamadas.geracoes == [] and chamadas.usadas == 1


def test_formato_json_so_vai_quando_pedido():
    gerador = fakes.GeradorFalso("{}")
    chamadas = Chamadas(fakes.RelogioFalso())

    chamadas.gerar(PapelAgente.ORQUESTRADOR, _escolhido(gerador), "i", "c", 0.0, formato_json=True)
    chamadas.gerar(PapelAgente.RESPOSTA, _escolhido(gerador), "i", "c", 0.0)

    assert gerador.formatos_json == [True, False]


def test_marcar_muda_a_situacao_da_etapa():
    chamadas = Chamadas(fakes.RelogioFalso())
    geracao = chamadas.gerar(PapelAgente.ORQUESTRADOR, _escolhido(fakes.GeradorFalso("x")), "i", "c", 0.0)

    chamadas.marcar(geracao, SituacaoEtapa.INVALIDA, "não é JSON")

    assert chamadas.etapas[0].situacao is SituacaoEtapa.INVALIDA
    assert chamadas.etapas[0].tokens_entrada == 100


def test_sem_relogio_a_etapa_fica_sem_latencia():
    chamadas = Chamadas()

    chamadas.gerar(PapelAgente.RESPOSTA, _escolhido(fakes.GeradorFalso("ok")), "i", "c", 0.0)

    assert chamadas.etapas[0].latencia_ms is None
