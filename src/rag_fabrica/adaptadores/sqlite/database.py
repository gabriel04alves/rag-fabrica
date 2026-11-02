"""Conexões SQLite, WAL e migrações do banco operacional (ADR-0008)."""

import sqlite3
from contextlib import closing
from importlib import resources
from pathlib import Path
from rag_fabrica.dominio import Repositorio


class Banco:
    def __init__(self, caminho: Path):
        self._caminho = caminho
        caminho.parent.mkdir(parents=True, exist_ok=True)
        self._migrar()

    def conectar(self) -> sqlite3.Connection:
        conexao = sqlite3.connect(self._caminho, timeout=10)
        conexao.row_factory = sqlite3.Row
        conexao.execute("PRAGMA foreign_keys = ON")
        return conexao

    def _migrar(self) -> None:
        migracoes = sorted(
            (m for m in resources.files(__package__).joinpath("migracoes").iterdir()
             if m.name.endswith(".sql")),
            key=lambda m: m.name,
        )
        with closing(self.conectar()) as conexao:
            conexao.execute("PRAGMA journal_mode = WAL")
            versao = conexao.execute("PRAGMA user_version").fetchone()[0]
            for numero, migracao in enumerate(migracoes, start=1):
                if numero <= versao:
                    continue
                conexao.executescript(
                    f"BEGIN;\n{migracao.read_text(encoding='utf-8')}\n"
                    f"PRAGMA user_version = {numero};\nCOMMIT;"
                )


def id_repositorio(conexao: sqlite3.Connection, repositorio: Repositorio) -> int:
    """Id do repositório, criando a linha se ele ainda não é conhecido."""
    conexao.execute(
        "INSERT INTO repositorios (owner, nome) VALUES (?, ?) ON CONFLICT DO NOTHING",
        (repositorio.owner, repositorio.nome),
    )
    return conexao.execute(
        "SELECT id FROM repositorios WHERE owner = ? AND nome = ?",
        (repositorio.owner, repositorio.nome),
    ).fetchone()[0]
