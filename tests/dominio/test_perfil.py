"""Perfil versionado (RF09, RNF03)."""

from datetime import UTC, datetime

import pytest

from rag_fabrica.dominio import Consulta, ParametrosPerfil, Perfil

PARAMETROS = ParametrosPerfil(modelo="gerador-x", temperatura=0.2, top_k=8, limiar=0.6)


def test_parametros_validos():
    perfil = Perfil(1, PARAMETROS, datetime(2026, 10, 19, tzinfo=UTC))
    assert perfil.parametros.top_k == 8


@pytest.mark.parametrize(
    "mudanca",
    [
        {"modelo": "  "},
        {"temperatura": -0.1},
        {"temperatura": 2.1},
        {"top_k": 0},
        {"limiar": -0.5},
        {"limiar": 2.5},
    ],
)
def test_parametros_fora_da_faixa_sao_recusados(mudanca):
    with pytest.raises(ValueError):
        ParametrosPerfil(**({"modelo": "m", "temperatura": 0.2, "top_k": 8, "limiar": 0.6} | mudanca))


def test_versao_comeca_em_um():
    with pytest.raises(ValueError):
        Perfil(0, PARAMETROS, datetime(2026, 10, 19, tzinfo=UTC))


def test_consulta_sem_erro_e_sem_resposta_por_padrao():
    consulta = Consulta(
        pergunta="p", repositorios=[], trechos=[], modelo="m", latencia_ms=1,
        criada_em=datetime(2026, 10, 19, tzinfo=UTC),
    )
    assert consulta.erro is None and consulta.resposta is None
    assert consulta.tokens_entrada is None and consulta.perfil_versao is None
