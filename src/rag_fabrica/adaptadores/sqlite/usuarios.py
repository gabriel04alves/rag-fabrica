"""Persistência de usuarios no SQLite (ADR-0008)."""

import sqlite3
from contextlib import closing
from datetime import datetime
from rag_fabrica.dominio import Consentimento, Papel, UsuarioCadastrado
from .database import Banco
from .mappers import usuario


class UsuariosSqlite(Banco):
    """A tabela `usuarios`, editada pelo admin (RF11)."""

    def obter(self, email: str) -> UsuarioCadastrado | None:
        with closing(self.conectar()) as conexao:
            linha = conexao.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
        return usuario(linha) if linha else None

    def listar(self) -> list[UsuarioCadastrado]:
        with closing(self.conectar()) as conexao:
            linhas = conexao.execute("SELECT * FROM usuarios ORDER BY email").fetchall()
        return [usuario(linha) for linha in linhas]

    def salvar(self, email: str, papel: Papel, ativo: bool, em: datetime) -> UsuarioCadastrado:
        with closing(self.conectar()) as conexao, conexao:
            conexao.execute(
                """
                INSERT INTO usuarios (email, papel, ativo, criado_em, atualizado_em)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT (email) DO UPDATE SET
                    papel = excluded.papel,
                    ativo = excluded.ativo,
                    atualizado_em = excluded.atualizado_em
                """,
                (email, papel.value, int(ativo), em.isoformat(), em.isoformat()),
            )
            linha = conexao.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
        return usuario(linha)

    def registrar_consentimento(self, email: str, versao: int, em: datetime) -> None:
        with closing(self.conectar()) as conexao, conexao:
            conexao.execute(
                "UPDATE usuarios SET consentimento_versao = ?, consentido_em = ? WHERE email = ?",
                (versao, em.isoformat(), email),
            )
