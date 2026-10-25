"""Tabela `usuarios` no SQLite (RF11, RNF04)."""

import sqlite3
from datetime import UTC, datetime

import pytest

from rag_fabrica import portas
from rag_fabrica.adaptadores.sqlite import UsuariosSqlite
from rag_fabrica.dominio import Consentimento, Papel

CRIACAO = datetime(2026, 10, 20, 12, 0, tzinfo=UTC)
DEPOIS = datetime(2026, 10, 21, 9, 30, tzinfo=UTC)


@pytest.fixture
def usuarios(tmp_path):
    return UsuariosSqlite(tmp_path / "catalogo.db")


def test_cumpre_a_porta(usuarios):
    assert isinstance(usuarios, portas.Usuarios)


def test_desconhecido_e_none(usuarios):
    assert usuarios.obter("ana@gmail.com") is None


def test_salva_e_obtem(usuarios):
    salvo = usuarios.salvar("ana@gmail.com", Papel.ADMIN, True, CRIACAO)
    assert usuarios.obter("ana@gmail.com") == salvo
    assert (salvo.papel, salvo.ativo, salvo.criado_em, salvo.consentimento) == (Papel.ADMIN, True, CRIACAO, None)


def test_alterar_mantem_criacao_e_consentimento(usuarios):
    usuarios.salvar("ana@gmail.com", Papel.USUARIO, True, CRIACAO)
    usuarios.registrar_consentimento("ana@gmail.com", 1, CRIACAO)
    alterado = usuarios.salvar("ana@gmail.com", Papel.ADMIN, False, DEPOIS)
    assert (alterado.papel, alterado.ativo) == (Papel.ADMIN, False)
    assert alterado.criado_em == CRIACAO
    assert alterado.consentimento == Consentimento(1, CRIACAO)
    assert usuarios.obter("ana@gmail.com") == alterado


def test_lista_em_ordem_de_email(usuarios):
    usuarios.salvar("bia@gmail.com", Papel.USUARIO, True, CRIACAO)
    usuarios.salvar("ana@gmail.com", Papel.ADMIN, True, CRIACAO)
    assert [u.email for u in usuarios.listar()] == ["ana@gmail.com", "bia@gmail.com"]


def test_consentimento_registrado(usuarios):
    usuarios.salvar("ana@gmail.com", Papel.USUARIO, True, CRIACAO)
    usuarios.registrar_consentimento("ana@gmail.com", 2, DEPOIS)
    assert usuarios.obter("ana@gmail.com").consentimento == Consentimento(2, DEPOIS)


def test_papel_desconhecido_e_recusado_pelo_banco(tmp_path):
    UsuariosSqlite(tmp_path / "c.db")
    with sqlite3.connect(tmp_path / "c.db") as conexao, pytest.raises(sqlite3.IntegrityError):
        conexao.execute(
            "INSERT INTO usuarios (email, papel, ativo, criado_em, atualizado_em) VALUES ('x@y.z', 'dono', 1, '', '')"
        )
