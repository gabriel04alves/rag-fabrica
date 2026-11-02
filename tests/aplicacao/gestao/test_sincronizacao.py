"""Agenda e "Sincronizar agora": só enfileiram jobs (SPEC-015, RF03, RF02, RF11, RNF02)."""

from datetime import UTC, datetime, timedelta

import pytest

from rag_fabrica.aplicacao.gestao.sincronizacao import (
    AgendarSincronizacao,
    ConfigurarAgenda,
    SincronizarAgora,
    UltimasSincronizacoes,
    VerAgenda,
)
from rag_fabrica.dominio import (
    AcessoNegado,
    AgendaSincronizacao,
    ClasseAtivo,
    Papel,
    Ramo,
    Repositorio,
    RepositorioIndexado,
    StatusJob,
    TipoJob,
    Usuario,
)
from tests import fakes

ADMIN = Usuario("admin-1", Papel.ADMIN)
USUARIO = Usuario("u1", Papel.USUARIO)
AGORA = datetime(2026, 10, 30, 12, 0, tzinfo=UTC)
FRONT = Repositorio("fabrica-ifc", "portal-front")
BACK = Repositorio("fabrica-ifc", "portal-back")


def _indexado(repo):
    return RepositorioIndexado(
        repo, "abc", f"col-{repo.nome}", {ClasseAtivo.CODIGO: 2}, AGORA, [Ramo("main", AGORA, True, "abc")]
    )


@pytest.fixture
def catalogo():
    catalogo = fakes.CatalogoFalso()
    for repo in (FRONT, BACK):
        catalogo.registrar_repositorio(_indexado(repo))
    return catalogo


@pytest.fixture
def fila():
    return fakes.FilaFalsa()


@pytest.fixture
def agenda():
    return fakes.AgendaFalsa()


class _Relogio:
    def agora(self) -> datetime:
        return AGORA


@pytest.fixture
def relogio():
    return _Relogio()


# Configurar a agenda
def test_admin_liga_a_agenda_e_o_intervalo_conta_de_agora(agenda, relogio):
    nova = ConfigurarAgenda(agenda, relogio)(ADMIN, ativa=True, intervalo_horas=6)
    assert nova.ativa and nova.intervalo_horas == 6
    assert nova.ultima_em == AGORA and nova.proxima_em == AGORA + timedelta(hours=6)
    assert (nova.alterada_por, nova.alterada_em) == ("admin-1", AGORA)
    assert agenda.obter() == nova


def test_mudar_a_frequencia_com_a_agenda_ligada_mantem_a_ultima(agenda, relogio):
    antes = AGORA - timedelta(hours=3)
    agenda.salvar(AgendaSincronizacao(ativa=True, intervalo_horas=6, ultima_em=antes))
    nova = ConfigurarAgenda(agenda, relogio)(ADMIN, ativa=True, intervalo_horas=12)
    assert nova.ultima_em == antes and nova.intervalo_horas == 12


def test_desligar_guarda_a_ultima_execucao(agenda, relogio):
    antes = AGORA - timedelta(hours=3)
    agenda.salvar(AgendaSincronizacao(ativa=True, ultima_em=antes))
    nova = ConfigurarAgenda(agenda, relogio)(ADMIN, ativa=False, intervalo_horas=24)
    assert not nova.ativa and nova.ultima_em == antes and nova.proxima_em is None


def test_so_o_admin_ve_e_configura_a_agenda(agenda, relogio):
    with pytest.raises(AcessoNegado):
        ConfigurarAgenda(agenda, relogio)(USUARIO, ativa=True, intervalo_horas=6)
    with pytest.raises(AcessoNegado):
        VerAgenda(agenda)(USUARIO)
    assert agenda.obter() == AgendaSincronizacao()  # nada mudou
    assert VerAgenda(agenda)(ADMIN) == AgendaSincronizacao()


def test_intervalo_fora_da_lista_e_recusado(agenda, relogio):
    with pytest.raises(ValueError, match="Intervalo"):
        ConfigurarAgenda(agenda, relogio)(ADMIN, ativa=True, intervalo_horas=5)


# Sincronizar agora
def test_sincronizar_agora_enfileira_um_job_por_repositorio_indexado(catalogo, fila, relogio):
    resultado = SincronizarAgora(catalogo, fila, relogio)(ADMIN)
    assert sorted(j.parametros["repositorio"] for j in resultado.jobs) == [BACK.nome_completo, FRONT.nome_completo]
    assert resultado.pulados == []
    for job in resultado.jobs:
        assert job.tipo is TipoJob.INGESTAO and job.status is StatusJob.PENDENTE
        assert job.parametros["reprocessar"] is False
        assert job.solicitado_por == "admin-1"


def test_sincronizar_agora_pula_o_pausado_e_o_ocupado(catalogo, fila, relogio):
    catalogo.pausar(FRONT, True)
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": BACK.nome_completo}, "admin-1", AGORA)  # ativo
    resultado = SincronizarAgora(catalogo, fila, relogio)(ADMIN)
    assert resultado.jobs == []
    assert set(resultado.pulados) == {FRONT, BACK}
    assert len(fila.jobs) == 1


def test_sincronizar_agora_e_so_do_admin(catalogo, fila, relogio):
    with pytest.raises(AcessoNegado):
        SincronizarAgora(catalogo, fila, relogio)(USUARIO)
    assert fila.jobs == {}


def test_repositorio_nunca_indexado_nao_entra(fila, relogio):
    assert SincronizarAgora(fakes.CatalogoFalso(), fila, relogio)(ADMIN).jobs == []


# A agenda vence
def _agendar(agenda, catalogo, fila, relogio):
    return AgendarSincronizacao(agenda, catalogo, fila, relogio)()


def test_agenda_vencida_grava_um_job_por_repositorio_com_solicitante_agenda(agenda, catalogo, fila, relogio):
    agenda.salvar(AgendaSincronizacao(ativa=True, intervalo_horas=1, ultima_em=AGORA - timedelta(hours=1)))
    resultado = _agendar(agenda, catalogo, fila, relogio)
    assert len(resultado.jobs) == 2
    assert {j.solicitado_por for j in fila.jobs.values()} == {"agenda"}
    assert agenda.obter().ultima_em == AGORA  # a próxima conta daqui


def test_agenda_que_nao_venceu_nao_faz_nada(agenda, catalogo, fila, relogio):
    agenda.salvar(AgendaSincronizacao(ativa=True, intervalo_horas=6, ultima_em=AGORA - timedelta(hours=5)))
    assert _agendar(agenda, catalogo, fila, relogio) is None
    assert fila.jobs == {}


def test_agenda_desligada_nao_dispara(agenda, catalogo, fila, relogio):
    agenda.salvar(AgendaSincronizacao(ativa=False, intervalo_horas=1, ultima_em=AGORA - timedelta(days=3)))
    assert _agendar(agenda, catalogo, fila, relogio) is None
    assert fila.jobs == {}


def test_agenda_pula_o_pausado_e_o_ocupado_mas_registra_a_execucao(agenda, catalogo, fila, relogio):
    agenda.salvar(AgendaSincronizacao(ativa=True, intervalo_horas=1, ultima_em=AGORA - timedelta(hours=2)))
    catalogo.pausar(FRONT, True)
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": BACK.nome_completo}, "admin-1", AGORA)
    resultado = _agendar(agenda, catalogo, fila, relogio)
    assert resultado.jobs == [] and set(resultado.pulados) == {FRONT, BACK}
    assert agenda.obter().ultima_em == AGORA
    assert _agendar(agenda, catalogo, fila, relogio) is None  # não repete a cada volta


# A tabela da página
def test_ultimas_sincronizacoes_ignora_reindexacao_e_outros_tipos(catalogo, fila, relogio):
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": FRONT.nome_completo, "reprocessar": False}, "agenda", AGORA)
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": FRONT.nome_completo, "reprocessar": True}, "admin-1", AGORA)
    fila.enfileirar(TipoJob.REMOCAO, {"repositorio": BACK.nome_completo}, "admin-1", AGORA)
    jobs = UltimasSincronizacoes(fila)(ADMIN)
    assert [(j.id, j.solicitado_por) for j in jobs] == [(1, "agenda")]
    with pytest.raises(AcessoNegado):
        UltimasSincronizacoes(fila)(USUARIO)
