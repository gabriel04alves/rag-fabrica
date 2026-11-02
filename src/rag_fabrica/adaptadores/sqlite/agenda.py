"""Persistência de agenda no SQLite (ADR-0008)."""

from contextlib import closing
from datetime import datetime
from rag_fabrica.dominio import AgendaSincronizacao
from .database import Banco
from .mappers import data, iso


class AgendaSqlite(Banco):
    """A tabela `agenda_sincronizacao`, de uma linha só (SPEC-015)."""

    def obter(self) -> AgendaSincronizacao:
        with closing(self.conectar()) as conexao:
            linha = conexao.execute("SELECT * FROM agenda_sincronizacao WHERE id = 1").fetchone()
        return AgendaSincronizacao(
            ativa=bool(linha["ativa"]),
            intervalo_horas=linha["intervalo_horas"],
            ultima_em=data(linha["ultima_em"]),
            alterada_por=linha["alterada_por"],
            alterada_em=data(linha["alterada_em"]),
        )

    def salvar(self, agenda: AgendaSincronizacao) -> None:
        with closing(self.conectar()) as conexao, conexao:
            conexao.execute(
                """
                UPDATE agenda_sincronizacao
                SET ativa = ?, intervalo_horas = ?, ultima_em = ?, alterada_por = ?, alterada_em = ?
                WHERE id = 1
                """,
                (
                    int(agenda.ativa),
                    agenda.intervalo_horas,
                    iso(agenda.ultima_em),
                    agenda.alterada_por,
                    iso(agenda.alterada_em),
                ),
            )

    def registrar_execucao(self, quando: datetime) -> None:
        with closing(self.conectar()) as conexao, conexao:
            conexao.execute("UPDATE agenda_sincronizacao SET ultima_em = ? WHERE id = 1", (quando.isoformat(),))
