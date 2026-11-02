from datetime import UTC, datetime

import pytest

from rag_fabrica.dominio import TAMANHO_COMENTARIO, Feedback, Resposta, Voto

QUANDO = datetime(2026, 10, 21, tzinfo=UTC)


def test_voto_e_o_valor_do_st_feedback_de_polegar():
    # O `st.feedback("thumbs")` devolve 0 para baixo e 1 para cima.
    assert Voto(0) is Voto.NEGATIVO
    assert Voto(1) is Voto.POSITIVO


def test_feedback_guarda_o_pseudonimo_e_o_comentario_opcional():
    feedback = Feedback(7, "p-1", Voto.POSITIVO, QUANDO)
    assert feedback.comentario == ""
    assert feedback.usuario == "p-1"


def test_feedback_recusa_comentario_longo_demais():
    with pytest.raises(ValueError):
        Feedback(7, "p-1", Voto.NEGATIVO, QUANDO, "x" * (TAMANHO_COMENTARIO + 1))
    Feedback(7, "p-1", Voto.NEGATIVO, QUANDO, "x" * TAMANHO_COMENTARIO)


def test_resposta_sem_consulta_por_padrao():
    assert Resposta("ok", []).consulta_id is None
