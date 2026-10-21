"""Gestão dos repositórios no SQLite: pausa, remoção e último job (SPEC-005)."""

import sqlite3
from datetime import UTC, datetime

import pytest

from rag_fabrica.adaptadores.sqlite import CatalogoSqlite, FilaSqlite
from rag_fabrica.dominio import ClasseAtivo, Ramo, Repositorio, RepositorioIndexado, StatusJob, TipoJob
from tests import fakes
from tests.adaptadores.test_sqlite_inventario import _linha

INSTANTE = datetime(2026, 10, 18, 12, 0, tzinfo=UTC)
OUTRO = Repositorio("fabrica-ifc", "portal-front")


@pytest.fixture
def caminho(tmp_path):
    return tmp_path / "catalogo.db"


def _indexado(repo=fakes.REPO):
    return RepositorioIndexado(
        repositorio=repo,
        sha="abc",
        colecao=f"repo-{repo.nome}__e__j",
        chunks_por_classe={ClasseAtivo.CODIGO: 3},
        ingerido_em=INSTANTE,
        ramos=[Ramo("main", INSTANTE, True, "abc")],
    )


def test_pausar_e_retomar(caminho):
    catalogo = CatalogoSqlite(caminho)
    catalogo.registrar_repositorio(_indexado())
    assert catalogo.pausados() == set()
    catalogo.pausar(fakes.REPO, True)
    catalogo.pausar(OUTRO, True)  # ainda não ingerido: a linha é criada
    assert catalogo.pausados() == {fakes.REPO, OUTRO}
    catalogo.pausar(fakes.REPO, False)
    assert catalogo.pausados() == {OUTRO}


def test_reingerir_nao_retoma_o_repositorio(caminho):
    catalogo = CatalogoSqlite(caminho)
    catalogo.pausar(fakes.REPO, True)
    catalogo.registrar_repositorio(_indexado())
    assert catalogo.pausados() == {fakes.REPO}


def test_remover_tira_do_indice_dos_projetos_e_da_pausa(caminho):
    catalogo = CatalogoSqlite(caminho)
    catalogo.salvar_inventario([_linha()])
    catalogo.registrar_repositorio(_indexado())
    catalogo.registrar_repositorio(_indexado(OUTRO))
    projeto = catalogo.criar_projeto("Portal", INSTANTE)
    catalogo.associar(projeto.id, [fakes.REPO, OUTRO])
    catalogo.pausar(fakes.REPO, True)

    assert catalogo.remover_repositorio(fakes.REPO) == "repo-portal__e__j"

    assert [r.repositorio for r in catalogo.listar_repositorios()] == [OUTRO]
    assert catalogo.listar_projetos()[0].repositorios == [OUTRO]
    assert catalogo.pausados() == set()
    # O inventário aponta para a linha do repositório, que fica.
    assert [l.repositorio for l in catalogo.listar_inventario()] == [fakes.REPO]
    with sqlite3.connect(caminho) as conexao:
        assert conexao.execute(
            "SELECT count(*) FROM repositorios_ramos rr JOIN repositorios r ON r.id = rr.repositorio_id "
            "WHERE r.nome = 'portal'"
        ).fetchone()[0] == 0


def test_remover_repositorio_nao_ingerido_devolve_none(caminho):
    catalogo = CatalogoSqlite(caminho)
    assert catalogo.remover_repositorio(fakes.REPO) is None


def test_ultimo_job_de_cada_repositorio(caminho):
    fila = FilaSqlite(caminho)
    fila.enfileirar(TipoJob.INVENTARIO, {"org": "fabrica-ifc"}, "admin", INSTANTE)
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": fakes.REPO.nome_completo}, "admin", INSTANTE)
    ultimo = fila.enfileirar(
        TipoJob.INGESTAO, {"repositorio": fakes.REPO.nome_completo, "reprocessar": True}, "admin", INSTANTE
    )
    remocao = fila.enfileirar(TipoJob.REMOCAO, {"repositorio": OUTRO.nome_completo}, "admin", INSTANTE)
    fila.falhar(remocao.id, "collection travada", INSTANTE)

    ultimos = fila.ultimos_por_repositorio()

    assert set(ultimos) == {fakes.REPO.nome_completo, OUTRO.nome_completo}
    assert ultimos[fakes.REPO.nome_completo].id == ultimo.id
    assert ultimos[OUTRO.nome_completo].status is StatusJob.ERRO
    assert ultimos[OUTRO.nome_completo].erro == "collection travada"


def test_ultimo_job_de_cada_documento(caminho):
    fila = FilaSqlite(caminho)
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": fakes.REPO.nome_completo}, "admin", INSTANTE)
    fila.enfileirar(TipoJob.DOCUMENTO, {"documento_id": 1}, "admin", INSTANTE)
    ultimo = fila.enfileirar(TipoJob.DOCUMENTO, {"documento_id": 1}, "admin", INSTANTE)
    outro = fila.enfileirar(TipoJob.DOCUMENTO, {"documento_id": 2}, "admin", INSTANTE)

    ultimos = fila.ultimos_por_documento()

    assert {d: j.id for d, j in ultimos.items()} == {1: ultimo.id, 2: outro.id}
