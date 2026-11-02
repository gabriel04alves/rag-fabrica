"""Persistência de perfis no SQLite (ADR-0008)."""

import json
import sqlite3
from contextlib import closing
from datetime import datetime
from rag_fabrica.dominio import MapaModelos, ParametrosPerfil, Perfil
from .database import Banco
from .mappers import perfil


class PerfisSqlite(Banco):
    """A tabela `perfis`: só recebe INSERT; gatilhos recusam UPDATE e DELETE (RNF03)."""

    def ativo(self) -> Perfil | None:
        with closing(self.conectar()) as conexao:
            linha = conexao.execute("SELECT * FROM perfis ORDER BY versao DESC LIMIT 1").fetchone()
        return perfil(linha) if linha else None

    def criar_versao(self, parametros: ParametrosPerfil, criado_em: datetime) -> Perfil:
        with closing(self.conectar()) as conexao, conexao:
            cursor = conexao.execute(
                """
                INSERT INTO perfis (versao, modelo, temperatura, top_k, limiar, modelos, politica, criado_em)
                VALUES ((SELECT COALESCE(MAX(versao), 0) + 1 FROM perfis), ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    parametros.modelo,
                    parametros.temperatura,
                    parametros.top_k,
                    parametros.limiar,
                    json.dumps(parametros.modelos.como_dict()) if parametros.modelos is not None else None,
                    parametros.politica,
                    criado_em.isoformat(),
                ),
            )
            return Perfil(cursor.lastrowid, parametros, criado_em)

    def obter(self, versao: int) -> Perfil | None:
        with closing(self.conectar()) as conexao:
            linha = conexao.execute("SELECT * FROM perfis WHERE versao = ?", (versao,)).fetchone()
        return perfil(linha) if linha else None

    def listar(self) -> list[Perfil]:
        with closing(self.conectar()) as conexao:
            linhas = conexao.execute("SELECT * FROM perfis ORDER BY versao").fetchall()
        return [perfil(linha) for linha in linhas]
