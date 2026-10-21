"""Casos de uso do perfil versionado (RF09, RF11)."""

from dataclasses import replace

import pytest

from rag_fabrica.aplicacao.perfil import CriarVersaoPerfil, SemearPerfil
from rag_fabrica.dominio import AcessoNegado, Papel, Usuario
from tests import fakes

ADMIN = Usuario("local", Papel.ADMIN)
USUARIO = Usuario("u1", Papel.USUARIO)


def test_semente_cria_a_versao_um_so_uma_vez():
    perfis = fakes.PerfisFalso(parametros=None)
    semear = SemearPerfil(perfis, fakes.RelogioFalso())
    assert semear(fakes.PARAMETROS).versao == 1
    outro = replace(fakes.PARAMETROS, temperatura=0.9)
    assert semear(outro).parametros == fakes.PARAMETROS
    assert len(perfis.listar()) == 1


def test_alterar_a_temperatura_cria_a_versao_seguinte():
    perfis = fakes.PerfisFalso()
    nova = CriarVersaoPerfil(perfis, fakes.RelogioFalso())(ADMIN, replace(fakes.PARAMETROS, temperatura=0.5))
    assert nova.versao == 2
    assert perfis.ativo() == nova
    assert perfis.listar()[0].parametros == fakes.PARAMETROS


def test_versao_igual_a_ativa_e_recusada():
    perfis = fakes.PerfisFalso()
    with pytest.raises(ValueError, match="iguais"):
        CriarVersaoPerfil(perfis, fakes.RelogioFalso())(ADMIN, fakes.PARAMETROS)
    assert len(perfis.listar()) == 1


def test_so_admin_cria_versao():
    perfis = fakes.PerfisFalso()
    with pytest.raises(AcessoNegado):
        CriarVersaoPerfil(perfis, fakes.RelogioFalso())(USUARIO, replace(fakes.PARAMETROS, top_k=4))
    assert len(perfis.listar()) == 1


def test_limiar_inicial_corta_o_fora_do_dominio_e_mantem_as_legitimas():
    """Calibrado na verificação da SPEC-007: legítimas até 0,371, bolo de cenoura a 0,420."""
    from rag_fabrica.aplicacao.perfil import parametros_iniciais

    limiar = parametros_iniciais("gerador-x").limiar
    assert 0.371 < limiar < 0.420
