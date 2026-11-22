"""Links de conversa no SQLite (RF20, ADR-0034) e a fotografia das mensagens."""

import sqlite3
from datetime import UTC, datetime, timedelta

import pytest

from rag_fabrica import portas
from rag_fabrica.adaptadores.sqlite import CompartilhamentosSqlite, ConversasSqlite
from rag_fabrica.dominio import Compartilhamento, Mensagem, PapelMensagem, Repositorio

INSTANTE = datetime(2026, 11, 22, 12, 0, tzinfo=UTC)
BACK = Repositorio("fabrica-ifc", "portal-back")


@pytest.fixture
def caminho(tmp_path):
    return tmp_path / "catalogo.db"


@pytest.fixture
def conversa(caminho):
    conversas = ConversasSqlite(caminho)
    criada = conversas.criar("p-1", 3, "Portal", (BACK,), "Onde fica o login?", INSTANTE)
    conversas.acrescentar(
        criada.id,
        [
            Mensagem(PapelMensagem.USUARIO, "Onde fica o login?", INSTANTE),
            Mensagem(PapelMensagem.ASSISTENTE, "Em auth.py.", INSTANTE),
        ],
    )
    return criada


def test_cumpre_a_porta(caminho):
    assert isinstance(CompartilhamentosSqlite(caminho), portas.Compartilhamentos)


def test_ultima_mensagem_e_mensagens_ate_ela(caminho, conversa):
    conversas = ConversasSqlite(caminho)
    ultima = conversas.ultima_mensagem(conversa.id)
    conversas.acrescentar(conversa.id, [Mensagem(PapelMensagem.USUARIO, "e no frontend?", INSTANTE)])
    assert [m.texto for m in conversas.mensagens(conversa.id, ate=ultima)] == ["Onde fica o login?", "Em auth.py."]
    assert len(conversas.mensagens(conversa.id)) == 3


def test_ultima_mensagem_da_conversa_vazia_e_none(caminho):
    conversas = ConversasSqlite(caminho)
    vazia = conversas.criar("p-1", 3, "Portal", (BACK,), "t", INSTANTE)
    assert conversas.ultima_mensagem(vazia.id) is None


def test_criar_e_buscar_pelo_hash(caminho, conversa):
    links = CompartilhamentosSqlite(caminho)
    criado = links.criar(conversa.id, "h" * 64, 2, INSTANTE)
    assert criado == Compartilhamento(criado.id, conversa.id, 2, INSTANTE)
    assert links.por_hash("h" * 64) == criado
    assert links.ativo_da_conversa(conversa.id) == criado
    assert links.por_hash("x" * 64) is None


def test_revogado_deixa_de_ser_ativo_mas_o_hash_ainda_acha(caminho, conversa):
    links = CompartilhamentosSqlite(caminho)
    criado = links.criar(conversa.id, "h" * 64, 2, INSTANTE)
    links.revogar(criado.id, INSTANTE + timedelta(hours=1))
    assert links.ativo_da_conversa(conversa.id) is None
    assert links.por_hash("h" * 64).revogado_em == INSTANTE + timedelta(hours=1)
    assert links.criar(conversa.id, "g" * 64, 2, INSTANTE).ativo  # depois de revogar, cabe outro


def test_um_link_ativo_por_conversa(caminho, conversa):
    links = CompartilhamentosSqlite(caminho)
    links.criar(conversa.id, "h" * 64, 2, INSTANTE)
    with pytest.raises(sqlite3.IntegrityError):
        links.criar(conversa.id, "g" * 64, 2, INSTANTE)


def test_tabela_nao_guarda_quem_compartilhou_nem_quem_recebe(caminho, conversa):
    CompartilhamentosSqlite(caminho)
    with sqlite3.connect(caminho) as conexao:
        colunas = {linha[1] for linha in conexao.execute("PRAGMA table_info(compartilhamentos)")}
    assert colunas == {"id", "conversa_id", "token_hash", "ate_mensagem", "criado_em", "revogado_em"}


def test_link_sai_com_a_conversa(caminho, conversa):
    links = CompartilhamentosSqlite(caminho)
    links.criar(conversa.id, "h" * 64, 2, INSTANTE)
    with sqlite3.connect(caminho) as conexao:
        conexao.execute("PRAGMA foreign_keys = ON")
        conexao.execute("DELETE FROM conversas WHERE id = ?", (conversa.id,))
    assert links.por_hash("h" * 64) is None
