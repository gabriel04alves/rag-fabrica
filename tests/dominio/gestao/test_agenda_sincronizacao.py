"""A agenda de intervalo fixo, contado da última execução (SPEC-015)."""

from datetime import UTC, datetime, timedelta

import pytest

from rag_fabrica.dominio import INTERVALOS_HORAS, AgendaSincronizacao

AGORA = datetime(2026, 10, 30, 12, 0, tzinfo=UTC)


def test_comeca_desligada_a_cada_24_horas():
    agenda = AgendaSincronizacao()
    assert not agenda.ativa and agenda.intervalo_horas == 24
    assert agenda.proxima_em is None and not agenda.vencida(AGORA)


def test_proxima_execucao_conta_da_ultima():
    agenda = AgendaSincronizacao(ativa=True, intervalo_horas=6, ultima_em=AGORA)
    assert agenda.proxima_em == AGORA + timedelta(hours=6)


def test_vence_no_instante_do_intervalo():
    agenda = AgendaSincronizacao(ativa=True, intervalo_horas=1, ultima_em=AGORA)
    assert not agenda.vencida(AGORA + timedelta(minutes=59))
    assert agenda.vencida(AGORA + timedelta(hours=1))


def test_desligada_nunca_vence():
    agenda = AgendaSincronizacao(ativa=False, intervalo_horas=1, ultima_em=AGORA - timedelta(days=9))
    assert agenda.proxima_em is None and not agenda.vencida(AGORA)


def test_ligada_sem_execucao_contada_espera():
    assert not AgendaSincronizacao(ativa=True).vencida(AGORA)


def test_so_aceita_os_intervalos_oferecidos():
    assert INTERVALOS_HORAS == (1, 6, 12, 24, 168)
    with pytest.raises(ValueError, match="Intervalo"):
        AgendaSincronizacao(intervalo_horas=5)
