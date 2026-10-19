"""Os fakes de teste cumprem as portas, o que garante que os testes do núcleo
exercitam os mesmos contratos dos adaptadores reais."""

import pytest

from rag_fabrica import portas
from rag_fabrica.adaptadores.chroma import IndiceChroma
from rag_fabrica.adaptadores.git import ColetorGit
from rag_fabrica.adaptadores.github import OrganizacaoGitHub, RastreadorGitHub
from rag_fabrica.adaptadores.sqlite import CatalogoSqlite, FilaSqlite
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
        (fakes.OrganizacaoFalsa([]), portas.Organizacao),
        (fakes.HistoricoFalso({}), portas.Historico),
        (fakes.FilaFalsa(), portas.Fila),
        (fakes.RastreadorFalso(), portas.Rastreador),
        (fakes.PerfisFalso(), portas.Perfis),
        (fakes.PseudonimizadorFalso(), portas.Pseudonimizador),
    ],
)
def test_fake_cumpre_a_porta(fake, porta):
    assert isinstance(fake, porta)


def test_adaptadores_sqlite_cumprem_as_portas(tmp_path):
    assert isinstance(CatalogoSqlite(tmp_path / "c.db"), portas.Catalogo)
    assert isinstance(FilaSqlite(tmp_path / "c.db"), portas.Fila)


def test_indice_chroma_cumpre_a_porta(tmp_path):
    assert isinstance(IndiceChroma(tmp_path / "chroma"), portas.IndiceVetorial)


def test_indice_falso_ordena_por_distancia():
    embedder = fakes.EmbedderFalso()
    indice = fakes.IndiceFalso()
    chunks = [fakes.chunk("a.py", "banco de dados"), fakes.chunk("b.py", "tela de login")]
    indice.substituir("c", chunks, embedder.embeddar_documentos([c.texto for c in chunks]))
    trechos = indice.buscar("c", embedder.embeddar_consulta("login"), k=2)
    assert [t.chunk.caminho for t in trechos] == ["b.py", "a.py"]
    assert trechos[0].distancia < trechos[1].distancia


def test_adaptadores_do_inventario_cumprem_as_portas(tmp_path):
    assert isinstance(OrganizacaoGitHub("t"), portas.Organizacao)
    coletor = ColetorGit(tmp_path, token=None)
    assert isinstance(coletor, portas.Historico) and isinstance(coletor, portas.Coletor)
    assert isinstance(RastreadorGitHub("t", tmp_path), portas.Rastreador)
