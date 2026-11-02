"""Gestão dos repositórios pela interface (SPEC-005, RF02, RF11)."""

from datetime import UTC, datetime

import pytest

from rag_fabrica.aplicacao.gestao.jobs import SolicitarIngestao
from rag_fabrica.aplicacao.gestao.repositorios import (
    EstadoDosRepositorios,
    PausarRepositorio,
    SolicitarReindexacao,
    SolicitarRemocao,
    SolicitarSincronizacao,
)
from rag_fabrica.dominio import (
    AcessoNegado,
    ClasseAtivo,
    Papel,
    Ramo,
    Repositorio,
    RepositorioIndexado,
    RepositorioOcupado,
    RepositorioPausado,
    StatusJob,
    TipoJob,
    Usuario,
)
from tests import fakes

ADMIN = Usuario("local", Papel.ADMIN)
USUARIO = Usuario("u1", Papel.USUARIO)
FRONT = Repositorio("fabrica-ifc", "portal-front")
INSTANTE = datetime(2026, 10, 18, tzinfo=UTC)


@pytest.fixture
def catalogo():
    return fakes.CatalogoFalso()


@pytest.fixture
def fila():
    return fakes.FilaFalsa()


def _indexado(repo=fakes.REPO):
    return RepositorioIndexado(
        repo, "abc", f"col-{repo.nome}", {ClasseAtivo.CODIGO: 2}, INSTANTE,
        [Ramo("main", INSTANTE, True, "abc"), Ramo("dev", INSTANTE, False, "def")],
    )


def test_sincronizar_e_reindexar_gravam_ingestao(catalogo, fila):
    relogio = fakes.RelogioFalso()
    sincronizar = SolicitarSincronizacao(catalogo, fila, relogio)(ADMIN, fakes.REPO)
    fila.concluir(sincronizar.id, {}, INSTANTE)
    reindexar = SolicitarReindexacao(catalogo, fila, relogio)(ADMIN, fakes.REPO)
    assert (sincronizar.tipo, sincronizar.parametros) == (
        TipoJob.INGESTAO, {"repositorio": "fabrica-ifc/portal", "reprocessar": False}
    )
    assert (reindexar.tipo, reindexar.parametros) == (
        TipoJob.INGESTAO, {"repositorio": "fabrica-ifc/portal", "reprocessar": True}
    )
    assert reindexar.solicitado_por == "local"


def test_remover_grava_job_de_remocao(catalogo, fila):
    job = SolicitarRemocao(catalogo, fila, fakes.RelogioFalso())(ADMIN, fakes.REPO)
    assert (job.tipo, job.parametros) == (TipoJob.REMOCAO, {"repositorio": "fabrica-ifc/portal"})


@pytest.mark.parametrize("acao", [SolicitarSincronizacao, SolicitarReindexacao])
def test_repositorio_pausado_nao_sincroniza_nem_reindexa(catalogo, fila, acao):
    PausarRepositorio(catalogo)(ADMIN, fakes.REPO, True)
    with pytest.raises(RepositorioPausado):
        acao(catalogo, fila, fakes.RelogioFalso())(ADMIN, fakes.REPO)
    assert fila.jobs == {}

    PausarRepositorio(catalogo)(ADMIN, fakes.REPO, False)
    assert acao(catalogo, fila, fakes.RelogioFalso())(ADMIN, fakes.REPO).status is StatusJob.PENDENTE


def test_repositorio_pausado_pode_ser_removido(catalogo, fila):
    PausarRepositorio(catalogo)(ADMIN, fakes.REPO, True)
    assert SolicitarRemocao(catalogo, fila, fakes.RelogioFalso())(ADMIN, fakes.REPO).tipo is TipoJob.REMOCAO


@pytest.mark.parametrize("acao", [SolicitarSincronizacao, SolicitarReindexacao, SolicitarRemocao])
def test_um_job_ativo_por_repositorio(catalogo, fila, acao):
    primeiro = SolicitarSincronizacao(catalogo, fila, fakes.RelogioFalso())(ADMIN, fakes.REPO)
    with pytest.raises(RepositorioOcupado):
        acao(catalogo, fila, fakes.RelogioFalso())(ADMIN, fakes.REPO)
    assert acao(catalogo, fila, fakes.RelogioFalso())(ADMIN, FRONT)  # outro repositório segue

    fila.proximo(INSTANTE)  # em execução continua ocupado
    with pytest.raises(RepositorioOcupado):
        acao(catalogo, fila, fakes.RelogioFalso())(ADMIN, fakes.REPO)
    fila.falhar(primeiro.id, "falhou", INSTANTE)
    assert acao(catalogo, fila, fakes.RelogioFalso())(ADMIN, fakes.REPO)


def test_ingestao_do_inventario_pula_pausado_e_ocupado(catalogo, fila):
    outro = Repositorio("fabrica-ifc", "api")
    catalogo.pausar(fakes.REPO, True)
    SolicitarSincronizacao(catalogo, fila, fakes.RelogioFalso())(ADMIN, FRONT)
    jobs = SolicitarIngestao(fila, fakes.RelogioFalso(), catalogo)(ADMIN, [fakes.REPO, FRONT, outro])
    assert [j.parametros["repositorio"] for j in jobs] == ["fabrica-ifc/api"]


def test_estado_junta_indice_pausa_e_ultimo_job(catalogo, fila):
    catalogo.registrar_repositorio(_indexado())
    catalogo.pausar(fakes.REPO, True)
    job = SolicitarRemocao(catalogo, fila, fakes.RelogioFalso())(ADMIN, FRONT)
    fila.falhar(job.id, "collection travada", INSTANTE)

    estados = EstadoDosRepositorios(catalogo, fila)(ADMIN)

    assert [e.repositorio for e in estados] == [fakes.REPO, FRONT]
    portal, front = estados
    assert portal.indexado == _indexado() and portal.pausado and portal.ultimo_job is None
    assert front.indexado is None and not front.pausado
    assert front.erro == "collection travada"


def test_estado_esconde_repositorio_ja_removido(catalogo, fila):
    job = SolicitarRemocao(catalogo, fila, fakes.RelogioFalso())(ADMIN, FRONT)
    assert [e.repositorio for e in EstadoDosRepositorios(catalogo, fila)(ADMIN)] == [FRONT]
    fila.concluir(job.id, {}, INSTANTE)
    assert EstadoDosRepositorios(catalogo, fila)(ADMIN) == []


@pytest.mark.parametrize(
    "chamar",
    [
        lambda c, f: EstadoDosRepositorios(c, f)(USUARIO),
        lambda c, f: SolicitarSincronizacao(c, f, fakes.RelogioFalso())(USUARIO, fakes.REPO),
        lambda c, f: SolicitarReindexacao(c, f, fakes.RelogioFalso())(USUARIO, fakes.REPO),
        lambda c, f: SolicitarRemocao(c, f, fakes.RelogioFalso())(USUARIO, fakes.REPO),
        lambda c, f: PausarRepositorio(c)(USUARIO, fakes.REPO, True),
    ],
)
def test_gestao_so_para_admin(catalogo, fila, chamar):
    with pytest.raises(AcessoNegado):
        chamar(catalogo, fila)
    assert fila.jobs == {} and catalogo.pausados() == set()
