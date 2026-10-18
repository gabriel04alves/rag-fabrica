"""Estado de um repositório na gestão (SPEC-005, RF02)."""

from datetime import UTC, datetime

import pytest

from rag_fabrica.dominio import EstadoRepositorio, Job, Repositorio, StatusJob, TipoJob

REPO = Repositorio("fabrica-ifc", "portal")
AGORA = datetime(2026, 10, 18, tzinfo=UTC)


def _job(status: StatusJob, erro: str | None = None) -> Job:
    return Job(1, TipoJob.INGESTAO, {"repositorio": REPO.nome_completo}, status, "admin", AGORA, erro=erro)


def test_tipo_remocao_existe():
    assert TipoJob("remocao") is TipoJob.REMOCAO


@pytest.mark.parametrize(
    ("status", "ativo"),
    [
        (StatusJob.PENDENTE, True),
        (StatusJob.EXECUTANDO, True),
        (StatusJob.CONCLUIDO, False),
        (StatusJob.ERRO, False),
    ],
)
def test_job_ativo_enquanto_pendente_ou_executando(status, ativo):
    assert _job(status).ativo is ativo
    assert EstadoRepositorio(REPO, ultimo_job=_job(status)).ocupado is ativo


def test_estado_sem_job_nao_esta_ocupado_nem_tem_erro():
    estado = EstadoRepositorio(REPO)
    assert not estado.ocupado
    assert estado.erro is None


def test_erro_da_ultima_execucao_vem_do_job():
    assert EstadoRepositorio(REPO, ultimo_job=_job(StatusJob.ERRO, "falhou")).erro == "falhou"
    assert EstadoRepositorio(REPO, ultimo_job=_job(StatusJob.CONCLUIDO)).erro is None
