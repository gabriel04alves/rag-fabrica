"""Travas da fila: ingestões simultâneas e tamanho máximo (SPEC-049)."""

from datetime import UTC, datetime

import pytest

from rag_fabrica.adaptadores.sqlite import FilaSqlite
from rag_fabrica.dominio import FilaCheia, RepositorioOcupado, StatusJob, TipoJob
from tests import fakes

INSTANTE = datetime(2026, 10, 31, 12, 0, tzinfo=UTC)


def _fila(tipo, tmp_path, **limites):
    return FilaSqlite(tmp_path / "c.db", **limites) if tipo == "sqlite" else fakes.FilaFalsa(**limites)


@pytest.fixture(params=["sqlite", "falsa"])
def tipo(request):
    return request.param


def _enfileirar(fila, n):
    return [fila.enfileirar(TipoJob.INGESTAO, {"repositorio": f"o/r{i}"}, "admin", INSTANTE) for i in range(n)]


def test_so_um_job_executa_por_padrao(tipo, tmp_path):
    fila = _fila(tipo, tmp_path)
    _enfileirar(fila, 3)
    primeiro = fila.proximo(INSTANTE)
    assert primeiro is not None
    assert fila.proximo(INSTANTE) is None  # o segundo worker espera
    fila.concluir(primeiro.id, {}, INSTANTE)
    assert fila.proximo(INSTANTE).id == primeiro.id + 1


def test_o_limite_de_execucoes_e_configuravel(tipo, tmp_path):
    fila = _fila(tipo, tmp_path, max_executando=2)
    _enfileirar(fila, 3)
    assert fila.proximo(INSTANTE) is not None
    assert fila.proximo(INSTANTE) is not None
    assert fila.proximo(INSTANTE) is None


def test_job_com_erro_libera_a_vaga(tipo, tmp_path):
    fila = _fila(tipo, tmp_path)
    _enfileirar(fila, 2)
    job = fila.proximo(INSTANTE)
    fila.falhar(job.id, "boom", INSTANTE)
    assert fila.proximo(INSTANTE) is not None


def test_fila_cheia_recusa_o_pedido(tipo, tmp_path):
    fila = _fila(tipo, tmp_path, limite_ativos=2)
    _enfileirar(fila, 2)
    with pytest.raises(FilaCheia, match="2"):
        _enfileirar(fila, 1)
    assert issubclass(FilaCheia, RepositorioOcupado)  # os tratadores atuais já pulam o pedido


def test_job_encerrado_nao_conta_para_o_limite(tipo, tmp_path):
    fila = _fila(tipo, tmp_path, limite_ativos=1)
    (job,) = _enfileirar(fila, 1)
    fila.proximo(INSTANTE)
    fila.concluir(job.id, {}, INSTANTE)
    _enfileirar(fila, 1)


def test_contagem_por_status(tipo, tmp_path):
    fila = _fila(tipo, tmp_path, max_executando=2)
    _enfileirar(fila, 3)
    fila.proximo(INSTANTE)
    job = fila.proximo(INSTANTE)
    fila.falhar(job.id, "x", INSTANTE)
    assert fila.contar() == {StatusJob.PENDENTE: 1, StatusJob.EXECUTANDO: 1}
