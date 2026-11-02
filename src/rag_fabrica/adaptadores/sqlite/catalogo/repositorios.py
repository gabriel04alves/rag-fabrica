"""Operações do catálogo SQLite para repositorios."""

import json
from contextlib import closing
from datetime import datetime
from rag_fabrica.dominio import ClasseAtivo, Ramo, Repositorio, RepositorioIndexado
from ..database import Banco, id_repositorio
from ..mappers import ramo_indexado


class RepositoriosSqlite(Banco):
    """Persistência de repositorios sobre o banco operacional."""

    def registrar_repositorio(self, indexado: RepositorioIndexado) -> None:
        with closing(self.conectar()) as conexao, conexao:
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
            repositorio_id = id_repositorio(conexao, indexado.repositorio)
            conexao.execute("DELETE FROM repositorios_ramos WHERE repositorio_id = ?", (repositorio_id,))
            conexao.executemany(
                "INSERT INTO repositorios_ramos VALUES (?, ?, ?, ?, ?, ?, ?)",
                [
                    (
                        repositorio_id,
                        r.nome,
                        r.sha,
                        r.ultimo_commit.isoformat(),
                        int(r.padrao),
                        r.classe.value if r.classe else None,
                        int(r.no_indice),
                    )
                    for r in indexado.ramos
                ],
            )

    def listar_repositorios(self) -> list[RepositorioIndexado]:
        """Só os repositórios já ingeridos: são os que podem entrar num escopo."""
        with closing(self.conectar()) as conexao:
            linhas = conexao.execute(
                "SELECT * FROM repositorios WHERE sha IS NOT NULL ORDER BY owner, nome"
            ).fetchall()
            ramos: dict[int, list[Ramo]] = {}
            for ramo in conexao.execute("SELECT * FROM repositorios_ramos ORDER BY rowid"):
                ramos.setdefault(ramo["repositorio_id"], []).append(ramo_indexado(ramo))
        return [
            RepositorioIndexado(
                repositorio=Repositorio(linha["owner"], linha["nome"]),
                sha=linha["sha"],
                colecao=linha["colecao"],
                chunks_por_classe={
                    ClasseAtivo(c): n for c, n in json.loads(linha["chunks_por_classe"]).items()
                },
                ingerido_em=datetime.fromisoformat(linha["ingerido_em"]),
                ramos=ramos.get(linha["id"], []),
            )
            for linha in linhas
        ]

    def pausar(self, repositorio: Repositorio, pausado: bool) -> None:
        with closing(self.conectar()) as conexao, conexao:
            conexao.execute(
                "UPDATE repositorios SET pausado = ? WHERE id = ?",
                (int(pausado), id_repositorio(conexao, repositorio)),
            )

    def pausados(self) -> set[Repositorio]:
        with closing(self.conectar()) as conexao:
            linhas = conexao.execute("SELECT owner, nome FROM repositorios WHERE pausado").fetchall()
        return {Repositorio(l["owner"], l["nome"]) for l in linhas}

    def remover_repositorio(self, repositorio: Repositorio) -> str | None:
        """Tira o repositório do índice, dos projetos e da pausa; devolve a collection que havia.

        A linha fica, porque o inventário aponta para ela.
        """
        with closing(self.conectar()) as conexao, conexao:
            linha = conexao.execute(
                "SELECT id, colecao FROM repositorios WHERE owner = ? AND nome = ?",
                (repositorio.owner, repositorio.nome),
            ).fetchone()
            if linha is None:
                return None
            conexao.execute(
                """
                UPDATE repositorios SET sha = NULL, colecao = NULL, chunks_por_classe = NULL,
                    ingerido_em = NULL, pausado = 0
                WHERE id = ?
                """,
                (linha["id"],),
            )
            conexao.execute("DELETE FROM repositorios_ramos WHERE repositorio_id = ?", (linha["id"],))
            conexao.execute("DELETE FROM projeto_repositorios WHERE repositorio_id = ?", (linha["id"],))
        return linha["colecao"]
