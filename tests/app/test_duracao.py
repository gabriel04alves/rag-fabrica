from datetime import timedelta

import pytest

from rag_fabrica.app.formatters import duracao


@pytest.mark.parametrize(
    ("valor", "texto"),
    [
        (timedelta(seconds=7), "7 s"),
        (timedelta(minutes=2, seconds=5), "2 min 5 s"),
        (timedelta(hours=1, minutes=3, seconds=59), "1 h 3 min"),
        (timedelta(seconds=-3), "0 s"),
    ],
)
def test_duracao_curta_em_portugues(valor, texto):
    assert duracao(valor) == texto
