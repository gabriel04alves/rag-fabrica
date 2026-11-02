"""As chamadas ao LLM de uma pergunta viram etapas do registro (SPEC-039)."""

import pytest

from rag_fabrica.aplicacao.resposta.chamadas import Chamadas
from rag_fabrica.dominio.resposta.agentes import Esforco, PapelAgente, SituacaoEtapa
from rag_fabrica.aplicacao.resposta.chamadas import OrcamentoEsgotado
from rag_fabrica.portas import CadeiaModelos, ModeloEscolhido, ProvedorIndisponivel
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


def test_modo_simples_registra_o_modo_o_hash_e_as_etapas():
    from rag_fabrica.aplicacao.resposta.responder import Responder
    from rag_fabrica.aplicacao.resposta.simples import HASH_SIMPLES
    from rag_fabrica.dominio import Papel, Usuario
    from tests.aplicacao.resposta.multiagente import mundo

    embedder, indice, catalogo = fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso()
    escopo = [mundo.indexar(indice, embedder)]
    caso = Responder(
        embedder, indice, fakes.GeradorFalso("ok [1]"), catalogo, fakes.RelogioFalso(),
        fakes.PerfisFalso(), fakes.PseudonimizadorFalso(),
    )

    caso(Usuario("a@ifc.edu.br", Papel.USUARIO), "login", escopo)

    consulta = catalogo.consultas[-1]
    assert (consulta.modo, consulta.instrucoes_hash, consulta.chamadas) == ("simples", HASH_SIMPLES, 1)
    assert [e.papel for e in consulta.etapas] == [PapelAgente.RESPOSTA]
    assert consulta.plano is None and consulta.veredito is None and consulta.marcas_gerais == 0


def _cadeia(*geradores):
    return CadeiaModelos(tuple(ModeloEscolhido(g, f"m{i}", f"prov:m{i}") for i, g in enumerate(geradores)))


def _sobrecarregado():
    gerador = fakes.GeradorFalso("não deveria")
    gerador.erro = ProvedorIndisponivel("prov respondeu 503 ao gerar com m0")
    return gerador


def test_sobrecarga_cai_para_o_proximo_modelo_da_cadeia():
    """SPEC-042: a tentativa que caiu vira etapa `sobrecarga`; a seguinte registra quem respondeu."""
    primeiro, segundo = _sobrecarregado(), fakes.GeradorFalso("ok")
    chamadas = Chamadas(fakes.RelogioFalso())

    geracao = chamadas.gerar(PapelAgente.COMPOSITOR, _cadeia(primeiro, segundo), "i", "c", 0.2, esforco=Esforco.FORTE)

    assert geracao.texto == "ok"
    caiu, respondeu = chamadas.etapas
    assert (caiu.ordem, caiu.modelo, caiu.situacao) == (1, "prov:m0", SituacaoEtapa.SOBRECARGA)
    assert "503" in caiu.erro
    assert (respondeu.ordem, respondeu.modelo, respondeu.situacao) == (2, "prov:m1", SituacaoEtapa.OK)
    assert respondeu.papel is PapelAgente.COMPOSITOR and respondeu.esforco is Esforco.FORTE
    assert chamadas.usadas == 2  # cada tentativa ocupa uma vaga do teto (ADR-0028)


def test_ultimo_da_cadeia_sobrecarregado_propaga_como_falha():
    chamadas = Chamadas(fakes.RelogioFalso())

    with pytest.raises(ProvedorIndisponivel):
        chamadas.gerar(PapelAgente.CODIGO, _cadeia(_sobrecarregado(), _sobrecarregado()), "i", "c", 0.2)

    assert [e.situacao for e in chamadas.etapas] == [SituacaoEtapa.SOBRECARGA, SituacaoEtapa.FALHA]


def test_erro_nao_temporario_nao_cai_para_o_proximo():
    quebrado, reserva = fakes.GeradorFalso("x"), fakes.GeradorFalso("ok")
    quebrado.erro = RuntimeError("400")
    chamadas = Chamadas(fakes.RelogioFalso())

    with pytest.raises(RuntimeError):
        chamadas.gerar(PapelAgente.CODIGO, _cadeia(quebrado, reserva), "i", "c", 0.2)

    assert reserva.chamadas == []
    assert [e.situacao for e in chamadas.etapas] == [SituacaoEtapa.FALHA]


def test_sem_fallback_so_o_primeiro_modelo_responde():
    """Modo avaliação: a sobrecarga propaga, para a rodada refazer com os mesmos modelos (RF19)."""
    reserva = fakes.GeradorFalso("ok")
    chamadas = Chamadas(fakes.RelogioFalso(), fallback=False)

    with pytest.raises(ProvedorIndisponivel):
        chamadas.gerar(PapelAgente.COMPOSITOR, _cadeia(_sobrecarregado(), reserva), "i", "c", 0.2)

    assert reserva.chamadas == []
    assert [e.situacao for e in chamadas.etapas] == [SituacaoEtapa.FALHA]


def test_teto_vale_para_as_tentativas_da_cadeia():
    reserva = fakes.GeradorFalso("ok")
    chamadas = Chamadas(fakes.RelogioFalso(), teto=1)

    with pytest.raises(OrcamentoEsgotado):
        chamadas.gerar(PapelAgente.COMPOSITOR, _cadeia(_sobrecarregado(), reserva), "i", "c", 0.2)

    assert reserva.chamadas == []
    assert [e.situacao for e in chamadas.etapas] == [SituacaoEtapa.SOBRECARGA, SituacaoEtapa.ORCAMENTO]
