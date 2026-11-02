"""Estado de um repositório na gestão (SPEC-005, RF02)."""

from datetime import UTC, datetime

import pytest

from rag_fabrica.dominio import (
    AcessoNegado,
    EstadoRepositorio,
    EtapaIngestao,
    Job,
    Papel,
    ProgressoIngestao,
    Projeto,
    ProjetoNaoPermitido,
    Repositorio,
    StatusJob,
    TipoJob,
    Usuario,
    Visibilidade,
    expostos,
)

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


# SPEC-029: progresso da ingestão


def test_progresso_descreve_etapa_ramos_e_textos():
    progresso = ProgressoIngestao(EtapaIngestao.EMBEDDING, ramos=12, textos_embeddados=300, textos_total=1200)
    assert progresso.fracao == 0.25
    assert progresso.descricao == "embedding 300/1.200 textos · 12 ramos"


def test_progresso_antes_do_embedding_nao_tem_fracao():
    progresso = ProgressoIngestao(EtapaIngestao.DISCUSSOES)
    assert progresso.fracao is None
    assert progresso.descricao == "issues e PRs"


def test_progresso_com_ramos_sem_textos():
    assert ProgressoIngestao(EtapaIngestao.HISTORICO, ramos=3).descricao == "commits e autores · 3 ramos"


def test_progresso_com_total_zero_esta_completo():
    assert ProgressoIngestao(EtapaIngestao.EMBEDDING, textos_total=0).fracao == 1.0


def test_job_sem_progresso_por_padrao():
    job = _job(StatusJob.PENDENTE)
    assert job.progresso is None
    assert job.progresso_em is None


def test_projeto_aberto_por_padrao():
    projeto = Projeto(1, "Portal", [])
    assert projeto.visibilidade is Visibilidade.ABERTO
    assert projeto.membros == frozenset()
    assert projeto.permitido(Usuario("bolsista@ifc.edu.br", Papel.USUARIO))


def test_projeto_restrito_so_para_membros_e_admin():
    projeto = Projeto(1, "Sigilo", [], Visibilidade.RESTRITO, frozenset({"membro@ifc.edu.br"}))
    assert projeto.permitido(Usuario("membro@ifc.edu.br", Papel.USUARIO))
    assert not projeto.permitido(Usuario("outro@ifc.edu.br", Papel.USUARIO))
    assert projeto.permitido(Usuario("admin@ifc.edu.br", Papel.ADMIN))


def test_repositorios_expostos_por_projeto_aberto():
    privado, comum = Repositorio("org", "privado"), Repositorio("org", "comum")
    projetos = [
        Projeto(1, "Sigilo", [privado, comum], Visibilidade.RESTRITO),
        Projeto(2, "Aberto", [comum]),
        Projeto(3, "Outro restrito", [privado], Visibilidade.RESTRITO),
    ]
    assert expostos(projetos) == {1: [comum]}


def test_projeto_nao_permitido_e_acesso_negado():
    assert issubclass(ProjetoNaoPermitido, AcessoNegado)
