"""Links de conversa no SQLite (RF20, ADR-0034). Quem confere dono e permissão é o núcleo."""

import sqlite3
from contextlib import closing
from datetime import datetime

from rag_fabrica.dominio import Compartilhamento

from .database import Banco


def _compartilhamento(linha: sqlite3.Row) -> Compartilhamento:
    revogado = linha["revogado_em"]
    return Compartilhamento(
        id=linha["id"],
        conversa_id=linha["conversa_id"],
        ate_mensagem=linha["ate_mensagem"],
        criado_em=datetime.fromisoformat(linha["criado_em"]),
        revogado_em=datetime.fromisoformat(revogado) if revogado else None,
    )


class CompartilhamentosSqlite(Banco):
    """A tabela `compartilhamentos`, com só o hash do token."""

    def criar(
        self, conversa_id: int, token_hash: str, ate_mensagem: int, criado_em: datetime
    ) -> Compartilhamento:
        with closing(self.conectar()) as conexao, conexao:
            cursor = conexao.execute(
                """
                INSERT INTO compartilhamentos (conversa_id, token_hash, ate_mensagem, criado_em)
                VALUES (?, ?, ?, ?)
                """,
                (conversa_id, token_hash, ate_mensagem, criado_em.isoformat()),
            )
        return Compartilhamento(cursor.lastrowid, conversa_id, ate_mensagem, criado_em)

    def ativo_da_conversa(self, conversa_id: int) -> Compartilhamento | None:
        with closing(self.conectar()) as conexao:
            linha = conexao.execute(
                "SELECT * FROM compartilhamentos WHERE conversa_id = ? AND revogado_em IS NULL",
                (conversa_id,),
            ).fetchone()
        return _compartilhamento(linha) if linha else None

    def por_hash(self, token_hash: str) -> Compartilhamento | None:
        with closing(self.conectar()) as conexao:
            linha = conexao.execute(
                "SELECT * FROM compartilhamentos WHERE token_hash = ?", (token_hash,)
            ).fetchone()
        return _compartilhamento(linha) if linha else None

    def revogar(self, compartilhamento_id: int, revogado_em: datetime) -> None:
        with closing(self.conectar()) as conexao, conexao:
            conexao.execute(
                "UPDATE compartilhamentos SET revogado_em = ? WHERE id = ? AND revogado_em IS NULL",
                (revogado_em.isoformat(), compartilhamento_id),
            )
