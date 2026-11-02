"""Perfis versionados no SQLite (RF09, RNF03)."""

import sqlite3
from dataclasses import replace
from datetime import UTC, datetime

import pytest

from rag_fabrica import portas
from rag_fabrica.adaptadores.sqlite import PerfisSqlite
from rag_fabrica.dominio import MapaModelos, ParametrosPerfil
from rag_fabrica.dominio.resposta.agentes import PapelAgente

INSTANTE = datetime(2026, 10, 19, 12, 0, tzinfo=UTC)
V1 = ParametrosPerfil(modelo="gerador-x", temperatura=0.2, top_k=8, limiar=2.0)
V2 = ParametrosPerfil(modelo="gerador-x", temperatura=0.5, top_k=8, limiar=2.0)
MAPA = MapaModelos.de({PapelAgente.COMPOSITOR: ["p1:forte", "p2:reserva"], PapelAgente.RESPOSTA: ["p1:m"]})
V3 = ParametrosPerfil(modelo="gerador-x", temperatura=0.2, top_k=8, limiar=2.0, modelos=MAPA)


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


def test_mapa_de_modelos_vai_e_volta(caminho):
    """O mapa fica na versão, e a versão anterior continua sem ele (SPEC-026)."""
    perfis = PerfisSqlite(caminho)
    perfis.criar_versao(V1, INSTANTE)
    perfis.criar_versao(V3, INSTANTE)
    antiga, nova = PerfisSqlite(caminho).listar()
    assert antiga.parametros.modelos is None
    assert nova.parametros == V3
    assert PerfisSqlite(caminho).ativo().parametros.modelos == MAPA


def test_obter_devolve_uma_versao_fixa(caminho):
    perfis = PerfisSqlite(caminho)
    primeira = perfis.criar_versao(V3, INSTANTE)
    perfis.criar_versao(V2, INSTANTE)
    assert perfis.obter(1) == primeira
    assert perfis.obter(3) is None


def test_mapa_gravado_nao_muda(caminho):
    PerfisSqlite(caminho).criar_versao(V3, INSTANTE)
    with sqlite3.connect(caminho) as conexao, pytest.raises(sqlite3.DatabaseError, match="imutável"):
        conexao.execute("UPDATE perfis SET modelos = NULL WHERE versao = 1")


def test_mapa_vazio_continua_vazio_e_nao_nulo(caminho):
    """O admin esvaziou o mapa: a semente do `.env` não pode voltar (SPEC-026)."""
    perfis = PerfisSqlite(caminho)
    perfis.criar_versao(replace(V1, modelos=MapaModelos(())), INSTANTE)
    assert PerfisSqlite(caminho).ativo().parametros.modelos == MapaModelos(())


def test_politica_vai_e_volta_e_a_versao_antiga_le_vazio(caminho):
    """A política fica na versão; as anteriores à SPEC-017 leem a política vazia."""
    perfis = PerfisSqlite(caminho)
    perfis.criar_versao(V1, INSTANTE)
    perfis.criar_versao(replace(V1, politica="Não fale de preços."), INSTANTE)
    antiga, nova = PerfisSqlite(caminho).listar()
    assert antiga.parametros.politica == ""
    assert nova.parametros.politica == "Não fale de preços."


def test_politica_gravada_nao_muda(caminho):
    PerfisSqlite(caminho).criar_versao(replace(V1, politica="x"), INSTANTE)
    with sqlite3.connect(caminho) as conexao, pytest.raises(sqlite3.DatabaseError, match="imutável"):
        conexao.execute("UPDATE perfis SET politica = '' WHERE versao = 1")


def test_migracao_antiga_ganha_a_coluna_com_vazio(caminho):
    """Uma linha gravada antes da 022 lê política vazia, não nula."""
    PerfisSqlite(caminho).criar_versao(V1, INSTANTE)
    with sqlite3.connect(caminho) as conexao:
        coluna = {c[1]: c for c in conexao.execute("PRAGMA table_info(perfis)")}["politica"]
    assert coluna[3] == 1 and coluna[4] == "''"  # NOT NULL, DEFAULT ''
