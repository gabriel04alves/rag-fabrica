"""Casos de uso do mapa de modelos no perfil versionado (SPEC-026: RF09, RF11, RNF05)."""

from dataclasses import replace

import pytest

from rag_fabrica.aplicacao.perfil.modelos import DefinirModelos, MapaDeModelos, SemearModelos
from rag_fabrica.dominio import AcessoNegado, MapaModelos, Papel, ProvedorGeracao, Usuario
from rag_fabrica.dominio.resposta.agentes import PapelAgente
from tests import fakes

ADMIN = Usuario("admin@ifc.edu.br", Papel.ADMIN)
USUARIO = Usuario("ana@ifc.edu.br", Papel.USUARIO)


def _provedores():
    gerador = fakes.GeradorFalso("ok")
    return fakes.ProvedoresFalsos({"p1:a": gerador, "p1:b": gerador, "local:m": gerador}, sem_chave={"p2": "P2_API_KEY"})


def test_mapa_de_modelos_mostra_todos_os_papeis_na_ordem_do_fluxo_e_os_provedores():
    perfis = fakes.PerfisFalso(replace(fakes.PARAMETROS, modelos=MapaModelos.de({PapelAgente.COMPOSITOR: ["p1:a", "p1:b"]})))

    visao = MapaDeModelos(perfis, _provedores())(ADMIN)

    assert visao.versao == 1 and visao.modelo_perfil == fakes.PARAMETROS.modelo
    assert [p for p, _ in visao.papeis] == list(PapelAgente)
    assert dict(visao.papeis)[PapelAgente.COMPOSITOR] == ("p1:a", "p1:b")
    assert dict(visao.papeis)[PapelAgente.RESPOSTA] == ()  # o modelo do perfil
    assert ProvedorGeracao("p2", "P2_API_KEY", False) in visao.provedores


def test_definir_modelos_cria_a_versao_seguinte_com_os_demais_parametros():
    perfis = fakes.PerfisFalso(replace(fakes.PARAMETROS, temperatura=0.7))

    nova = DefinirModelos(perfis, _provedores(), fakes.RelogioFalso())(
        ADMIN, {PapelAgente.COMPOSITOR: ["p1:b", "p1:a"], PapelAgente.RESPOSTA: [], PapelAgente.CODIGO: ["local:m"]}
    )

    assert nova.versao == 2 and perfis.ativo() == nova
    assert nova.parametros.temperatura == 0.7
    assert nova.parametros.modelos.como_dict() == {"codigo": ["local:m"], "compositor": ["p1:b", "p1:a"]}
    assert perfis.obter(1).parametros.modelos is None  # a versão anterior não muda


def test_definir_modelos_so_para_admin():
    perfis = fakes.PerfisFalso()
    with pytest.raises(AcessoNegado):
        DefinirModelos(perfis, _provedores(), fakes.RelogioFalso())(USUARIO, {PapelAgente.COMPOSITOR: ["p1:a"]})
    with pytest.raises(AcessoNegado):
        MapaDeModelos(perfis, _provedores())(USUARIO)
    assert len(perfis.versoes) == 1


def test_provedor_sem_chave_e_recusado_dizendo_a_variavel():
    perfis = fakes.PerfisFalso()
    with pytest.raises(ValueError, match="P2_API_KEY") as erro:
        DefinirModelos(perfis, _provedores(), fakes.RelogioFalso())(ADMIN, {PapelAgente.COMPOSITOR: ["p1:a", "p2:x"]})
    assert "compositor" in str(erro.value)
    assert len(perfis.versoes) == 1


def test_provedor_desconhecido_e_recusado_com_os_conhecidos():
    with pytest.raises(ValueError, match="p1, local, p2"):
        DefinirModelos(fakes.PerfisFalso(), _provedores(), fakes.RelogioFalso())(ADMIN, {PapelAgente.RESPOSTA: ["x:y"]})


def test_mapa_igual_ao_ativo_nao_cria_versao():
    perfis = fakes.PerfisFalso(replace(fakes.PARAMETROS, modelos=MapaModelos.de({PapelAgente.RESPOSTA: ["p1:a"]})))
    with pytest.raises(ValueError, match="iguais"):
        DefinirModelos(perfis, _provedores(), fakes.RelogioFalso())(ADMIN, {PapelAgente.RESPOSTA: [" P1:a "]})
    assert len(perfis.versoes) == 1


def test_esvaziar_o_mapa_guarda_um_mapa_vazio_e_nao_volta_a_semear():
    """Sem nenhum papel, vale o modelo do perfil em todos; a semente do `.env` não volta."""
    perfis = fakes.PerfisFalso(replace(fakes.PARAMETROS, modelos=MapaModelos.de({PapelAgente.RESPOSTA: ["p1:a"]})))

    vazia = DefinirModelos(perfis, _provedores(), fakes.RelogioFalso())(ADMIN, {PapelAgente.RESPOSTA: []})

    assert vazia.parametros.modelos == MapaModelos(())
    assert SemearModelos(perfis, fakes.RelogioFalso())({PapelAgente.RESPOSTA: ["p1:b"]}) == vazia


def test_semente_cria_uma_versao_com_o_mapa_do_env_uma_vez_so():
    perfis = fakes.PerfisFalso()
    semear = SemearModelos(perfis, fakes.RelogioFalso())

    semeada = semear({PapelAgente.ORQUESTRADOR: ["p1:a"]})
    assert semeada.versao == 2 and semeada.parametros.modelos.como_dict() == {"orquestrador": ["p1:a"]}

    # O `.env` mudou depois da semente: nada muda (o mapa é do perfil).
    assert semear({PapelAgente.ORQUESTRADOR: ["p1:b"]}) == semeada
    assert len(perfis.versoes) == 2


def test_semente_sem_cadeias_no_env_nao_cria_versao():
    perfis = fakes.PerfisFalso()
    assert SemearModelos(perfis, fakes.RelogioFalso())({}) == perfis.ativo()
    assert len(perfis.versoes) == 1
