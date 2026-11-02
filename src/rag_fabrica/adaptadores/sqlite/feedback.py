"""Persistência de feedback no SQLite (ADR-0008)."""

from contextlib import closing
from datetime import datetime
from rag_fabrica.dominio import Feedback, Voto
from .database import Banco


class FeedbacksSqlite(Banco):
    """O voto de cada consulta (RF17). Quem confere o dono é o núcleo."""

    def dono(self, consulta_id: int) -> str | None:
        with closing(self.conectar()) as conexao:
            linha = conexao.execute("SELECT usuario FROM consultas WHERE id = ?", (consulta_id,)).fetchone()
        return linha["usuario"] if linha else None

    def gravar(self, feedback: Feedback) -> None:
        with closing(self.conectar()) as conexao, conexao:
            conexao.execute(
                """
                INSERT INTO feedback (consulta_id, usuario, voto, comentario, criado_em, atualizado_em)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT (consulta_id) DO UPDATE SET
                    voto = excluded.voto,
                    comentario = excluded.comentario,
                    atualizado_em = excluded.atualizado_em
                """,
                (
                    feedback.consulta_id,
                    feedback.usuario,
                    int(feedback.voto),
                    feedback.comentario,
                    feedback.registrado_em.isoformat(),
                    feedback.registrado_em.isoformat(),
                ),
            )

    def retirar(self, consulta_id: int) -> None:
        with closing(self.conectar()) as conexao, conexao:
            conexao.execute("DELETE FROM feedback WHERE consulta_id = ?", (consulta_id,))

    def da_conversa(self, conversa_id: int) -> dict[int, Feedback]:
        with closing(self.conectar()) as conexao:
            linhas = conexao.execute(
                """
                SELECT f.* FROM feedback f JOIN consultas c ON c.id = f.consulta_id
                WHERE c.conversa_id = ? ORDER BY f.consulta_id
                """,
                (conversa_id,),
            ).fetchall()
        return {
            linha["consulta_id"]: Feedback(
                linha["consulta_id"],
                linha["usuario"],
                Voto(linha["voto"]),
                datetime.fromisoformat(linha["atualizado_em"]),
                linha["comentario"],
            )
            for linha in linhas
        }
