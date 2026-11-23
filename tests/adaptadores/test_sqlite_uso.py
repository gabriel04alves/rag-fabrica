"""A leitura da cópia do banco para o relatório de uso, nos dois esquemas (SPEC-057)."""

import sqlite3
from datetime import UTC, datetime, timedelta
from importlib import resources

import pytest

from rag_fabrica.adaptadores.sqlite import CatalogoSqlite, FeedbacksSqlite
from rag_fabrica.adaptadores.sqlite.uso import LeituraUsoSqlite
from rag_fabrica.dominio import Consulta, Feedback, OrigemAbstencao, OrigemConsulta, Resposta, Voto

INSTANTE = datetime(2026, 11, 25, 15, 0, tzinfo=UTC)
DESDE, ATE = datetime(2026, 11, 24, tzinfo=UTC), datetime(2026, 11, 30, tzinfo=UTC)


def _consulta(pergunta, usuario="p-ana", projeto="Painel", criada_em=INSTANTE, **campos):
    return Consulta(pergunta, ["o/r"], [], "m", 100, criada_em, usuario=usuario, projeto=projeto, **campos)


def _banco_atual(tmp_path):
    caminho = tmp_path / "catalogo.db"
    catalogo = CatalogoSqlite(caminho)
    a = catalogo.registrar_consulta(_consulta("Onde fica o login? segredo", resposta=Resposta("x [1]", [])))
    catalogo.registrar_consulta(_consulta("Kubernetes?", usuario="p-bia", resposta=Resposta(
        "não", [], abstencao=True, origem_abstencao=OrigemAbstencao.LIMIAR)))
    catalogo.registrar_consulta(_consulta("rodada", usuario="p-aval", origem=OrigemConsulta.AVALIACAO))
    catalogo.registrar_consulta(_consulta("antes", criada_em=DESDE - timedelta(days=1)))
    catalogo.registrar_consulta(_consulta("erro", projeto="Fabroku", erro="RuntimeError: x"))
    FeedbacksSqlite(caminho).gravar(Feedback(a, "p-ana", Voto.POSITIVO, INSTANTE, "comentário privado"))
    return caminho


def test_le_so_as_do_chat_no_periodo_sem_texto(tmp_path):
    caminho = _banco_atual(tmp_path)
    antes = caminho.read_bytes()
    consultas = LeituraUsoSqlite(caminho).consultas(DESDE, ATE)
    assert [c.usuario for c in consultas] == ["p-ana", "p-bia", "p-ana"]
    assert consultas[0].voto is Voto.POSITIVO and consultas[1].origem_abstencao == "limiar"
    assert consultas[2].erro and consultas[2].projeto == "Fabroku"
    assert not any(hasattr(c, "pergunta") or hasattr(c, "comentario") for c in consultas)
    assert caminho.read_bytes() == antes  # só leitura


def test_le_uma_copia_anterior_a_migracao_025(tmp_path):
    caminho = tmp_path / "antigo.db"
    migracoes = sorted(
        (m for m in resources.files("rag_fabrica.adaptadores.sqlite").joinpath("migracoes").iterdir()
         if m.name.endswith(".sql")),
        key=lambda m: m.name,
    )
    with sqlite3.connect(caminho) as conexao:
        for migracao in migracoes[:24]:
            conexao.executescript(migracao.read_text(encoding="utf-8"))
        conexao.execute(
            "INSERT INTO consultas (criada_em, pergunta, escopo, ativos, modelo, latencia_ms, usuario, projeto, "
            "abstencao) VALUES (?, 'x', '[]', '[]', 'm', 1, 'p-ana', 'Painel', 0)",
            (INSTANTE.isoformat(),),
        )
        assert "origem" not in {l[1] for l in conexao.execute("PRAGMA table_info(consultas)")}
    [consulta] = LeituraUsoSqlite(caminho).consultas(DESDE, ATE)
    assert consulta.projeto == "Painel" and consulta.abstencao is False
    with sqlite3.connect(caminho) as conexao:
        assert "origem" not in {l[1] for l in conexao.execute("PRAGMA table_info(consultas)")}  # não migrou


def test_banco_ausente(tmp_path):
    with pytest.raises(FileNotFoundError):
        LeituraUsoSqlite(tmp_path / "nada.db")
