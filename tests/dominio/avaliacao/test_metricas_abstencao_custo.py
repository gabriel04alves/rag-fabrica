"""Abstenção correta por caso e origem, latência, chamadas e tokens por papel (SPEC-057)."""

import json
from dataclasses import replace

import pytest

from rag_fabrica.dominio.avaliacao import (
    Caso,
    Configuracao,
    EtapaGuardada,
    Saida,
    SituacaoSaida,
    caso,
    ler_golden,
    metricas_de_abstencao,
    metricas_de_custo,
)

R = "o/r"


def pergunta(id_, categoria="A1", **campos):
    abst = categoria == "abstencao"
    base = {
        "id": id_, "projeto": "P", "repositorios": [R], "categoria": categoria, "pergunta": "?",
        "resposta_referencia": "" if abst else "r",
        "ativos_referencia": [] if abst else [{"tipo": "mapa", "repositorio": R}],
    }
    return ler_golden([json.dumps(base | campos)])[0]


def saida(id_, config=Configuracao.AGENTICO, abstencao=False, origem=None, **campos):
    return Saida(id_, config, 1, SituacaoSaida.OK, "t", (R,), "P", abstencao=abstencao,
                 origem_abstencao=origem, **campos)


def test_esperado_prevalece_e_cruzado_pede_abstencao():
    fora = pergunta("f", "A3", ramo="x", esperado="fora_do_indice")
    assert caso(fora, Configuracao.AGENTICO) is Caso.FORA_DO_INDICE
    assert caso(fora, Configuracao.CRUZADO) is Caso.CRUZADO
    assert caso(pergunta("a", "abstencao"), Configuracao.BASE) is Caso.ABSTENCAO
    assert caso(pergunta("r"), Configuracao.SEM_A3) is Caso.RESPONDIVEL


def test_abstencao_correta_separada_pela_origem_sem_a_politica():
    perguntas = [pergunta(i, "abstencao") for i in ("a1", "a2", "a3", "a4")]
    saidas = {
        ("a1", Configuracao.AGENTICO): saida("a1", abstencao=True, origem="limiar"),
        ("a2", Configuracao.AGENTICO): saida("a2", abstencao=True, origem="modelo"),
        ("a3", Configuracao.AGENTICO): saida("a3"),
        ("a4", Configuracao.AGENTICO): saida("a4", abstencao=True, origem="politica"),
    }
    m = metricas_de_abstencao(perguntas, saidas)["agentico"]["abstencao"]
    assert (m.casos, m.corretas, m.politica) == (3, 2, 1)
    assert m.por_origem == {"limiar": 1, "modelo": 1} and m.taxa == pytest.approx(2 / 3)


def test_aviso_do_ramo_e_rotulo_em_andamento():
    fora = pergunta("f", "A3", ramo="x", esperado="fora_do_indice")
    andamento = pergunta("e", "A3", esperado="em_andamento")
    saidas = {
        ("f", Configuracao.AGENTICO): saida("f", ramo_situacao="fora_do_indice"),
        ("f", Configuracao.SEM_A3): saida("f", Configuracao.SEM_A3, ramo_situacao="no_ramo"),
        ("e", Configuracao.AGENTICO): saida("e", fontes_em_andamento=1),
        ("e", Configuracao.BASE): saida("e", Configuracao.BASE),
    }
    m = metricas_de_abstencao([fora, andamento], saidas)
    assert m["agentico"]["fora_do_indice"].corretas == 1 and m["sem-a3"]["fora_do_indice"].corretas == 0
    assert m["agentico"]["em_andamento"].taxa == 1 and m["base"]["em_andamento"].taxa == 0


def test_cruzado_e_abstencao_nas_respondiveis_ao_lado():
    r1, r2 = pergunta("r1"), pergunta("r2")
    saidas = {
        ("r1", Configuracao.CRUZADO): saida("r1", Configuracao.CRUZADO, abstencao=True, origem="limiar"),
        ("r2", Configuracao.CRUZADO): saida("r2", Configuracao.CRUZADO),
        ("r1", Configuracao.AGENTICO): saida("r1", abstencao=True, origem="modelo"),
        ("r2", Configuracao.AGENTICO): saida("r2"),
    }
    m = metricas_de_abstencao([r1, r2], saidas)
    assert m["cruzado"]["cruzado"].taxa == 0.5
    respondiveis = m["agentico"]["respondivel"]
    assert respondiveis.casos == 2 and respondiveis.corretas == 1  # uma se absteve sem precisar


def test_tentativa_pendente_ou_com_erro_nao_conta():
    p = pergunta("a", "abstencao")
    pendente = replace(saida("a", abstencao=True, origem="limiar"), situacao=SituacaoSaida.PENDENTE)
    assert metricas_de_abstencao([p], {("a", Configuracao.AGENTICO): pendente}) == {}


def test_latencia_chamadas_e_tokens_por_papel():
    etapas = (
        EtapaGuardada("orquestrador", "groq:leve", "ok", 100, 50, 10),
        EtapaGuardada("compositor", "groq:forte", "ok", 300, 500, 100),
    )
    saidas = [saida(f"p{i}", latencia_ms=1000 * i, etapas=etapas) for i in range(1, 21)]
    saidas.append(saida("b", Configuracao.BASE, latencia_ms=50,
                        etapas=(EtapaGuardada("resposta", "groq:forte", "ok", None, 20, 5),)))
    saidas.append(replace(saida("x", latencia_ms=99999), situacao=SituacaoSaida.ERRO))
    custo = metricas_de_custo(saidas)
    agentico = custo["agentico"]
    assert agentico.respostas == 20 and agentico.latencia_media_ms == pytest.approx(10500)
    assert agentico.latencia_p95_ms == 19000
    assert agentico.chamadas == {"compositor": 20, "orquestrador": 20} and agentico.chamadas_por_resposta == 2
    assert agentico.tokens_entrada["compositor"] == 10000 and agentico.tokens_saida["orquestrador"] == 200
    assert agentico.latencia_por_papel_ms == {"compositor": 300, "orquestrador": 100}
    assert custo["base"].chamadas == {"resposta": 1} and custo["base"].latencia_por_papel_ms == {}
