"""Operações do catálogo SQLite para projetos."""

import sqlite3
from collections.abc import Sequence
from contextlib import closing
from datetime import datetime
from rag_fabrica.dominio import Projeto, Repositorio, Visibilidade
from ..database import Banco, id_repositorio


class ProjetosSqlite(Banco):
    """Persistência de projetos sobre o banco operacional."""

    def criar_projeto(self, nome: str, criado_em: datetime) -> Projeto:
        try:
            with closing(self.conectar()) as conexao, conexao:
                cursor = conexao.execute(
                    "INSERT INTO projetos (nome, criado_em) VALUES (?, ?)",
                    (nome, criado_em.isoformat()),
                )
        except sqlite3.IntegrityError as erro:
            raise ValueError(f"Já existe um projeto chamado {nome!r}") from erro
        return Projeto(cursor.lastrowid, nome, [])

    def associar(self, projeto_id: int, repositorios: Sequence[Repositorio]) -> None:
        """Substitui os repositórios do projeto por estes."""
        with closing(self.conectar()) as conexao, conexao:
            conexao.execute("DELETE FROM projeto_repositorios WHERE projeto_id = ?", (projeto_id,))
            for repositorio in repositorios:
                conexao.execute(
                    "INSERT OR IGNORE INTO projeto_repositorios VALUES (?, ?)",
                    (projeto_id, id_repositorio(conexao, repositorio)),
                )

    def renomear_projeto(self, projeto_id: int, nome: str) -> None:
        try:
            with closing(self.conectar()) as conexao, conexao:
                conexao.execute("UPDATE projetos SET nome = ? WHERE id = ?", (nome, projeto_id))
        except sqlite3.IntegrityError as erro:
            raise ValueError(f"Já existe um projeto chamado {nome!r}") from erro

    def remover_projeto(self, projeto_id: int) -> None:
        """A cascata apaga as linhas de `projeto_repositorios`; o resto fica."""
        with closing(self.conectar()) as conexao, conexao:
            conexao.execute("DELETE FROM projetos WHERE id = ?", (projeto_id,))

    def definir_acesso(
        self, projeto_id: int, visibilidade: Visibilidade, membros: Sequence[str]
    ) -> None:
        """Troca a visibilidade e substitui os membros, numa transação só."""
        try:
            with closing(self.conectar()) as conexao, conexao:
                conexao.execute(
                    "UPDATE projetos SET visibilidade = ? WHERE id = ?", (visibilidade.value, projeto_id)
                )
                conexao.execute("DELETE FROM projetos_usuarios WHERE projeto_id = ?", (projeto_id,))
                conexao.executemany(
                    "INSERT OR IGNORE INTO projetos_usuarios VALUES (?, ?)",
                    [(projeto_id, email) for email in membros],
                )
        except sqlite3.IntegrityError as erro:
            raise ValueError("Só usuários cadastrados podem ser membros de um projeto") from erro

    def listar_projetos(self) -> list[Projeto]:
        with closing(self.conectar()) as conexao:
            projetos = conexao.execute(
                "SELECT id, nome, visibilidade FROM projetos ORDER BY nome"
            ).fetchall()
            membros = conexao.execute(
                """
                SELECT pr.projeto_id, r.owner, r.nome FROM projeto_repositorios pr
                JOIN repositorios r ON r.id = pr.repositorio_id
                ORDER BY r.owner, r.nome
                """
            ).fetchall()
            pessoas = conexao.execute("SELECT projeto_id, email FROM projetos_usuarios").fetchall()
        return [
            Projeto(
                p["id"],
                p["nome"],
                [Repositorio(m["owner"], m["nome"]) for m in membros if m["projeto_id"] == p["id"]],
                Visibilidade(p["visibilidade"]),
                frozenset(u["email"] for u in pessoas if u["projeto_id"] == p["id"]),
            )
            for p in projetos
        ]
