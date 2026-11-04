"""Progresso do job na fila: só em execução e preservado no erro (SPEC-029)."""

import json
from dataclasses import replace
import sqlite3
from datetime import UTC, datetime, timedelta

import pytest

from rag_fabrica.adaptadores.sqlite import FilaSqlite
from rag_fabrica.dominio import EtapaIngestao, ProgressoIngestao, StatusJob, TipoJob
from tests import fakes

INSTANTE = datetime(2026, 10, 20, 12, 0, tzinfo=UTC)
DEPOIS = INSTANTE + timedelta(seconds=30)
PROGRESSO = ProgressoIngestao(EtapaIngestao.EMBEDDING, ramos=3, textos_embeddados=100, textos_total=250)


@pytest.fixture(params=["sqlite", "falsa"])
def fila(request, tmp_path):
    return FilaSqlite(tmp_path / "c.db") if request.param == "sqlite" else fakes.FilaFalsa()


def _em_execucao(fila):
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": fakes.REPO.nome_completo}, "admin", INSTANTE)
    return fila.proximo(INSTANTE)


def test_registrar_progresso_do_job_em_execucao(fila):
    job = _em_execucao(fila)
    fila.registrar_progresso(job.id, PROGRESSO, DEPOIS)
    gravado = fila.obter(job.id)
    assert gravado.progresso == PROGRESSO
    assert gravado.progresso_em == DEPOIS
    assert gravado.status is StatusJob.EXECUTANDO


def test_progresso_novo_substitui_o_anterior(fila):
    job = _em_execucao(fila)
    fila.registrar_progresso(job.id, ProgressoIngestao(EtapaIngestao.DISCUSSOES), INSTANTE)
    fila.registrar_progresso(job.id, PROGRESSO, DEPOIS)
    assert fila.obter(job.id).progresso == PROGRESSO


def test_falha_mantem_o_ultimo_progresso(fila):
    job = _em_execucao(fila)
    fila.registrar_progresso(job.id, PROGRESSO, DEPOIS)
    fila.falhar(job.id, "429 sem cota", DEPOIS)
    falho = fila.obter(job.id)
    assert (falho.status, falho.erro, falho.progresso) == (StatusJob.ERRO, "429 sem cota", PROGRESSO)


def test_interrupcao_mantem_o_ultimo_progresso(fila):
    job = _em_execucao(fila)
    fila.registrar_progresso(job.id, PROGRESSO, DEPOIS)
    fila.interromper_executando(DEPOIS)
    assert fila.obter(job.id).progresso == PROGRESSO


def test_progresso_de_job_encerrado_e_ignorado(fila):
    job = _em_execucao(fila)
    fila.concluir(job.id, {"chunks": 1}, DEPOIS)
    fila.registrar_progresso(job.id, PROGRESSO, DEPOIS)
    assert fila.obter(job.id).progresso is None


def test_progresso_de_job_pendente_e_ignorado(fila):
    job = fila.enfileirar(TipoJob.INGESTAO, {"repositorio": fakes.REPO.nome_completo}, "admin", INSTANTE)
    fila.registrar_progresso(job.id, PROGRESSO, DEPOIS)
    assert fila.obter(job.id).progresso is None


def test_coluna_guarda_so_etapa_e_contagens(tmp_path):
    """Nenhum texto ingerido vai para `jobs` (RF18)."""
    fila = FilaSqlite(tmp_path / "c.db")
    job = _em_execucao(fila)
    fila.registrar_progresso(job.id, PROGRESSO, DEPOIS)
    with sqlite3.connect(tmp_path / "c.db") as conexao:
        bruto = conexao.execute("SELECT progresso FROM jobs WHERE id = ?", (job.id,)).fetchone()[0]
    assert json.loads(bruto) == {"etapa": "embedding", "ramos": 3, "textos_embeddados": 100, "textos_total": 250, "memoria_mb": None,
        "cpu_pct": None, "threads": None, "nucleos": None,
    }


def test_memoria_do_worker_vai_e_volta_com_o_progresso(tmp_path):
    fila = FilaSqlite(tmp_path / "c.db")
    job = _em_execucao(fila)
    fila.registrar_progresso(job.id, replace(PROGRESSO, memoria_mb=2100), DEPOIS)
    assert fila.obter(job.id).progresso.memoria_mb == 2100


def test_cpu_threads_e_nucleos_vao_e_voltam_com_o_progresso(tmp_path):
    fila = FilaSqlite(tmp_path / "c.db")
    job = _em_execucao(fila)
    fila.registrar_progresso(job.id, replace(PROGRESSO, cpu_pct=195, threads=2, nucleos=8), DEPOIS)
    progresso = fila.obter(job.id).progresso
    assert (progresso.cpu_pct, progresso.threads, progresso.nucleos) == (195, 2, 8)
