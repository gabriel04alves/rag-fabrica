"""Perfis versionados no SQLite (RF09, RNF03)."""

import sqlite3
from datetime import UTC, datetime

import pytest

from rag_fabrica import portas
from rag_fabrica.adaptadores.sqlite import PerfisSqlite
from rag_fabrica.dominio import ParametrosPerfil

INSTANTE = datetime(2026, 10, 19, 12, 0, tzinfo=UTC)
V1 = ParametrosPerfil(modelo="gerador-x", temperatura=0.2, top_k=8, limiar=2.0)
V2 = ParametrosPerfil(modelo="gerador-x", temperatura=0.5, top_k=8, limiar=2.0)


@pytest.fixture
def caminho(tmp_path):
    return tmp_path / "catalogo.db"


def test_cumpre_a_porta(caminho):
    assert isinstance(PerfisSqlite(caminho), portas.Perfis)


def test_sem_versao_nao_ha_ativo(caminho):
    assert PerfisSqlite(caminho).ativo() is None


def test_versao_nova_mantem_a_anterior(caminho):
    perfis = PerfisSqlite(caminho)
    primeira = perfis.criar_versao(V1, INSTANTE)
    segunda = perfis.criar_versao(V2, INSTANTE)
    assert (primeira.versao, segunda.versao) == (1, 2)
    assert perfis.ativo() == segunda
    assert [p.parametros for p in perfis.listar()] == [V1, V2]
    assert PerfisSqlite(caminho).listar()[0] == primeira


@pytest.mark.parametrize(
    "comando",
    ["UPDATE perfis SET temperatura = 0.9 WHERE versao = 1", "DELETE FROM perfis WHERE versao = 1"],
)
def test_versao_gravada_nao_muda(caminho, comando):
    PerfisSqlite(caminho).criar_versao(V1, INSTANTE)
    with sqlite3.connect(caminho) as conexao, pytest.raises(sqlite3.DatabaseError, match="imutável"):
        conexao.execute(comando)
    assert PerfisSqlite(caminho).ativo().parametros == V1
