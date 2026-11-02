"""Feedback nas respostas: voto ligado à consulta e dono conferido no núcleo (RF17)."""

from datetime import UTC, datetime

import pytest

from rag_fabrica.aplicacao.chat.feedback import AvaliarResposta, FeedbackDaConversa
from rag_fabrica.dominio import (
    TAMANHO_COMENTARIO,
    AcessoNegado,
    Consulta,
    Feedback,
    Papel,
    Repositorio,
    Resposta,
    Usuario,
    Voto,
)
from tests import fakes

ANA = Usuario("ana@ifc.edu.br", Papel.USUARIO)
BETO = Usuario("beto@ifc.edu.br", Papel.ADMIN)
QUANDO = datetime(2026, 10, 21, tzinfo=UTC)
REPO = Repositorio("fabrica-ifc", "portal")
TOKEN = "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"


@pytest.fixture
def mundo():
    catalogo, conversas = fakes.CatalogoFalso(), fakes.ConversasFalsas()
    pseudo = fakes.PseudonimizadorFalso()
    conversa = conversas.criar(pseudo.pseudonimo(ANA.id), 1, "Portal", (REPO,), "login", QUANDO)
    for _ in range(2):
        catalogo.registrar_consulta(
            Consulta(
                "Onde fica o login?", [REPO.nome_completo], [], "m", 1, QUANDO,
                usuario=pseudo.pseudonimo(ANA.id), resposta=Resposta("Em auth.", []), conversa_id=conversa.id,
            )
        )
    feedbacks = fakes.FeedbacksFalsos(catalogo)
    return {
        "feedbacks": feedbacks,
        "conversa": conversa,
        "pseudo": pseudo,
        "avaliar": AvaliarResposta(feedbacks, pseudo, fakes.RelogioFalso()),
        "da_conversa": FeedbackDaConversa(feedbacks, conversas, pseudo),
    }


def test_voto_fica_ligado_a_consulta_com_o_pseudonimo(mundo):
    mundo["avaliar"](ANA, 1, Voto.POSITIVO)
    feedback = mundo["feedbacks"].por_consulta[1]
    assert (feedback.consulta_id, feedback.voto, feedback.comentario) == (1, Voto.POSITIVO, "")
    assert feedback.usuario == mundo["pseudo"].pseudonimo(ANA.id)
    assert ANA.id not in feedback.usuario


def test_votar_de_novo_troca_o_voto_e_o_comentario(mundo):
    mundo["avaliar"](ANA, 1, Voto.POSITIVO)
    mundo["avaliar"](ANA, 1, Voto.NEGATIVO, "faltou a fonte do front")
    assert len(mundo["feedbacks"].por_consulta) == 1
    feedback = mundo["feedbacks"].por_consulta[1]
    assert (feedback.voto, feedback.comentario) == (Voto.NEGATIVO, "faltou a fonte do front")


def test_desmarcar_retira_o_voto_e_o_comentario(mundo):
    mundo["avaliar"](ANA, 1, Voto.POSITIVO, "boa")
    mundo["avaliar"](ANA, 1, None)
    assert mundo["feedbacks"].por_consulta == {}


def test_so_quem_perguntou_avalia(mundo):
    with pytest.raises(AcessoNegado):
        mundo["avaliar"](BETO, 1, Voto.NEGATIVO)
    with pytest.raises(AcessoNegado):
        mundo["avaliar"](BETO, 1, None)
    with pytest.raises(ValueError):
        mundo["avaliar"](ANA, 99, Voto.POSITIVO)
    assert mundo["feedbacks"].por_consulta == {}


def test_comentario_sai_com_os_segredos_mascarados(mundo):
    mundo["avaliar"](ANA, 1, Voto.NEGATIVO, f"  o token {TOKEN} apareceu  ")
    comentario = mundo["feedbacks"].por_consulta[1].comentario
    assert TOKEN not in comentario
    assert "[segredo removido]" in comentario
    assert comentario.startswith("o token")


def test_comentario_longo_demais_e_recusado(mundo):
    with pytest.raises(ValueError):
        mundo["avaliar"](ANA, 1, Voto.POSITIVO, "x" * (TAMANHO_COMENTARIO + 1))
    assert mundo["feedbacks"].por_consulta == {}


def test_feedback_da_conversa_so_para_o_dono(mundo):
    mundo["avaliar"](ANA, 2, Voto.POSITIVO, "útil")
    votos = mundo["da_conversa"](ANA, mundo["conversa"].id)
    assert list(votos) == [2] and isinstance(votos[2], Feedback)
    with pytest.raises(AcessoNegado):
        mundo["da_conversa"](BETO, mundo["conversa"].id)
    with pytest.raises(ValueError):
        mundo["da_conversa"](ANA, 99)
