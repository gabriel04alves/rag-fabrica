"""O que o painel de ingestão mostra: fila, jobs em execução, sem sinal e falhas (SPEC-049)."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from rag_fabrica.aplicacao.gestao.jobs import PainelDaIngestao
from rag_fabrica.dominio import (
    AcessoNegado,
    EtapaIngestao,
    Papel,
    ProgressoIngestao,
    TipoJob,
    Usuario,
)
from tests import fakes

AGORA = datetime(2026, 10, 31, 12, 0, tzinfo=UTC)
ADMIN = Usuario("admin", Papel.ADMIN)


class RelogioFixo:
    def agora(self):
        return AGORA


def _painel(fila, **limites):
    padrao = {"ingestoes_simultaneas": 1, "fila_maxima": 60, "memoria_maxima_mb": 4500}
    return PainelDaIngestao(fila, RelogioFixo(), **(padrao | limites))


def _job(fila, nome, criado=AGORA - timedelta(minutes=30)):
    return fila.enfileirar(TipoJob.INGESTAO, {"repositorio": nome}, "admin", criado)


def test_so_o_admin_ve_o_painel():
    with pytest.raises(AcessoNegado):
        _painel(fakes.FilaFalsa())(Usuario("u", Papel.USUARIO))


def test_fila_vazia():
    situacao = _painel(fakes.FilaFalsa())(ADMIN)
    assert (situacao.pendentes, situacao.executando) == (0, 0)
    assert situacao.em_execucao == [] and situacao.falhas == []
    assert (situacao.simultaneas, situacao.fila_maxima, situacao.memoria_maxima_mb) == (1, 60, 4500)


def test_conta_pendentes_e_mostra_o_job_em_execucao_com_a_ram():
    fila = fakes.FilaFalsa()
    _job(fila, "o/a")
    _job(fila, "o/b")
    atual = fila.proximo(AGORA - timedelta(minutes=10))
    fila.registrar_progresso(
        atual.id,
        ProgressoIngestao(EtapaIngestao.EMBEDDING, 5, 40, 100, memoria_mb=2100),
        AGORA - timedelta(seconds=20),
    )
    situacao = _painel(fila)(ADMIN)
    assert (situacao.pendentes, situacao.executando) == (1, 1)
    (execucao,) = situacao.em_execucao
    assert execucao.job.parametros["repositorio"] == "o/a"
    assert execucao.decorrido == timedelta(minutes=10)
    assert execucao.sem_sinal is None
    assert situacao.memoria_mb == 2100


def test_mostra_a_cpu_do_worker_com_as_threads_e_os_nucleos():
    fila = fakes.FilaFalsa()
    _job(fila, "o/a")
    atual = fila.proximo(AGORA - timedelta(minutes=10))
    fila.registrar_progresso(
        atual.id,
        ProgressoIngestao(EtapaIngestao.EMBEDDING, 5, 40, 100, cpu_pct=195, threads=2, nucleos=8),
        AGORA - timedelta(seconds=20),
    )
    situacao = _painel(fila)(ADMIN)
    assert (situacao.cpu_pct, situacao.threads, situacao.nucleos) == (195, 2, 8)


def test_sem_job_em_execucao_nao_ha_cpu():
    situacao = _painel(fakes.FilaFalsa())(ADMIN)
    assert (situacao.cpu_pct, situacao.threads, situacao.nucleos) == (None, None, None)


def test_job_em_execucao_sem_progresso_ha_cinco_minutos_fica_sem_sinal():
    fila = fakes.FilaFalsa()
    _job(fila, "o/a")
    atual = fila.proximo(AGORA - timedelta(minutes=12))
    fila.registrar_progresso(atual.id, ProgressoIngestao(EtapaIngestao.EMBEDDING, 5, 40, 100), AGORA - timedelta(minutes=8))
    (execucao,) = _painel(fila)(ADMIN).em_execucao
    assert execucao.sem_sinal == timedelta(minutes=8)


def test_falhas_recentes_trazem_a_mensagem_inteira_mais_nova_primeiro():
    fila = fakes.FilaFalsa(max_executando=3)
    for nome in ("o/a", "o/b", "o/c"):
        _job(fila, nome)
        fila.falhar(fila.proximo(AGORA).id, f"falhou {nome}", AGORA)
    situacao = _painel(fila)(ADMIN)
    assert [j.erro for j in situacao.falhas] == ["falhou o/c", "falhou o/b", "falhou o/a"]


def test_falhas_limitadas_a_cinco():
    fila = fakes.FilaFalsa(max_executando=9)
    for i in range(8):
        _job(fila, f"o/{i}")
        fila.falhar(fila.proximo(AGORA).id, "x", AGORA)
    assert len(_painel(fila)(ADMIN).falhas) == 5
