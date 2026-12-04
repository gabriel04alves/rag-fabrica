"""`LeituraUsoSqlite`: a cópia do `catalogo.db` do teste, só para leitura e sem migrar (SPEC-057).

Abre o arquivo com `mode=ro`: nada é gravado, nem o WAL. Uma cópia anterior à
migração 025 não tem a coluna `origem`; nela, todas as consultas são do chat,
porque a avaliação roda local. Não lê a pergunta, a resposta nem o comentário.
"""

import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

from rag_fabrica.dominio import Voto
from rag_fabrica.dominio.avaliacao import ConsultaDeUso


class LeituraUsoSqlite:
    def __init__(self, caminho: Path):
        if not caminho.is_file():
            raise FileNotFoundError(caminho)
        self._caminho = caminho

    def consultas(self, desde: datetime, ate: datetime) -> list[ConsultaDeUso]:
        with closing(sqlite3.connect(f"{self._caminho.resolve().as_uri()}?mode=ro", uri=True)) as conexao:
            conexao.row_factory = sqlite3.Row
            colunas = {linha["name"] for linha in conexao.execute("PRAGMA table_info(consultas)")}
            tabelas = {linha["name"] for linha in conexao.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
            filtro = "AND c.origem = 'chat'" if "origem" in colunas else ""
            voto = "f.voto" if "feedback" in tabelas else "NULL"
            junta = "LEFT JOIN feedback f ON f.consulta_id = c.id" if "feedback" in tabelas else ""
            linhas = conexao.execute(
                f"""
                SELECT c.criada_em, c.projeto, c.usuario, c.abstencao, c.origem_abstencao,
                       c.erro IS NOT NULL AS com_erro, {voto} AS voto
                FROM consultas c {junta}
                WHERE c.criada_em >= ? AND c.criada_em < ? {filtro}
                ORDER BY c.criada_em, c.id
                """,
                (desde.astimezone(UTC).isoformat(), ate.astimezone(UTC).isoformat()),
            ).fetchall()
        return [
            ConsultaDeUso(
                criada_em=datetime.fromisoformat(l["criada_em"]),
                projeto=l["projeto"],
                usuario=l["usuario"] or "",
                abstencao=None if l["abstencao"] is None else bool(l["abstencao"]),
                origem_abstencao=l["origem_abstencao"],
                erro=bool(l["com_erro"]),
                voto=None if l["voto"] is None else Voto(l["voto"]),
            )
            for l in linhas
        ]
