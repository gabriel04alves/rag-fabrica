"""Persistência de conversas no SQLite (ADR-0008)."""

import json
import sqlite3
from collections.abc import Sequence
from contextlib import closing
from datetime import datetime
from rag_fabrica.dominio import Conversa, Mensagem, PapelMensagem, Repositorio
from .database import Banco
from .mappers import conversa
from .mappers import resposta_json, resposta


class ConversasSqlite(Banco):
    """Conversas e mensagens (RF06). Quem confere o dono é o núcleo."""

    def criar(
        self,
        usuario: str,
        projeto_id: int,
        projeto: str,
        repositorios: Sequence[Repositorio],
        titulo: str,
        criada_em: datetime,
    ) -> Conversa:
        with closing(self.conectar()) as conexao, conexao:
            cursor = conexao.execute(
                """
                INSERT INTO conversas (usuario, projeto_id, projeto, repositorios, titulo, criada_em)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    usuario,
                    projeto_id,
                    projeto,
                    json.dumps([[r.owner, r.nome] for r in repositorios]),
                    titulo,
                    criada_em.isoformat(),
                ),
            )
        return Conversa(cursor.lastrowid, usuario, projeto_id, projeto, tuple(repositorios), titulo, criada_em)

    def obter(self, conversa_id: int) -> Conversa | None:
        with closing(self.conectar()) as conexao:
            linha = conexao.execute("SELECT * FROM conversas WHERE id = ?", (conversa_id,)).fetchone()
        return conversa(linha) if linha else None

    def listar(self, usuario: str) -> list[Conversa]:
        with closing(self.conectar()) as conexao:
            linhas = conexao.execute(
                "SELECT * FROM conversas WHERE usuario = ? ORDER BY criada_em DESC, id DESC",
                (usuario,),
            ).fetchall()
        return [conversa(linha) for linha in linhas]

    def acrescentar(self, conversa_id: int, mensagens: Sequence[Mensagem]) -> None:
        with closing(self.conectar()) as conexao, conexao:
            conexao.executemany(
                "INSERT INTO mensagens (conversa_id, papel, texto, resposta, criada_em) VALUES (?, ?, ?, ?, ?)",
                [
                    (
                        conversa_id,
                        m.papel.value,
                        m.texto,
                        resposta_json(m.resposta) if m.resposta else None,
                        m.criada_em.isoformat(),
                    )
                    for m in mensagens
                ],
            )

    def mensagens(self, conversa_id: int, ate: int | None = None) -> list[Mensagem]:
        with closing(self.conectar()) as conexao:
            linhas = conexao.execute(
                "SELECT * FROM mensagens WHERE conversa_id = ? AND (? IS NULL OR id <= ?) ORDER BY id",
                (conversa_id, ate, ate),
            ).fetchall()
        return [
            Mensagem(
                PapelMensagem(linha["papel"]),
                linha["texto"],
                datetime.fromisoformat(linha["criada_em"]),
                resposta(linha["resposta"]) if linha["resposta"] else None,
            )
            for linha in linhas
        ]

    def ultima_mensagem(self, conversa_id: int) -> int | None:
        with closing(self.conectar()) as conexao:
            linha = conexao.execute(
                "SELECT MAX(id) AS ultima FROM mensagens WHERE conversa_id = ?", (conversa_id,)
            ).fetchone()
        return linha["ultima"]
