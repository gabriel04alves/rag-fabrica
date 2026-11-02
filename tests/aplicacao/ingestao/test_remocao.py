"""Remoção de um repositório, executada só pelo worker (SPEC-005)."""

from datetime import UTC, datetime

from rag_fabrica.aplicacao.ingestao.remocao import RemoverRepositorio
from rag_fabrica.dominio import ClasseAtivo, RepositorioIndexado
from tests import fakes


def test_remove_collection_catalogo_e_projetos():
    indice, catalogo = fakes.IndiceFalso(), fakes.CatalogoFalso()
    indice.substituir("col-portal", [fakes.chunk("a.py", "x")], [[1.0]])
    catalogo.registrar_repositorio(
        RepositorioIndexado(fakes.REPO, "abc", "col-portal", {ClasseAtivo.CODIGO: 1}, datetime(2026, 10, 18, tzinfo=UTC))
    )
    assert RemoverRepositorio(indice, catalogo)(fakes.REPO) == {"colecao": "col-portal", "removida": True}
    assert indice.colecoes == {}
    assert catalogo.listar_repositorios() == []


def test_repositorio_fora_do_indice_so_sai_dos_projetos():
    catalogo = fakes.CatalogoFalso()
    projeto = catalogo.criar_projeto("Portal", datetime(2026, 10, 18, tzinfo=UTC))
    catalogo.associar(projeto.id, [fakes.REPO])
    assert RemoverRepositorio(fakes.IndiceFalso(), catalogo)(fakes.REPO) == {"colecao": None, "removida": False}
    assert catalogo.listar_projetos()[0].repositorios == []
