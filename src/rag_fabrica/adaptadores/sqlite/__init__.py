"""Catálogo no SQLite em modo WAL (ADR-0008).

Cada operação abre a sua conexão: o app, o worker e a CLI são processos
diferentes, e o Streamlit roda cada sessão numa thread.
"""

import json
import sqlite3
from contextlib import closing
from datetime import datetime
from importlib import resources
from pathlib import Path

from rag_fabrica.dominio import ClasseAtivo, Consulta, Repositorio, RepositorioIndexado


class CatalogoSqlite:
    def __init__(self, caminho: Path):
        self._caminho = caminho
        caminho.parent.mkdir(parents=True, exist_ok=True)
        self._migrar()

    def _conectar(self) -> sqlite3.Connection:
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
        with closing(self._conectar()) as conexao:
            conexao.execute("PRAGMA journal_mode = WAL")
            versao = conexao.execute("PRAGMA user_version").fetchone()[0]
            for numero, migracao in enumerate(migracoes, start=1):
                if numero <= versao:
                    continue
                conexao.executescript(
                    f"BEGIN;\n{migracao.read_text(encoding='utf-8')}\n"
                    f"PRAGMA user_version = {numero};\nCOMMIT;"
                )

    def registrar_repositorio(self, indexado: RepositorioIndexado) -> None:
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute(
                """
                INSERT INTO repositorios
                    (owner, nome, sha, colecao, chunks_por_classe, ingerido_em)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT (owner, nome) DO UPDATE SET
                    sha = excluded.sha,
                    colecao = excluded.colecao,
                    chunks_por_classe = excluded.chunks_por_classe,
                    ingerido_em = excluded.ingerido_em
                """,
                (
                    indexado.repositorio.owner,
                    indexado.repositorio.nome,
                    indexado.sha,
                    indexado.colecao,
                    json.dumps({c.value: n for c, n in indexado.chunks_por_classe.items()}),
                    indexado.ingerido_em.isoformat(),
                ),
            )

    def listar_repositorios(self) -> list[RepositorioIndexado]:
        with closing(self._conectar()) as conexao:
            linhas = conexao.execute(
                "SELECT * FROM repositorios ORDER BY owner, nome"
            ).fetchall()
        return [
            RepositorioIndexado(
                repositorio=Repositorio(linha["owner"], linha["nome"]),
                sha=linha["sha"],
                colecao=linha["colecao"],
                chunks_por_classe={
                    ClasseAtivo(c): n for c, n in json.loads(linha["chunks_por_classe"]).items()
                },
                ingerido_em=datetime.fromisoformat(linha["ingerido_em"]),
            )
            for linha in linhas
        ]

    def registrar_consulta(self, consulta: Consulta) -> None:
        ativos = [
            {
                "repositorio": t.chunk.repositorio.nome_completo,
                "caminho": t.chunk.caminho,
                "linha_inicial": t.chunk.linha_inicial,
                "linha_final": t.chunk.linha_final,
                "classe": t.chunk.classe.value,
                "sha": t.chunk.sha,
                "hash_ativo": t.chunk.hash_ativo,
                "distancia": t.distancia,
            }
            for t in consulta.trechos
        ]
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute(
                """
                INSERT INTO consultas
                    (criada_em, pergunta, escopo, ativos, modelo, latencia_ms)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    consulta.criada_em.isoformat(),
                    consulta.pergunta,
                    json.dumps(consulta.repositorios, ensure_ascii=False),
                    json.dumps(ativos, ensure_ascii=False),
                    consulta.modelo,
                    consulta.latencia_ms,
                ),
            )
