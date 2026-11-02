"""Persistência de fila no SQLite (ADR-0008)."""

import json
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path
from typing import Any
from rag_fabrica.dominio import FilaCheia, Job, ProgressoIngestao, StatusJob, TipoJob
from .database import Banco
from .mappers import job
from .mappers import data, progresso_json, progresso


class FilaSqlite(Banco):
    """A tabela `jobs`: a interface enfileira, o worker reserva e executa (RF02).

    Duas travas (SPEC-049), ambas atômicas no próprio comando SQL: no máximo `max_executando`
    jobs em execução ao mesmo tempo, mesmo com mais de um worker, e no máximo `limite_ativos`
    jobs pendentes ou em execução, para a fila não crescer sem teto.
    """

    def __init__(self, caminho: Path, max_executando: int = 1, limite_ativos: int | None = None):
        super().__init__(caminho)
        if max_executando < 1 or (limite_ativos is not None and limite_ativos < 1):
            raise ValueError("Os limites da fila precisam ser inteiros maiores que zero")
        self._max_executando = max_executando
        self._limite_ativos = limite_ativos

    def enfileirar(
        self, tipo: TipoJob, parametros: dict[str, Any], solicitado_por: str, criado_em: datetime
    ) -> Job:
        with closing(self.conectar()) as conexao, conexao:
            linha = conexao.execute(
                """
                INSERT INTO jobs (tipo, parametros, status, solicitado_por, criado_em)
                SELECT ?, ?, ?, ?, ?
                WHERE ? IS NULL OR (SELECT COUNT(*) FROM jobs WHERE status IN (?, ?)) < ?
                RETURNING *
                """,
                (tipo.value, json.dumps(parametros), StatusJob.PENDENTE.value,
                 solicitado_por, criado_em.isoformat(),
                 self._limite_ativos, StatusJob.PENDENTE.value, StatusJob.EXECUTANDO.value,
                 self._limite_ativos),
            ).fetchone()
        if linha is None:
            raise FilaCheia(
                f"A fila já tem {self._limite_ativos} jobs pendentes ou em execução (RAG_FILA_MAXIMA); "
                "espere o worker esvaziá-la"
            )
        return job(linha)

    def proximo(self, iniciado_em: datetime) -> Job | None:
        """Reserva o job pendente mais antigo, se há vaga de execução.

        Um só UPDATE, então dois workers não pegam o mesmo job nem passam do limite.
        """
        with closing(self.conectar()) as conexao, conexao:
            linha = conexao.execute(
                """
                UPDATE jobs SET status = ?, iniciado_em = ?
                WHERE id = (SELECT id FROM jobs WHERE status = ? ORDER BY id LIMIT 1)
                  AND (SELECT COUNT(*) FROM jobs WHERE status = ?) < ?
                RETURNING *
                """,
                (StatusJob.EXECUTANDO.value, iniciado_em.isoformat(), StatusJob.PENDENTE.value,
                 StatusJob.EXECUTANDO.value, self._max_executando),
            ).fetchone()
        return job(linha) if linha else None

    def contar(self) -> dict[StatusJob, int]:
        with closing(self.conectar()) as conexao:
            linhas = conexao.execute(
                "SELECT status, COUNT(*) AS n FROM jobs WHERE status IN (?, ?) GROUP BY status",
                (StatusJob.PENDENTE.value, StatusJob.EXECUTANDO.value),
            ).fetchall()
        return {StatusJob(l["status"]): l["n"] for l in linhas}

    def concluir(self, job_id: int, resultado: dict[str, Any], concluido_em: datetime) -> None:
        self._encerrar(job_id, StatusJob.CONCLUIDO, concluido_em, resultado=json.dumps(resultado))

    def falhar(self, job_id: int, erro: str, concluido_em: datetime) -> None:
        self._encerrar(job_id, StatusJob.ERRO, concluido_em, erro=erro)

    def registrar_progresso(self, job_id: int, progresso: ProgressoIngestao, em: datetime) -> None:
        """Só no job em execução, para que uma escrita atrasada não mexa num job encerrado."""
        with closing(self.conectar()) as conexao, conexao:
            conexao.execute(
                "UPDATE jobs SET progresso = ?, progresso_em = ? WHERE id = ? AND status = ?",
                (json.dumps(progresso_json(progresso)), em.isoformat(), job_id, StatusJob.EXECUTANDO.value),
            )

    def interromper_executando(self, concluido_em: datetime) -> int:
        """Jobs que ficaram em execução quando o worker parou viram erro (RNF02)."""
        with closing(self.conectar()) as conexao, conexao:
            cursor = conexao.execute(
                "UPDATE jobs SET status = ?, erro = ?, concluido_em = ? WHERE status = ?",
                (StatusJob.ERRO.value, "interrompido: o worker parou durante a execução",
                 concluido_em.isoformat(), StatusJob.EXECUTANDO.value),
            )
        return cursor.rowcount

    def obter(self, job_id: int) -> Job:
        with closing(self.conectar()) as conexao:
            linha = conexao.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        if linha is None:
            raise KeyError(f"job {job_id} não existe")
        return job(linha)

    def listar(self, limite: int) -> list[Job]:
        with closing(self.conectar()) as conexao:
            linhas = conexao.execute(
                "SELECT * FROM jobs ORDER BY id DESC LIMIT ?", (limite,)
            ).fetchall()
        return [job(linha) for linha in linhas]

    def ultimos_por_repositorio(self) -> dict[str, Job]:
        """O job mais recente de cada repositório; o do inventário não tem repositório."""
        with closing(self.conectar()) as conexao:
            linhas = conexao.execute(
                """
                SELECT * FROM jobs WHERE id IN (
                    SELECT max(id) FROM jobs
                    WHERE json_extract(parametros, '$.repositorio') IS NOT NULL
                    GROUP BY json_extract(parametros, '$.repositorio')
                )
                """
            ).fetchall()
        return {job.parametros["repositorio"]: job for job in map(job, linhas)}

    def ultimos_por_documento(self) -> dict[int, Job]:
        """O job mais recente de cada documento enviado (RF04)."""
        with closing(self.conectar()) as conexao:
            linhas = conexao.execute(
                """
                SELECT * FROM jobs WHERE id IN (
                    SELECT max(id) FROM jobs
                    WHERE json_extract(parametros, '$.documento_id') IS NOT NULL
                    GROUP BY json_extract(parametros, '$.documento_id')
                )
                """
            ).fetchall()
        return {job.parametros["documento_id"]: job for job in map(job, linhas)}

    def _encerrar(
        self, job_id: int, status: StatusJob, concluido_em: datetime,
        resultado: str | None = None, erro: str | None = None,
    ) -> None:
        with closing(self.conectar()) as conexao, conexao:
            conexao.execute(
                "UPDATE jobs SET status = ?, concluido_em = ?, resultado = ?, erro = ? WHERE id = ?",
                (status.value, concluido_em.isoformat(), resultado, erro, job_id),
            )
