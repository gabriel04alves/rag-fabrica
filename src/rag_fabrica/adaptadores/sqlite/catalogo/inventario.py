"""Operações do catálogo SQLite para inventario."""

from collections.abc import Sequence
from contextlib import closing
from datetime import datetime
from rag_fabrica.dominio import LinhaInventario, Ramo, Repositorio
from ..database import Banco, id_repositorio
from ..mappers import data, iso, atividades_json, atividades
from .. import mappers


class InventarioSqlite(Banco):
    """Persistência de inventario sobre o banco operacional."""

    def salvar_inventario(self, linhas: Sequence[LinhaInventario]) -> None:
        """Substitui o levantamento anterior: o inventário é uma foto da organização."""
        with closing(self.conectar()) as conexao, conexao:
            conexao.execute("DELETE FROM inventario")
            for linha in linhas:
                repositorio_id = id_repositorio(conexao, linha.repositorio)
                conexao.execute(
                    """
                    INSERT OR REPLACE INTO inventario
                        (repositorio_id, visibilidade, linguagem, arquivos, linhas_codigo,
                         tem_readme, tem_docs, tem_adr, issues_discutidas, prs_discutidos,
                         primeiro_commit, ultimo_commit, semestres, anos, erro, levantado_em,
                         ramos, ramo_padrao, ramo_mais_recente, sha)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        repositorio_id,
                        linha.visibilidade,
                        linha.linguagem,
                        linha.arquivos,
                        linha.linhas_codigo,
                        linha.tem_readme,
                        linha.tem_docs,
                        linha.tem_adr,
                        linha.issues_discutidas,
                        linha.prs_discutidos,
                        iso(linha.primeiro_commit),
                        iso(linha.ultimo_commit),
                        atividades_json(linha.semestres),
                        atividades_json(linha.anos),
                        linha.erro,
                        linha.levantado_em.isoformat(),
                        linha.ramos,
                        linha.ramo_padrao,
                        linha.ramo_mais_recente,
                        linha.sha,
                    ),
                )
                conexao.executemany(
                    "INSERT INTO inventario_ramos VALUES (?, ?, ?, ?, ?)",
                    [
                        (repositorio_id, r.nome, r.sha, r.ultimo_commit.isoformat(), r.padrao)
                        for r in linha.pontas
                    ],
                )

    def listar_inventario(self) -> list[LinhaInventario]:
        with closing(self.conectar()) as conexao:
            linhas = conexao.execute(
                """
                SELECT r.owner, r.nome, i.* FROM inventario i
                JOIN repositorios r ON r.id = i.repositorio_id
                ORDER BY r.owner, r.nome
                """
            ).fetchall()
            pontas: dict[int, list[Ramo]] = {}
            for ramo in conexao.execute("SELECT * FROM inventario_ramos ORDER BY rowid"):
                pontas.setdefault(ramo["repositorio_id"], []).append(mappers.ramo(ramo))
        return [
            LinhaInventario(
                repositorio=Repositorio(linha["owner"], linha["nome"]),
                visibilidade=linha["visibilidade"],
                linguagem=linha["linguagem"],
                arquivos=linha["arquivos"],
                linhas_codigo=linha["linhas_codigo"],
                tem_readme=bool(linha["tem_readme"]),
                tem_docs=bool(linha["tem_docs"]),
                tem_adr=bool(linha["tem_adr"]),
                issues_discutidas=linha["issues_discutidas"],
                prs_discutidos=linha["prs_discutidos"],
                primeiro_commit=data(linha["primeiro_commit"]),
                ultimo_commit=data(linha["ultimo_commit"]),
                semestres=atividades(linha["semestres"]),
                anos=atividades(linha["anos"]),
                levantado_em=datetime.fromisoformat(linha["levantado_em"]),
                erro=linha["erro"],
                ramos=linha["ramos"],
                ramo_padrao=linha["ramo_padrao"],
                ramo_mais_recente=linha["ramo_mais_recente"],
                sha=linha["sha"],
                pontas=pontas.get(linha["repositorio_id"], []),
            )
            for linha in linhas
        ]
