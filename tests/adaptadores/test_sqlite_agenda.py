"""A agenda de sincronização no SQLite (SPEC-015, RF03)."""

from datetime import UTC, datetime, timedelta

import pytest

from rag_fabrica import portas
from rag_fabrica.adaptadores.sqlite import AgendaSqlite
from rag_fabrica.dominio import AgendaSincronizacao

AGORA = datetime(2026, 10, 30, 12, 0, tzinfo=UTC)


@pytest.fixture
def agenda(tmp_path):
    return AgendaSqlite(tmp_path / "catalogo.db")


def test_cumpre_a_porta(agenda):
    assert isinstance(agenda, portas.Agenda)


def test_comeca_desligada_a_cada_24_horas(agenda):
    assert agenda.obter() == AgendaSincronizacao()


def test_salva_e_le_a_configuracao(agenda):
    ligada = AgendaSincronizacao(
        ativa=True, intervalo_horas=168, ultima_em=AGORA, alterada_por="admin-1", alterada_em=AGORA
    )
    agenda.salvar(ligada)
    assert agenda.obter() == ligada


def test_registrar_execucao_so_muda_a_ultima(agenda):
    agenda.salvar(AgendaSincronizacao(ativa=True, intervalo_horas=6, alterada_por="admin-1", alterada_em=AGORA))
    agenda.registrar_execucao(AGORA + timedelta(hours=7))
    lida = agenda.obter()
    assert lida.ultima_em == AGORA + timedelta(hours=7)
    assert (lida.ativa, lida.intervalo_horas, lida.alterada_por) == (True, 6, "admin-1")


def test_a_tabela_tem_uma_linha_so(agenda):
    import sqlite3

    with sqlite3.connect(agenda._caminho) as conexao:
        with pytest.raises(sqlite3.IntegrityError):
            conexao.execute("INSERT INTO agenda_sincronizacao (id) VALUES (2)")
        assert conexao.execute("SELECT COUNT(*) FROM agenda_sincronizacao").fetchone()[0] == 1
