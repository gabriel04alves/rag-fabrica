"""Perfil versionado (RF09, RNF03)."""

from datetime import UTC, datetime

import pytest

from rag_fabrica.dominio import Consulta, MapaModelos, OrigemAbstencao, ParametrosPerfil, Perfil
from rag_fabrica.dominio.resposta.agentes import PapelAgente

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


# Mapa de modelos por papel no perfil (SPEC-026, ADR-0028).


def test_mapa_guarda_a_cadeia_de_cada_papel_na_ordem_do_fluxo():
    mapa = MapaModelos.de(
        {
            PapelAgente.COMPOSITOR: ["p1:forte", " P2 : reserva "],
            PapelAgente.REESCRITA: ["p1:leve"],
        }
    )
    assert mapa.para(PapelAgente.COMPOSITOR) == ("p1:forte", "p2:reserva")
    assert mapa.para(PapelAgente.ORQUESTRADOR) is None
    # A ordem dos papéis é a do fluxo, para que o mesmo mapa seja igual de qualquer jeito que veio.
    assert [papel for papel, _ in mapa.cadeias] == [PapelAgente.REESCRITA, PapelAgente.COMPOSITOR]
    assert mapa == MapaModelos.de({PapelAgente.REESCRITA: ["p1:leve"], PapelAgente.COMPOSITOR: ["p1:forte", "p2:reserva"]})


def test_mapa_vai_e_volta_como_dicionario():
    mapa = MapaModelos.de({PapelAgente.RESPOSTA: ["p1:m"], PapelAgente.VERIFICADOR: ["p2:a", "p1:b"]})
    assert mapa.como_dict() == {"resposta": ["p1:m"], "verificador": ["p2:a", "p1:b"]}
    assert MapaModelos.de_dict(mapa.como_dict()) == mapa


def test_mapa_conhece_os_provedores_usados():
    mapa = MapaModelos.de({PapelAgente.RESPOSTA: ["p1:m"], PapelAgente.VERIFICADOR: ["p2:a", "p1:b"]})
    assert mapa.provedores() == {"p1", "p2"}


@pytest.mark.parametrize(
    "cadeias",
    [
        {PapelAgente.COMPOSITOR: []},
        {PapelAgente.COMPOSITOR: ["sem-provedor"]},
        {PapelAgente.COMPOSITOR: [":modelo"]},
        {PapelAgente.COMPOSITOR: ["provedor:"]},
        {PapelAgente.COMPOSITOR: ["p1:m", "P1:m"]},
    ],
)
def test_mapa_recusa_cadeia_vazia_mal_formada_ou_repetida(cadeias):
    with pytest.raises(ValueError):
        MapaModelos.de(cadeias)


def test_mapa_recusa_papel_repetido():
    with pytest.raises(ValueError, match="repetido"):
        MapaModelos(((PapelAgente.REESCRITA, ("p1:a",)), (PapelAgente.REESCRITA, ("p1:b",))))


def test_mapa_recusa_papel_desconhecido_no_dicionario():
    with pytest.raises(ValueError, match="papel"):
        MapaModelos.de_dict({"bibliotecario": ["p1:a"]})


def test_parametros_sem_mapa_por_padrao_e_com_mapa_quando_dado():
    assert PARAMETROS.modelos is None
    mapa = MapaModelos.de({PapelAgente.RESPOSTA: ["p1:m"]})
    assert ParametrosPerfil("m", 0.2, 8, 0.6, modelos=mapa).modelos == mapa


# Política de resposta no perfil (SPEC-017, RF10).


def test_politica_vazia_por_padrao():
    assert PARAMETROS.politica == ""


def test_politica_perde_os_espacos_das_pontas():
    parametros = ParametrosPerfil("m", 0.2, 8, 0.6, politica="  Não fale de preços.\n")
    assert parametros.politica == "Não fale de preços."


def test_politica_so_de_espacos_vira_vazia():
    assert ParametrosPerfil("m", 0.2, 8, 0.6, politica=" \n ").politica == ""


def test_politica_aceita_o_limite_e_recusa_acima_dele():
    assert len(ParametrosPerfil("m", 0.2, 8, 0.6, politica="a" * 2000).politica) == 2000
    with pytest.raises(ValueError, match="2000"):
        ParametrosPerfil("m", 0.2, 8, 0.6, politica="a" * 2001)


def test_origem_da_recusa_pela_politica():
    assert OrigemAbstencao.POLITICA.value == "politica"
