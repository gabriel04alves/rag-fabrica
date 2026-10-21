"""Feedback no SQLite (RF17, RNF04): um voto por consulta, ligado a `consultas`."""

import sqlite3
from datetime import UTC, datetime, timedelta

import pytest

from rag_fabrica import portas
from rag_fabrica.adaptadores.sqlite import CatalogoSqlite, ConversasSqlite, FeedbacksSqlite
from rag_fabrica.dominio import Consulta, Feedback, Mensagem, PapelMensagem, Repositorio, Resposta, Voto

INSTANTE = datetime(2026, 10, 21, 12, 0, tzinfo=UTC)
REPO = Repositorio("fabrica-ifc", "portal")
EMAIL = "bolsista@ifc.edu.br"


@pytest.fixture
def caminho(tmp_path):
    return tmp_path / "catalogo.db"


def consulta(usuario: str = "p-1", conversa_id: int | None = 1) -> Consulta:
    return Consulta(
        pergunta="Onde fica o login?",
        repositorios=[REPO.nome_completo],
        trechos=[],
        modelo="modelo-x",
        latencia_ms=10,
        criada_em=INSTANTE,
        usuario=usuario,
        resposta=Resposta("Em auth.", []),
        conversa_id=conversa_id,
    )


def test_cumpre_a_porta(caminho):
    assert isinstance(FeedbacksSqlite(caminho), portas.Feedbacks)


def test_registrar_consulta_devolve_ids_distintos(caminho):
    catalogo = CatalogoSqlite(caminho)
    primeira = catalogo.registrar_consulta(consulta())
    segunda = catalogo.registrar_consulta(consulta())
    assert isinstance(primeira, int)
    assert segunda == primeira + 1


def test_dono_e_o_usuario_da_consulta(caminho):
    consulta_id = CatalogoSqlite(caminho).registrar_consulta(consulta("p-9"))
    feedbacks = FeedbacksSqlite(caminho)
    assert feedbacks.dono(consulta_id) == "p-9"
    assert feedbacks.dono(consulta_id + 1) is None


def test_votar_de_novo_troca_o_voto_sem_duplicar(caminho):
    consulta_id = CatalogoSqlite(caminho).registrar_consulta(consulta())
    feedbacks = FeedbacksSqlite(caminho)
    feedbacks.gravar(Feedback(consulta_id, "p-1", Voto.POSITIVO, INSTANTE))
    depois = INSTANTE + timedelta(minutes=1)
    feedbacks.gravar(Feedback(consulta_id, "p-1", Voto.NEGATIVO, depois, "faltou o arquivo"))
    assert feedbacks.da_conversa(1) == {
        consulta_id: Feedback(consulta_id, "p-1", Voto.NEGATIVO, depois, "faltou o arquivo")
    }
    with sqlite3.connect(caminho) as conexao:
        linhas = conexao.execute("SELECT criado_em, atualizado_em FROM feedback").fetchall()
    assert linhas == [(INSTANTE.isoformat(), depois.isoformat())]


def test_retirar_apaga_o_voto(caminho):
    consulta_id = CatalogoSqlite(caminho).registrar_consulta(consulta())
    feedbacks = FeedbacksSqlite(caminho)
    feedbacks.gravar(Feedback(consulta_id, "p-1", Voto.POSITIVO, INSTANTE, "boa"))
    feedbacks.retirar(consulta_id)
    feedbacks.retirar(consulta_id)  # sem voto, não falha
    assert feedbacks.da_conversa(1) == {}


def test_da_conversa_so_traz_as_consultas_dela(caminho):
    catalogo = CatalogoSqlite(caminho)
    desta = catalogo.registrar_consulta(consulta(conversa_id=1))
    doutra = catalogo.registrar_consulta(consulta(conversa_id=2))
    feedbacks = FeedbacksSqlite(caminho)
    feedbacks.gravar(Feedback(desta, "p-1", Voto.POSITIVO, INSTANTE))
    feedbacks.gravar(Feedback(doutra, "p-1", Voto.NEGATIVO, INSTANTE))
    assert list(feedbacks.da_conversa(1)) == [desta]


def test_voto_exige_consulta_existente_e_valor_do_polegar(caminho):
    CatalogoSqlite(caminho)
    with sqlite3.connect(caminho) as conexao:
        conexao.execute("PRAGMA foreign_keys = ON")
        with pytest.raises(sqlite3.IntegrityError):
            conexao.execute(
                "INSERT INTO feedback (consulta_id, usuario, voto, criado_em, atualizado_em) "
                "VALUES (999, 'p-1', 1, 'x', 'x')"
            )
    consulta_id = CatalogoSqlite(caminho).registrar_consulta(consulta())
    with sqlite3.connect(caminho) as conexao, pytest.raises(sqlite3.IntegrityError):
        conexao.execute(
            "INSERT INTO feedback (consulta_id, usuario, voto, criado_em, atualizado_em) "
            "VALUES (?, 'p-1', 2, 'x', 'x')",
            (consulta_id,),
        )


def test_feedback_guarda_o_pseudonimo_e_nunca_o_email(caminho):
    consulta_id = CatalogoSqlite(caminho).registrar_consulta(consulta("p-1"))
    FeedbacksSqlite(caminho).gravar(Feedback(consulta_id, "p-1", Voto.POSITIVO, INSTANTE, "útil"))
    with sqlite3.connect(caminho) as conexao:
        linha = conexao.execute("SELECT * FROM feedback").fetchone()
    assert "p-1" in linha
    assert not any(EMAIL in str(valor) or "@" in str(valor) for valor in linha)


def test_mensagem_guarda_o_id_da_consulta(caminho):
    conversas = ConversasSqlite(caminho)
    conversa = conversas.criar("p-1", 3, "Portal", (REPO,), "a", INSTANTE)
    resposta = Resposta("Em auth.", [], consulta_id=42)
    conversas.acrescentar(conversa.id, [Mensagem(PapelMensagem.ASSISTENTE, resposta.texto, INSTANTE, resposta)])
    assert conversas.mensagens(conversa.id)[0].resposta.consulta_id == 42


def test_mensagem_antiga_sem_o_id_le_none(caminho):
    conversas = ConversasSqlite(caminho)
    conversa = conversas.criar("p-1", 3, "Portal", (REPO,), "a", INSTANTE)
    with sqlite3.connect(caminho) as conexao:
        conexao.execute(
            "INSERT INTO mensagens (conversa_id, papel, texto, resposta, criada_em) VALUES (?, ?, ?, ?, ?)",
            (
                conversa.id,
                "assistant",
                "Em auth.",
                '{"texto": "Em auth.", "fontes_citadas": true, "abstencao": false, "fontes": []}',
                INSTANTE.isoformat(),
            ),
        )
    assert conversas.mensagens(conversa.id)[0].resposta.consulta_id is None
