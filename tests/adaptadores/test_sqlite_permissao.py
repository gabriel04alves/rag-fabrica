"""Visibilidade dos projetos e membros no SQLite (SPEC-022, ADR-0016)."""

import sqlite3
from datetime import UTC, datetime

import pytest

from rag_fabrica.adaptadores.sqlite import CatalogoSqlite, UsuariosSqlite
from rag_fabrica.dominio import Papel, Visibilidade

INSTANTE = datetime(2026, 10, 21, 12, 0, tzinfo=UTC)
ANA, BIA = "ana@ifc.edu.br", "bia@ifc.edu.br"


@pytest.fixture
def caminho(tmp_path):
    caminho = tmp_path / "catalogo.db"
    usuarios = UsuariosSqlite(caminho)
    for email in (ANA, BIA):
        usuarios.salvar(email, Papel.USUARIO, True, INSTANTE)
    return caminho


def test_projeto_nasce_aberto_sem_membros(caminho):
    catalogo = CatalogoSqlite(caminho)
    criado = catalogo.criar_projeto("Portal", INSTANTE)
    assert criado.visibilidade is Visibilidade.ABERTO and criado.membros == frozenset()
    [lido] = catalogo.listar_projetos()
    assert lido.visibilidade is Visibilidade.ABERTO and lido.membros == frozenset()


def test_definir_acesso_substitui_os_membros(caminho):
    catalogo = CatalogoSqlite(caminho)
    projeto = catalogo.criar_projeto("Sigilo", INSTANTE)
    catalogo.definir_acesso(projeto.id, Visibilidade.RESTRITO, [ANA, BIA])
    catalogo.definir_acesso(projeto.id, Visibilidade.RESTRITO, [BIA])
    [lido] = catalogo.listar_projetos()
    assert lido.visibilidade is Visibilidade.RESTRITO and lido.membros == {BIA}


def test_reabrir_guarda_os_membros(caminho):
    catalogo = CatalogoSqlite(caminho)
    projeto = catalogo.criar_projeto("Sigilo", INSTANTE)
    catalogo.definir_acesso(projeto.id, Visibilidade.RESTRITO, [ANA])
    catalogo.definir_acesso(projeto.id, Visibilidade.ABERTO, [ANA])
    [lido] = catalogo.listar_projetos()
    assert lido.visibilidade is Visibilidade.ABERTO and lido.membros == {ANA}


def test_email_fora_do_cadastro_e_recusado(caminho):
    catalogo = CatalogoSqlite(caminho)
    projeto = catalogo.criar_projeto("Sigilo", INSTANTE)
    catalogo.definir_acesso(projeto.id, Visibilidade.RESTRITO, [ANA])
    with pytest.raises(ValueError, match="cadastr"):
        catalogo.definir_acesso(projeto.id, Visibilidade.RESTRITO, ["nao@ifc.edu.br"])
    # A transação desfaz tudo: o membro anterior fica.
    assert catalogo.listar_projetos()[0].membros == {ANA}


def test_remover_projeto_apaga_os_membros(caminho):
    catalogo = CatalogoSqlite(caminho)
    projeto = catalogo.criar_projeto("Sigilo", INSTANTE)
    catalogo.definir_acesso(projeto.id, Visibilidade.RESTRITO, [ANA])
    catalogo.remover_projeto(projeto.id)
    with catalogo._conectar() as conexao:
        assert conexao.execute("SELECT COUNT(*) FROM projetos_usuarios").fetchone()[0] == 0


def test_visibilidade_invalida_e_recusada_pelo_banco(caminho):
    catalogo = CatalogoSqlite(caminho)
    catalogo.criar_projeto("Portal", INSTANTE)
    with pytest.raises(sqlite3.IntegrityError), catalogo._conectar() as conexao:
        conexao.execute("UPDATE projetos SET visibilidade = 'secreto'")
