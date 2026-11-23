"""O que vai ao juiz e as médias com juiz (SPEC-057)."""

import json

import pytest

from rag_fabrica.dominio import TipoFonte
from rag_fabrica.dominio.avaliacao import (
    TOTAL,
    Configuracao,
    Julgamento,
    Metrica,
    Saida,
    SituacaoSaida,
    TrechoGuardado,
    central,
    itens_a_julgar,
    julgamentos_do_juiz,
    ler_golden,
    metricas_com_juiz,
)

R = "o/r"


def _golden():
    linhas = [
        {"id": "a3", "projeto": "P", "repositorios": [R], "categoria": "A3", "pergunta": "Por quê?",
         "resposta_referencia": "Pela issue 7.", "ativos_referencia": [{"tipo": "issue", "repositorio": R, "numero": 7}]},
        {"id": "ab", "projeto": "P", "repositorios": [R], "categoria": "abstencao", "pergunta": "Kubernetes?",
         "resposta_referencia": "", "ativos_referencia": []},
        {"id": "fo", "projeto": "P", "repositorios": [R], "categoria": "A3", "pergunta": "No ramo x?", "ramo": "x",
         "esperado": "fora_do_indice", "resposta_referencia": "Fora.",
         "ativos_referencia": [{"tipo": "issue", "repositorio": R, "numero": 1}]},
    ]
    return ler_golden([json.dumps(l) for l in linhas])


def _trecho(texto, tipo=TipoFonte.ISSUE):
    return TrechoGuardado(R, "issues/7", tipo, "raciocinio", 1, 2, texto, 0.1)


def _saida(pergunta, config, abstencao=False, texto="Pela issue 7 [1]. JWT é um token [geral]."):
    return Saida(pergunta, config, 1, SituacaoSaida.OK, "t", (R,), "P", texto=texto, abstencao=abstencao,
                 trechos=(_trecho("Issue 7: JWT"), _trecho("Issue 7: JWT")), contexto=(_trecho("Linha do tempo", TipoFonte.LINHA_DO_TEMPO),),
                 notas=())


def test_itens_da_fidelidade_e_da_correcao():
    saidas = {
        ("a3", Configuracao.AGENTICO): _saida("a3", Configuracao.AGENTICO),
        ("a3", Configuracao.BASE): _saida("a3", Configuracao.BASE),
        ("a3", Configuracao.CRUZADO): _saida("a3", Configuracao.CRUZADO, abstencao=True, texto="Não encontrei."),
        ("ab", Configuracao.AGENTICO): _saida("ab", Configuracao.AGENTICO, abstencao=True),
    }
    itens = {(i.pergunta, i.configuracao, i.metrica): i for i in itens_a_julgar(_golden(), saidas)}
    fid = itens[("a3", Configuracao.AGENTICO, Metrica.FIDELIDADE)]
    assert fid.resposta == "Pela issue 7 [1]." and fid.contextos == ("Issue 7: JWT", "Linha do tempo")
    assert fid.chamadas_previstas == 2 and fid.tratada.frases_gerais == 1
    correcao = itens[("a3", Configuracao.AGENTICO, Metrica.CORRECAO_FACTUAL)]
    assert "[geral]" in correcao.resposta and correcao.referencia == "Pela issue 7." and correcao.chamadas_previstas == 4
    assert ("a3", Configuracao.BASE, Metrica.FIDELIDADE) not in itens
    abstida = itens[("a3", Configuracao.CRUZADO, Metrica.CORRECAO_FACTUAL)]
    assert abstida.sem_juiz == 0.0 and abstida.chamadas_previstas == 0
    assert ("a3", Configuracao.CRUZADO, Metrica.FIDELIDADE) not in itens
    assert not any(k[0] == "ab" for k in itens)  # a de abstenção não tem referência


def test_chave_muda_com_a_resposta_ou_o_contexto():
    saida = _saida("a3", Configuracao.AGENTICO)
    [fid, _] = itens_a_julgar(_golden(), {("a3", Configuracao.AGENTICO): saida})
    from dataclasses import replace

    [outra, _] = itens_a_julgar(_golden(), {("a3", Configuracao.AGENTICO): replace(saida, texto="Outra [1].")})
    assert fid.chave != outra.chave


def _julgamento(chave, valor, juiz="g:j", sem_juiz=False, metrica=Metrica.FIDELIDADE, config=Configuracao.AGENTICO):
    return Julgamento(chave, "a3", config, metrica, valor, juiz, {"ragas": "0.4.3"}, "t", sem_juiz)


def test_medias_com_e_sem_as_abstencoes():
    saidas = {
        ("a3", Configuracao.AGENTICO): _saida("a3", Configuracao.AGENTICO),
        ("a3", Configuracao.SEM_A3): _saida("a3", Configuracao.SEM_A3, abstencao=True, texto="Não sei."),
    }
    itens = itens_a_julgar(_golden(), saidas)
    por = {(i.configuracao, i.metrica): i for i in itens}
    julgados = julgamentos_do_juiz([
        _julgamento(por[(Configuracao.AGENTICO, Metrica.FIDELIDADE)].chave, 0.9),
        _julgamento(por[(Configuracao.AGENTICO, Metrica.CORRECAO_FACTUAL)].chave, 0.6, metrica=Metrica.CORRECAO_FACTUAL),
        _julgamento(por[(Configuracao.SEM_A3, Metrica.CORRECAO_FACTUAL)].chave, 0.0, sem_juiz=True,
                    metrica=Metrica.CORRECAO_FACTUAL, config=Configuracao.SEM_A3),
    ])
    m = metricas_com_juiz(_golden(), itens, julgados)
    assert m["fidelidade"]["agentico"]["A3"].valor == pytest.approx(0.9)
    assert m["correcao_factual"]["sem-a3"][TOTAL].valor == 0.0
    assert "sem-a3" not in m["correcao_factual_respondidas"]
    assert m["correcao_factual_respondidas"]["agentico"][TOTAL].valor == pytest.approx(0.6)


def test_cache_usa_o_juiz_mais_recente():
    j1, j2 = _julgamento("k", 0.1, juiz="g:velho"), _julgamento("k", 0.9, juiz="g:novo")
    assert julgamentos_do_juiz([j1, j2])["k"].valor == 0.9
    assert julgamentos_do_juiz([j1, j2], "g:velho")["k"].valor == 0.1
    assert julgamentos_do_juiz([]) == {}


def test_resultado_central_sao_as_a3_sem_esperado():
    assert central(_golden()) == ["a3"]
