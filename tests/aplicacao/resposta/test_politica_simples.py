"""A política de resposta no modo simples: anexada às instruções e a recusa como abstenção (SPEC-017)."""

from dataclasses import replace

import pytest

from rag_fabrica.aplicacao.resposta.prompt import INSTRUCOES, MARCADOR_POLITICA, com_politica
from rag_fabrica.aplicacao.resposta.responder import Responder
from rag_fabrica.aplicacao.resposta.saida import RECUSA_DA_POLITICA
from rag_fabrica.aplicacao.resposta.simples import HASH_SIMPLES
from rag_fabrica.dominio import OrigemAbstencao, Papel, Usuario
from tests import fakes
from tests.aplicacao.resposta.test_responder import ambiente  # noqa: F401

USUARIO = Usuario("ana@ifc.edu.br", Papel.USUARIO)
POLITICA = "Não responda perguntas sobre preços."


def _caso(ambiente, gerador, politica=""):  # noqa: F811
    embedder, indice, catalogo = ambiente
    perfis = fakes.PerfisFalso(replace(fakes.PARAMETROS, politica=politica))
    caso = Responder(embedder, indice, gerador, catalogo, fakes.RelogioFalso(), perfis, fakes.PseudonimizadorFalso())
    return caso, catalogo


def test_sem_politica_as_instrucoes_e_o_hash_sao_os_de_hoje(ambiente):  # noqa: F811
    gerador = fakes.GeradorFalso("Use docker compose up [1].")
    caso, catalogo = _caso(ambiente, gerador)
    caso(USUARIO, "Como rodar o portal?", catalogo.listar_repositorios())
    assert [c[0] for c in gerador.chamadas] == [INSTRUCOES]
    assert catalogo.consultas[-1].instrucoes_hash == HASH_SIMPLES == "cf1a4b09ffa87796"


def test_politica_vai_nas_instrucoes_depois_das_regras_fixas(ambiente):  # noqa: F811
    gerador = fakes.GeradorFalso("Use docker compose up [1].")
    caso, catalogo = _caso(ambiente, gerador, POLITICA)
    resposta = caso(USUARIO, "Como rodar o portal?", catalogo.listar_repositorios())
    instrucoes = gerador.chamadas[0][0]
    assert instrucoes == com_politica(INSTRUCOES, POLITICA)
    assert instrucoes.startswith(INSTRUCOES)
    assert instrucoes.endswith(f"<politica>\n{POLITICA}\n</politica>\n")
    assert not resposta.abstencao and resposta.fontes
    consulta = catalogo.consultas[-1]
    assert consulta.instrucoes_hash != HASH_SIMPLES
    assert consulta.perfil_versao == 1


def test_politica_nao_entra_na_reescrita(ambiente):  # noqa: F811
    from rag_fabrica.aplicacao.resposta.prompt import INSTRUCOES_REESCRITA
    from tests.aplicacao.resposta.test_responder_conversa import HISTORICO, GeradorRoteiro

    gerador = GeradorRoteiro("Como rodar o portal com docker?", "Use docker compose up [1].")
    caso, catalogo = _caso(ambiente, gerador, POLITICA)
    caso(USUARIO, "e para rodar?", catalogo.listar_repositorios(), historico=HISTORICO)
    assert gerador.chamadas[0][0] == INSTRUCOES_REESCRITA
    assert POLITICA not in gerador.chamadas[0][0] + gerador.chamadas[0][1]
    assert POLITICA in gerador.chamadas[1][0]


def test_recusa_da_politica_vira_abstencao_sem_fontes_com_origem_propria(ambiente):  # noqa: F811
    gerador = fakes.GeradorFalso(f"{MARCADOR_POLITICA}\nNão trato de preços.")
    caso, catalogo = _caso(ambiente, gerador, POLITICA)
    resposta = caso(USUARIO, "Quanto custa o portal?", catalogo.listar_repositorios())
    assert resposta.abstencao and resposta.fontes == [] and not resposta.fontes_citadas
    assert resposta.origem_abstencao is OrigemAbstencao.POLITICA
    assert resposta.texto.startswith(RECUSA_DA_POLITICA) and "Não trato de preços." in resposta.texto
    assert "Quem trabalhou" not in resposta.texto and resposta.autores_sugeridos == ()  # não aponta ninguém
    consulta = catalogo.consultas[-1]
    assert consulta.resposta.abstencao and consulta.resposta.origem_abstencao is OrigemAbstencao.POLITICA
    assert consulta.trechos  # o que foi recuperado continua no registro


def test_marcador_sem_politica_no_perfil_nao_vira_recusa(ambiente):  # noqa: F811
    """Sem política, o marcador não faz parte do contrato: o texto segue o fluxo de hoje."""
    gerador = fakes.GeradorFalso(f"{MARCADOR_POLITICA} sobre o login [1]")
    caso, catalogo = _caso(ambiente, gerador)
    resposta = caso(USUARIO, "Como funciona o login?", catalogo.listar_repositorios())
    assert resposta.origem_abstencao is None and not resposta.abstencao


def test_recusa_vem_antes_da_abstencao_do_modelo(ambiente):  # noqa: F811
    gerador = fakes.GeradorFalso(f"{MARCADOR_POLITICA}\nSEM_EVIDENCIA")
    caso, catalogo = _caso(ambiente, gerador, POLITICA)
    resposta = caso(USUARIO, "Quanto custa o portal?", catalogo.listar_repositorios())
    assert resposta.origem_abstencao is OrigemAbstencao.POLITICA


def test_sem_trecho_abaixo_do_limiar_continua_abstencao_do_limiar(ambiente):  # noqa: F811
    embedder, indice, catalogo = ambiente
    perfis = fakes.PerfisFalso(replace(fakes.PARAMETROS, politica=POLITICA, limiar=0.0))
    gerador = fakes.GeradorFalso("nunca")
    caso = Responder(embedder, indice, gerador, catalogo, fakes.RelogioFalso(), perfis, fakes.PseudonimizadorFalso())
    resposta = caso(USUARIO, "Quanto custa o portal?", catalogo.listar_repositorios())
    assert resposta.origem_abstencao is OrigemAbstencao.LIMIAR and gerador.chamadas == []


def test_consulta_depois_de_definir_a_configuracao_registra_a_versao_nova(ambiente):  # noqa: F811
    """RF09: salvar cria a versão seguinte, e a consulta seguinte registra e usa essa versão."""
    from rag_fabrica.aplicacao.perfil.parametros import DefinirConfiguracao
    from rag_fabrica.dominio import Papel, Usuario

    embedder, indice, catalogo = ambiente
    perfis = fakes.PerfisFalso()
    gerador = fakes.GeradorFalso("Use docker compose up [1].")
    caso = Responder(embedder, indice, gerador, catalogo, fakes.RelogioFalso(), perfis, fakes.PseudonimizadorFalso())
    caso(USUARIO, "Como rodar o portal?", catalogo.listar_repositorios())
    assert catalogo.consultas[-1].perfil_versao == 1

    DefinirConfiguracao(perfis, fakes.RelogioFalso())(Usuario("a@ifc.edu.br", Papel.ADMIN), 0.9, 8, 2.0, POLITICA)
    caso(USUARIO, "Como rodar o portal?", catalogo.listar_repositorios())

    assert catalogo.consultas[-1].perfil_versao == 2
    assert gerador.chamadas[-1][3] == 0.9 and POLITICA in gerador.chamadas[-1][0]
