"""Casos de uso do perfil versionado (RF09, RF11)."""

from dataclasses import replace

import pytest

from rag_fabrica.aplicacao.perfil.parametros import CriarVersaoPerfil, SemearPerfil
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
    from rag_fabrica.aplicacao.perfil.parametros import parametros_iniciais

    limiar = parametros_iniciais("gerador-x").limiar
    assert 0.371 < limiar < 0.420


# Configuração da resposta: temperatura, top-k, limiar e política (SPEC-017: RF09, RF10, RF11, RNF05).

from rag_fabrica.aplicacao.perfil.parametros import ConfiguracaoResposta, DefinirConfiguracao  # noqa: E402
from rag_fabrica.dominio import MapaModelos, ProvedorGeracao  # noqa: E402
from rag_fabrica.dominio.resposta.agentes import PapelAgente  # noqa: E402

MAPA = MapaModelos.de({PapelAgente.COMPOSITOR: ["p1:forte", "p2:reserva"]})


def _provedores():
    gerador = fakes.GeradorFalso("ok")
    return fakes.ProvedoresFalsos({"p1:a": gerador}, sem_chave={"p2": "P2_API_KEY"})


def test_configuracao_mostra_os_parametros_o_modelo_e_se_a_chave_existe():
    perfis = fakes.PerfisFalso(replace(fakes.PARAMETROS, modelos=MAPA, politica="Sem preços."))

    visao = ConfiguracaoResposta(perfis, _provedores())(ADMIN)

    assert (visao.versao, visao.modelo_perfil) == (1, fakes.PARAMETROS.modelo)
    assert (visao.temperatura, visao.top_k, visao.limiar) == (0.2, 8, 2.0)
    assert visao.politica == "Sem preços."
    assert ProvedorGeracao("p2", "P2_API_KEY", False) in visao.provedores
    assert all(not hasattr(p, "valor") for p in visao.provedores)  # a chave nunca (RNF05)


def test_definir_configuracao_cria_a_versao_seguinte_e_mantem_o_modelo_e_o_mapa():
    perfis = fakes.PerfisFalso(replace(fakes.PARAMETROS, modelos=MAPA))

    nova = DefinirConfiguracao(perfis, fakes.RelogioFalso())(ADMIN, 0.5, 5, 0.3, "  Sem preços.  ")

    assert nova.versao == 2 and perfis.ativo() == nova
    assert (nova.parametros.temperatura, nova.parametros.top_k, nova.parametros.limiar) == (0.5, 5, 0.3)
    assert nova.parametros.politica == "Sem preços."
    assert nova.parametros.modelo == fakes.PARAMETROS.modelo and nova.parametros.modelos == MAPA
    assert perfis.obter(1).parametros.politica == ""  # a versão anterior não muda


def test_definir_configuracao_recusa_parametros_iguais_aos_da_ativa():
    perfis = fakes.PerfisFalso()
    p = fakes.PARAMETROS
    with pytest.raises(ValueError, match="iguais"):
        DefinirConfiguracao(perfis, fakes.RelogioFalso())(ADMIN, p.temperatura, p.top_k, p.limiar, "")
    assert len(perfis.listar()) == 1


@pytest.mark.parametrize(
    "mudanca",
    [{"temperatura": 2.5}, {"top_k": 0}, {"limiar": 3.0}, {"politica": "a" * 2001}],
)
def test_definir_configuracao_recusa_valor_fora_da_faixa(mudanca):
    perfis = fakes.PerfisFalso()
    argumentos = {"temperatura": 0.5, "top_k": 5, "limiar": 0.3, "politica": ""} | mudanca
    with pytest.raises(ValueError):
        DefinirConfiguracao(perfis, fakes.RelogioFalso())(ADMIN, **argumentos)
    assert len(perfis.listar()) == 1


def test_politica_com_segredo_e_recusada_sem_repeti_lo():
    perfis = fakes.PerfisFalso()
    segredo = "ghp_abcdefghijklmnopqrstuvwxyz0123456789"
    with pytest.raises(ValueError, match="segredo") as erro:
        DefinirConfiguracao(perfis, fakes.RelogioFalso())(ADMIN, 0.5, 5, 0.3, f"Use o token {segredo}.")
    assert segredo not in str(erro.value)
    assert len(perfis.listar()) == 1


def test_configuracao_so_para_admin():
    perfis = fakes.PerfisFalso()
    with pytest.raises(AcessoNegado):
        DefinirConfiguracao(perfis, fakes.RelogioFalso())(USUARIO, 0.5, 5, 0.3, "")
    with pytest.raises(AcessoNegado):
        ConfiguracaoResposta(perfis, _provedores())(USUARIO)
    assert len(perfis.listar()) == 1
