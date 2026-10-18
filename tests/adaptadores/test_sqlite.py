import json
import sqlite3
from datetime import UTC, datetime

import pytest

from rag_fabrica.adaptadores.sqlite import CatalogoSqlite
from rag_fabrica.dominio import ClasseAtivo, Consulta, Ramo, RepositorioIndexado, Trecho
from tests import fakes

INSTANTE = datetime(2026, 10, 18, 12, 0, tzinfo=UTC)


@pytest.fixture
def caminho(tmp_path):
    return tmp_path / "catalogo.db"


def _indexado(sha="abc", ramos=()):
    return RepositorioIndexado(
        repositorio=fakes.REPO,
        sha=sha,
        colecao="repo-fabrica-ifc-portal__e__j",
        chunks_por_classe={ClasseAtivo.CODIGO: 3, ClasseAtivo.DOCUMENTACAO: 1},
        ingerido_em=INSTANTE,
        ramos=list(ramos),
    )


def test_banco_em_wal_com_migracoes_aplicadas(caminho):
    CatalogoSqlite(caminho)
    CatalogoSqlite(caminho)  # reabrir não reaplica
    with sqlite3.connect(caminho) as conexao:
        assert conexao.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
        assert conexao.execute("PRAGMA user_version").fetchone()[0] == 6


def test_registrar_repositorio_insere_e_atualiza(caminho):
    catalogo = CatalogoSqlite(caminho)
    catalogo.registrar_repositorio(_indexado("abc"))
    catalogo.registrar_repositorio(_indexado("def"))
    assert catalogo.listar_repositorios() == [_indexado("def")]


def test_cada_ingestao_registra_os_ramos_e_as_pontas(caminho):
    """RNF03: os ramos e o SHA da ponta de cada um, substituídos a cada ingestão."""
    catalogo = CatalogoSqlite(caminho)
    primeira = [Ramo("main", INSTANTE, True, "ponta-1"), Ramo("dev", INSTANTE, False, "ponta-2")]
    catalogo.registrar_repositorio(_indexado("abc", primeira))
    assert catalogo.listar_repositorios() == [_indexado("abc", primeira)]

    segunda = [Ramo("main", INSTANTE, True, "ponta-3")]  # o dev foi apagado
    catalogo.registrar_repositorio(_indexado("def", segunda))
    assert catalogo.listar_repositorios() == [_indexado("def", segunda)]
    with sqlite3.connect(caminho) as conexao:
        assert conexao.execute("SELECT nome, sha FROM repositorios_ramos").fetchall() == [("main", "ponta-3")]


def test_registrar_consulta_grava_pergunta_ativos_e_latencia(caminho):
    catalogo = CatalogoSqlite(caminho)
    chunk = fakes.chunk("src/app.py", "x = 1")
    catalogo.registrar_consulta(
        Consulta(
            pergunta="Onde fica o login?",
            repositorios=["fabrica-ifc/portal"],
            trechos=[Trecho(chunk, 0.125)],
            modelo="gemini-x-flash",
            latencia_ms=840,
            criada_em=INSTANTE,
        )
    )
    with sqlite3.connect(caminho) as conexao:
        conexao.row_factory = sqlite3.Row
        linha = conexao.execute("SELECT * FROM consultas").fetchone()
    assert linha["pergunta"] == "Onde fica o login?"
    assert json.loads(linha["escopo"]) == ["fabrica-ifc/portal"]
    assert json.loads(linha["ativos"]) == [
        {
            "repositorio": "fabrica-ifc/portal",
            "caminho": "src/app.py",
            "linha_inicial": 1,
            "linha_final": 1,
            "classe": "codigo",
            "sha": "sha1",
            "hash_ativo": "h-src/app.py",
            "distancia": 0.125,
        }
    ]
    assert (linha["modelo"], linha["latencia_ms"]) == ("gemini-x-flash", 840)
    assert linha["criada_em"] == "2026-10-18T12:00:00+00:00"
