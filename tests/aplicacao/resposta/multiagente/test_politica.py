"""A política de resposta no modo multiagente: só quem escreve a resposta final a recebe (SPEC-017)."""

from rag_fabrica.aplicacao.resposta.multiagente.fluxo import TETO_CHAMADAS, hash_multiagente
from rag_fabrica.aplicacao.resposta.multiagente.prompts import instrucoes_compositor, instrucoes_sem_evidencia
from rag_fabrica.aplicacao.resposta.prompt import MARCADOR_POLITICA, com_politica
from rag_fabrica.aplicacao.resposta.saida import RECUSA_DA_POLITICA
from rag_fabrica.dominio import OrigemAbstencao
from rag_fabrica.dominio.resposta.agentes import Estilo
from tests.aplicacao.resposta.multiagente.test_fluxo import (
    USUARIO,
    _responder,
    mundo_indexado,  # noqa: F401
)

POLITICA = "Não responda perguntas sobre preços."
RECUSA = f"{MARCADOR_POLITICA}\nNão trato de preços."


def _instrucoes(gerador, papel):
    return next(c[0] for p, c in zip(gerador.papeis, gerador.chamadas, strict=True) if p == papel)


def test_sem_politica_o_hash_e_as_instrucoes_ficam_como_antes(mundo_indexado):  # noqa: F811
    caso, gerador, catalogo, escopo = _responder(mundo_indexado)
    caso(USUARIO, "Por que o login usa JWT?", escopo)
    assert _instrucoes(gerador, "compositor") == instrucoes_compositor(Estilo.DIDATICO)
    assert catalogo.consultas[-1].instrucoes_hash == hash_multiagente(Estilo.DIDATICO) == "f3791c558a1985dc"


def test_politica_vai_so_ao_compositor_depois_das_regras_fixas(mundo_indexado):  # noqa: F811
    caso, gerador, catalogo, escopo = _responder(mundo_indexado, politica=POLITICA)

    resposta = caso(USUARIO, "Por que o login usa JWT?", escopo)

    esperado = com_politica(instrucoes_compositor(Estilo.DIDATICO), POLITICA)
    assert _instrucoes(gerador, "compositor") == esperado
    assert esperado.startswith(instrucoes_compositor(Estilo.DIDATICO))
    for papel in ("orquestrador", "codigo", "porque", "verificador"):
        assert POLITICA not in _instrucoes(gerador, papel)
    assert not resposta.abstencao and resposta.fontes
    consulta = catalogo.consultas[-1]
    assert consulta.instrucoes_hash == hash_multiagente(Estilo.DIDATICO, POLITICA) != hash_multiagente(Estilo.DIDATICO)
    assert consulta.chamadas == 5


def test_recusa_do_compositor_vira_abstencao_sem_chamar_o_verificador(mundo_indexado):  # noqa: F811
    caso, gerador, catalogo, escopo = _responder(mundo_indexado, {"compositor": RECUSA}, politica=POLITICA)

    resposta = caso(USUARIO, "Quanto custa o login com JWT?", escopo)

    assert "verificador" not in gerador.papeis and gerador.papeis[-1] == "compositor"
    assert resposta.abstencao and resposta.origem_abstencao is OrigemAbstencao.POLITICA
    assert resposta.fontes == [] and not resposta.fontes_citadas
    assert resposta.texto.startswith(RECUSA_DA_POLITICA) and "Não trato de preços." in resposta.texto
    consulta = catalogo.consultas[-1]
    assert consulta.resposta.origem_abstencao is OrigemAbstencao.POLITICA
    assert consulta.veredito == "sem-verificacao" and consulta.chamadas == 4
    assert consulta.trechos  # a evidência recuperada continua registrada


def test_politica_vai_ao_compositor_sem_evidencia(mundo_indexado):  # noqa: F811
    caso, gerador, _, escopo = _responder(mundo_indexado, limiar=0.0, politica=POLITICA)

    resposta = caso(USUARIO, "O que é um serializer?", escopo)

    assert _instrucoes(gerador, "sem-evidencia") == com_politica(instrucoes_sem_evidencia(Estilo.DIDATICO), POLITICA)
    assert resposta.origem_abstencao is OrigemAbstencao.LIMIAR and "[geral]" in resposta.texto


def test_recusa_sem_evidencia_troca_o_ensinar_o_geral(mundo_indexado):  # noqa: F811
    caso, gerador, catalogo, escopo = _responder(
        mundo_indexado, {"sem-evidencia": RECUSA}, limiar=0.0, politica=POLITICA
    )

    resposta = caso(USUARIO, "Quanto custa um serializer?", escopo)

    assert resposta.abstencao and resposta.origem_abstencao is OrigemAbstencao.POLITICA
    assert "[geral]" not in resposta.texto and resposta.texto.startswith(RECUSA_DA_POLITICA)
    assert "Quem trabalhou" not in resposta.texto and resposta.autores_sugeridos == ()  # não aponta ninguém
    assert resposta.fontes == [] and catalogo.consultas[-1].chamadas == 2


def test_marcador_sem_politica_no_perfil_nao_vira_recusa(mundo_indexado):  # noqa: F811
    caso, _, _, escopo = _responder(mundo_indexado, {"compositor": RECUSA})
    resposta = caso(USUARIO, "Por que o login usa JWT?", escopo)
    assert resposta.origem_abstencao is None


def test_o_teto_de_chamadas_nao_muda_com_a_politica(mundo_indexado):  # noqa: F811
    caso, _, catalogo, escopo = _responder(mundo_indexado, politica=POLITICA)
    caso(USUARIO, "Por que o login usa JWT?", escopo)
    assert catalogo.consultas[-1].chamadas <= TETO_CHAMADAS


def test_no_modo_simples_por_falha_a_politica_tambem_vale(mundo_indexado):  # noqa: F811
    caso, gerador, _, escopo = _responder(
        mundo_indexado, {"orquestrador": "x", "simples": RECUSA}, politica=POLITICA
    )
    resposta = caso(USUARIO, "Quanto custa o login?", escopo)
    assert resposta.origem_abstencao is OrigemAbstencao.POLITICA
    assert POLITICA in _instrucoes(gerador, "simples")
