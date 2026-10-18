"""Os fakes de teste cumprem as portas, o que garante que os testes do núcleo
exercitam os mesmos contratos dos adaptadores reais."""

import pytest

from rag_fabrica import portas
from tests import fakes


@pytest.mark.parametrize(
    ("fake", "porta"),
    [
        (fakes.ColetorFalso({}), portas.Coletor),
        (fakes.EmbedderFalso(), portas.Embedder),
        (fakes.IndiceFalso(), portas.IndiceVetorial),
        (fakes.GeradorFalso("ok"), portas.Gerador),
        (fakes.CatalogoFalso(), portas.Catalogo),
        (fakes.RelogioFalso(), portas.Relogio),
    ],
)
def test_fake_cumpre_a_porta(fake, porta):
    assert isinstance(fake, porta)


def test_indice_falso_ordena_por_distancia():
    embedder = fakes.EmbedderFalso()
    indice = fakes.IndiceFalso()
    chunks = [fakes.chunk("a.py", "banco de dados"), fakes.chunk("b.py", "tela de login")]
    indice.substituir("c", chunks, embedder.embeddar_documentos([c.texto for c in chunks]))
    trechos = indice.buscar("c", embedder.embeddar_consulta("login"), k=2)
    assert [t.chunk.caminho for t in trechos] == ["b.py", "a.py"]
    assert trechos[0].distancia < trechos[1].distancia
