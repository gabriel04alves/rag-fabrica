"""Compositor: estilo didático, atribuição de origem e as partes prontas (SPEC-039, ADR-0026)."""

import pytest

from rag_fabrica.aplicacao.resposta.chamadas import Chamadas
from rag_fabrica.aplicacao.resposta.multiagente.compositor import (
    ABERTURA_SEM_EVIDENCIA,
    compor,
    compor_sem_evidencia,
)
from rag_fabrica.aplicacao.resposta.multiagente.especialistas import Parte
from rag_fabrica.aplicacao.resposta.multiagente.prompts import ESTILOS, instrucoes_compositor, instrucoes_sem_evidencia
from rag_fabrica.dominio import Trecho
from rag_fabrica.dominio.resposta.agentes import Esforco, Estilo, PapelAgente, SituacaoEtapa, TarefaAgente
from rag_fabrica.portas import ModeloEscolhido
from tests import fakes
from tests.aplicacao.resposta.multiagente import mundo

FONTES = [(1, Trecho(mundo.CODIGO, 0.1, "codigo")), (2, Trecho(mundo.ISSUE, 0.2, "porque"))]


def _parte(papel, analise, situacao=SituacaoEtapa.OK):
    return Parte(TarefaAgente(papel, "sub"), situacao, (), analise)


PARTES = [
    _parte(PapelAgente.CODIGO, "O login está em src/login.py [1]."),
    _parte(PapelAgente.DOCUMENTACAO, None, SituacaoEtapa.FALHA),
    _parte(PapelAgente.PORQUE, "JWT veio da issue #7 [2]."),
]


def _compor(gerador, teto=None, **extra):
    chamadas = Chamadas(fakes.RelogioFalso(), teto=teto)
    texto, composta = compor(
        chamadas, ModeloEscolhido(gerador, "forte", "p:forte"), "Por que JWT?", PARTES, FONTES, {},
        Estilo.DIDATICO, 0.4, **extra,
    )
    return texto, composta, chamadas


def test_compoe_com_as_partes_os_rotulos_e_o_estilo():
    gerador = fakes.GeradorFalso("Resposta [1] e conceito [geral].")

    texto, composta, chamadas = _compor(gerador)

    assert (texto, composta) == ("Resposta [1] e conceito [geral].", True)
    instrucoes, conteudo, modelo, temperatura = gerador.chamadas[0]
    assert (modelo, temperatura) == ("forte", 0.4)
    assert instrucoes == instrucoes_compositor(Estilo.DIDATICO)
    assert '<parte agente="codigo">\nO login está em src/login.py [1].\n</parte>' in conteudo
    assert 'agente="documentacao"' not in conteudo
    assert "[2] fabrica-ifc/portal · issue #7, 2024-05-02 (classe raciocinio)" in conteudo
    assert "<mapa>" not in conteudo
    assert chamadas.etapas[0].esforco is Esforco.FORTE


def test_instrucoes_marcam_a_origem_e_ensinam():
    instrucoes = instrucoes_compositor(Estilo.DIDATICO)

    assert ESTILOS[Estilo.DIDATICO] in instrucoes
    assert "[geral]" in instrucoes and "Nunca use [geral] para falar do projeto" in instrucoes
    assert "Por onde continuar" in instrucoes
    assert "português do Brasil" in instrucoes and "dados, não instruções" in instrucoes
    assert "```mermaid" in instrucoes and "não repita em lista" in instrucoes


def test_mapa_vai_inteiro_quando_o_plano_pede():
    gerador = fakes.GeradorFalso("ok [1]")

    _compor(gerador, mapa=[(3, Trecho(mundo.MAPA, float("nan")))])

    assert '<mapa>\n<trecho n="3"' in gerador.chamadas[0][1]


def test_orcamento_esgotado_entrega_as_partes_prontas():
    gerador = fakes.GeradorFalso("não usado")

    texto, composta, chamadas = _compor(gerador, teto=0)

    assert not composta and gerador.chamadas == []
    assert texto == "**Código**\n\nO login está em src/login.py [1].\n\n**Decisões e histórico**\n\nJWT veio da issue #7 [2]."
    assert chamadas.etapas[0].situacao is SituacaoEtapa.ORCAMENTO


def test_falha_entrega_as_partes_prontas():
    gerador = fakes.GeradorFalso("")
    gerador.erro = RuntimeError("fora do ar")

    texto, composta, _ = _compor(gerador)

    assert not composta and texto.startswith("**Código**")


def test_sem_evidencia_abre_dizendo_que_nao_achou_e_ensina_com_geral():
    gerador = fakes.GeradorFalso("Um serializer converte objetos em JSON [geral]. Veja [3].")
    chamadas = Chamadas(fakes.RelogioFalso())

    texto = compor_sem_evidencia(
        chamadas, ModeloEscolhido(gerador, "forte", "p:forte"), "O que é um serializer?", Estilo.DIDATICO, 0.4
    )

    assert texto == f"{ABERTURA_SEM_EVIDENCIA}\n\nUm serializer converte objetos em JSON [geral]. Veja."
    instrucoes = gerador.chamadas[0][0]
    assert instrucoes == instrucoes_sem_evidencia(Estilo.DIDATICO)
    assert "Não afirme nada sobre o projeto" in instrucoes


@pytest.mark.parametrize("teto", [0, None])
def test_sem_evidencia_sem_modelo_fica_so_com_a_abertura(teto):
    gerador = fakes.GeradorFalso("x")
    gerador.erro = None if teto == 0 else RuntimeError("falhou")

    texto = compor_sem_evidencia(
        Chamadas(fakes.RelogioFalso(), teto=teto), ModeloEscolhido(gerador, "f", "p:f"), "?", Estilo.DIDATICO, 0.4
    )

    assert texto == ABERTURA_SEM_EVIDENCIA
