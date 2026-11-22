import json
import sqlite3
from dataclasses import replace
from datetime import UTC, datetime

import pytest

from rag_fabrica.adaptadores.sqlite import CatalogoSqlite, PerfisSqlite
from rag_fabrica.dominio import (
    ClasseAtivo,
    ClasseRamo,
    Consulta,
    Ramo,
    RepositorioIndexado,
    Resposta,
    Trecho,
)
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
        assert conexao.execute("PRAGMA user_version").fetchone()[0] == 24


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


def test_cada_ramo_guarda_a_classe_e_se_esta_no_indice(caminho):
    """SPEC-043: o catálogo lista todos os ramos, com a classe e se entraram no índice."""
    catalogo = CatalogoSqlite(caminho)
    ramos = [
        Ramo("main", INSTANTE, True, "p1", ClasseRamo.PRINCIPAL, True),
        Ramo("feature/velha", INSTANTE, False, "p2", ClasseRamo.EM_ANDAMENTO, False),
    ]
    catalogo.registrar_repositorio(_indexado("abc", ramos))
    assert catalogo.listar_repositorios()[0].ramos == ramos
    with sqlite3.connect(caminho) as conexao:
        assert conexao.execute("SELECT nome, classe, no_indice FROM repositorios_ramos").fetchall() == [
            ("main", "principal", 1),
            ("feature/velha", "em_andamento", 0),
        ]


def test_ramo_registrado_antes_da_classe_volta_sem_classe_e_no_indice(caminho):
    catalogo = CatalogoSqlite(caminho)
    catalogo.registrar_repositorio(_indexado("abc", [Ramo("dev", INSTANTE, False, "p")]))
    with sqlite3.connect(caminho) as conexao:
        conexao.execute("UPDATE repositorios_ramos SET classe = NULL")
    [ramo] = catalogo.listar_repositorios()[0].ramos
    assert ramo.classe is None and ramo.no_indice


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
            "tipo_fonte": "codigo",
            "ramo": "",
            "blob": "",
            "autores": [],
            "distancia": 0.125,
        }
    ]
    assert (linha["modelo"], linha["latencia_ms"]) == ("gemini-x-flash", 840)
    assert linha["criada_em"] == "2026-10-18T12:00:00+00:00"


def test_registrar_consulta_grava_perfil_usuario_resposta_e_tokens(caminho):
    """RF16, RNF03 e RNF04: tudo o que a avaliação e o painel precisam."""
    catalogo = CatalogoSqlite(caminho)
    PerfisSqlite(caminho).criar_versao(fakes.PARAMETROS, INSTANTE)
    chunk = replace(fakes.chunk("src/app.py", "x = 1"), blob="b10b", ramo="dev", ramos=("dev",))
    resposta = Resposta("Fica em app [1].", [chunk.fonte()])
    catalogo.registrar_consulta(
        Consulta(
            pergunta="Onde fica o login?",
            repositorios=["fabrica-ifc/portal"],
            trechos=[Trecho(chunk, 0.1)],
            modelo="gerador-falso",
            latencia_ms=900,
            criada_em=INSTANTE,
            usuario="p-1234",
            perfil_versao=1,
            embedder="falso-64",
            resposta=resposta,
            tokens_entrada=120,
            tokens_saida=30,
        )
    )
    with sqlite3.connect(caminho) as conexao:
        conexao.row_factory = sqlite3.Row
        linha = conexao.execute("SELECT * FROM consultas").fetchone()
    assert (linha["usuario"], linha["perfil_versao"], linha["embedder"]) == ("p-1234", 1, "falso-64")
    assert (linha["tokens_entrada"], linha["tokens_saida"]) == (120, 30)
    assert linha["resposta"] == "Fica em app [1]." and linha["fontes_citadas"] == 1
    assert linha["erro"] is None
    assert json.loads(linha["fontes"]) == [
        {
            "permalink": "https://github.com/fabrica-ifc/portal/blob/sha1/src/app.py#L1-L1",
            "classe": "codigo",
            "tipo_fonte": "codigo",
        }
    ]
    ativo = json.loads(linha["ativos"])[0]
    assert (ativo["ramo"], ativo["blob"], ativo["sha"]) == ("dev", "b10b", "sha1")


def test_registrar_consulta_com_erro_fica_sem_resposta(caminho):
    catalogo = CatalogoSqlite(caminho)
    catalogo.registrar_consulta(
        Consulta(
            pergunta="p", repositorios=["fabrica-ifc/portal"], trechos=[], modelo="m",
            latencia_ms=10, criada_em=INSTANTE, erro="RuntimeError: cota",
        )
    )
    with sqlite3.connect(caminho) as conexao:
        conexao.row_factory = sqlite3.Row
        linha = conexao.execute("SELECT * FROM consultas").fetchone()
    assert linha["erro"] == "RuntimeError: cota"
    assert linha["resposta"] is None and linha["fontes"] is None and linha["fontes_citadas"] is None
