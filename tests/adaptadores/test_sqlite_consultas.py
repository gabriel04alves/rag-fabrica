"""Leitura de `consultas` para o painel de uso (SPEC-013)."""

import sqlite3
from datetime import UTC, datetime, timedelta, timezone

import pytest

from rag_fabrica.adaptadores.sqlite import CatalogoSqlite
from rag_fabrica.dominio import (
    ClasseAtivo,
    Consulta,
    ConsultaRegistrada,
    OrigemAbstencao,
    Resposta,
    Trecho,
)
from tests import fakes

INSTANTE = datetime(2026, 10, 18, 12, 0, tzinfo=UTC)


@pytest.fixture
def catalogo(tmp_path):
    return CatalogoSqlite(tmp_path / "catalogo.db")


def _consulta(pergunta, criada_em=INSTANTE, **campos):
    return Consulta(
        pergunta=pergunta,
        repositorios=["fabrica-ifc/portal"],
        trechos=campos.pop("trechos", []),
        modelo="m",
        latencia_ms=campos.pop("latencia_ms", 100),
        criada_em=criada_em,
        **campos,
    )


def test_le_de_volta_o_que_registrar_consulta_gravou(catalogo):
    trechos = [
        Trecho(fakes.chunk("src/app.py", "x = 1"), 0.1),
        Trecho(fakes.chunk("src/b.py", "y = 2"), 0.2),
        Trecho(fakes.chunk("#12", "porque sim", ClasseAtivo.RACIOCINIO), 0.3),
    ]
    consultas = [
        _consulta(
            "Onde fica o login?",
            trechos=trechos,
            resposta=Resposta("Em app [1].", [trechos[0].chunk.fonte()]),
            projeto_id=1,
            projeto="Portal",
            tokens_entrada=120,
            tokens_saida=30,
        ),
        _consulta(
            "Quem fez o deploy?",
            criada_em=INSTANTE + timedelta(hours=1),
            resposta=Resposta("Não encontrei.", [], abstencao=True, origem_abstencao=OrigemAbstencao.MODELO),
        ),
        _consulta("Erro?", criada_em=INSTANTE + timedelta(hours=2), erro="RuntimeError: cota"),
    ]
    for consulta in consultas:
        catalogo.registrar_consulta(consulta)

    lidas = catalogo.listar_consultas(None)

    assert lidas == [fakes.registrada(c) for c in consultas]
    assert lidas[0].classes == frozenset({ClasseAtivo.CODIGO, ClasseAtivo.RACIOCINIO})


def test_filtra_pela_data_inicial_mesmo_em_outro_fuso(catalogo):
    catalogo.registrar_consulta(_consulta("antes", INSTANTE - timedelta(days=8)))
    catalogo.registrar_consulta(_consulta("depois", INSTANTE))

    desde = (INSTANTE - timedelta(days=7)).astimezone(timezone(timedelta(hours=-3)))

    assert [c.pergunta for c in catalogo.listar_consultas(desde)] == ["depois"]


def test_linha_da_fatia_vertical_vira_sem_projeto_e_abstencao_desconhecida(catalogo, tmp_path):
    with sqlite3.connect(tmp_path / "catalogo.db") as conexao:
        conexao.execute(
            "INSERT INTO consultas (criada_em, pergunta, escopo, ativos, modelo, latencia_ms)"
            " VALUES (?, 'antiga', '[\"fabrica-ifc/portal\"]', ?, 'm', 50)",
            (INSTANTE.isoformat(), '[{"repositorio": "fabrica-ifc/portal", "classe": "documentacao"}]'),
        )

    assert catalogo.listar_consultas(None) == [
        ConsultaRegistrada(
            criada_em=INSTANTE,
            pergunta="antiga",
            escopo=("fabrica-ifc/portal",),
            latencia_ms=50,
            classes=frozenset({ClasseAtivo.DOCUMENTACAO}),
        )
    ]
