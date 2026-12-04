"""A variante Base: uma chamada, sem índice nem mapa, com o primário do compositor (SPEC-057)."""

from dataclasses import replace

import pytest

from rag_fabrica.aplicacao.resposta.base import INSTRUCOES_BASE, hash_base
from rag_fabrica.aplicacao.resposta.responder import Responder
from rag_fabrica.dominio import MapaModelos, OrigemAbstencao, OrigemConsulta, Papel, Usuario
from rag_fabrica.dominio.resposta.agentes import ModoResposta, PapelAgente, Variante
from tests import fakes
from tests.aplicacao.resposta.multiagente import mundo

USUARIO = Usuario("ana@ifc.edu.br", Papel.USUARIO)


class IndiceQueNaoPodeSerLido(fakes.IndiceFalso):
    def buscar(self, *args, **kwargs):
        raise AssertionError("a Base não busca")

    def por_tipo(self, *args, **kwargs):
        raise AssertionError("a Base não lê o mapa nem a linha do tempo")


class EmbedderQueNaoEmbedda(fakes.EmbedderFalso):
    def embeddar_consulta(self, texto):
        raise AssertionError("a Base não embedda a pergunta")


def _caso(resposta="O Painel usa Django.", modo=ModoResposta.MULTIAGENTE, mapa=True):
    embedder, indice, catalogo = EmbedderQueNaoEmbedda(), IndiceQueNaoPodeSerLido(), fakes.CatalogoFalso()
    escopo = [mundo.indexar(indice, embedder)]
    primario, reserva, perfil_gerador = fakes.GeradorFalso(resposta), fakes.GeradorFalso("x"), fakes.GeradorFalso("y")
    cadeias = {PapelAgente.COMPOSITOR: ["groq:forte", "gemini:reserva"], PapelAgente.ORQUESTRADOR: ["groq:leve"]}
    parametros = replace(fakes.PARAMETROS, modelos=MapaModelos.de(cadeias) if mapa else None, temperatura=0.3)
    geradores = {"groq:forte": primario, "gemini:reserva": reserva, "groq:leve": fakes.GeradorFalso("z")}
    caso = Responder(
        embedder, indice, perfil_gerador, catalogo, fakes.RelogioFalso(), fakes.PerfisFalso(parametros),
        fakes.PseudonimizadorFalso(), modo=modo, provedores=fakes.ProvedoresFalsos(geradores), fallback=False,
    )
    return caso, catalogo, escopo, primario


@pytest.mark.parametrize("modo", [ModoResposta.MULTIAGENTE, ModoResposta.SIMPLES])
def test_base_gera_uma_vez_com_o_primario_do_compositor_sem_indice(modo):
    caso, catalogo, escopo, primario = _caso(modo=modo)
    resposta, consulta = caso.rastrear(
        USUARIO, "Que framework o backend do dev usa?", escopo,
        origem=OrigemConsulta.AVALIACAO, variante=Variante.SEM_INDICE,
    )
    [(instrucoes, conteudo, modelo, temperatura)] = primario.chamadas
    assert instrucoes == INSTRUCOES_BASE and modelo == "forte" and temperatura == 0.3
    assert "Que framework o backend do dev usa?" in conteudo and "<trecho" not in conteudo
    assert resposta.texto == "O Painel usa Django." and resposta.fontes == [] and not resposta.fontes_citadas
    assert consulta.modo == ModoResposta.BASE.value and consulta.instrucoes_hash == hash_base()
    assert consulta.trechos == [] and consulta.contexto == [] and consulta.notas == []
    assert consulta.ramo is None and [e.modelo for e in consulta.etapas] == ["groq:forte"]


def test_base_que_nao_sabe_se_abstem_pelo_modelo_sem_sugerir_autores():
    caso, _, escopo, _ = _caso("SEM_EVIDENCIA não conheço esse projeto.")
    resposta, consulta = caso.rastrear(USUARIO, "Quem fez o login?", escopo, variante=Variante.SEM_INDICE)
    assert resposta.abstencao and resposta.origem_abstencao is OrigemAbstencao.MODELO
    assert resposta.autores_sugeridos == ()


def test_base_exige_o_compositor_no_mapa_do_perfil():
    caso, _, escopo, _ = _caso(mapa=False)
    with pytest.raises(ValueError, match="compositor"):
        caso.rastrear(USUARIO, "?", escopo, variante=Variante.SEM_INDICE)


def test_variantes_do_dominio():
    assert Variante.SEM_INDICE.especialistas == () and not Variante.SEM_INDICE.com_indice
    assert PapelAgente.PORQUE not in Variante.SEM_RACIOCINIO.especialistas
    assert len(Variante.SEM_RACIOCINIO.especialistas) == 3 and not Variante.SEM_RACIOCINIO.linha_do_tempo
    assert Variante.COMPLETA.tipos_fora == frozenset() and Variante.COMPLETA.linha_do_tempo
