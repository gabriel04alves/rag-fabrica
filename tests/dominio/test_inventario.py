from datetime import UTC, datetime

import pytest

from rag_fabrica.dominio import (
    AcessoNegado,
    Atividade,
    Commit,
    Job,
    LinhaInventario,
    MetadadosRepositorio,
    Papel,
    Projeto,
    Ramo,
    Repositorio,
    StatusJob,
    TipoJob,
    Usuario,
    ano,
    atividade_por_periodo,
    semestre,
)

REPO = Repositorio("fabrica-ifc", "portal")


def _data(ano_: int, mes: int, dia: int = 1) -> datetime:
    return datetime(ano_, mes, dia, tzinfo=UTC)


@pytest.mark.parametrize(
    ("data", "esperado"),
    [(_data(2025, 1), "2025.1"), (_data(2025, 6, 30), "2025.1"), (_data(2025, 7), "2025.2"), (_data(2025, 12, 31), "2025.2")],
)
def test_semestre(data, esperado):
    assert semestre(data) == esperado


def test_ano():
    assert ano(_data(2024, 11)) == "2024"


def test_atividade_por_semestre_e_por_ano():
    commits = [
        Commit(_data(2025, 3), "a"),
        Commit(_data(2025, 4), "a"),
        Commit(_data(2025, 8), "a"),
        Commit(_data(2025, 9), "b"),
        Commit(_data(2026, 2), "c"),
    ]
    assert atividade_por_periodo(commits, semestre) == {
        "2025.1": Atividade(commits=2, contribuidores=1),
        "2025.2": Atividade(commits=2, contribuidores=2),
        "2026.1": Atividade(commits=1, contribuidores=1),
    }
    # quem atua nos dois semestres conta uma vez no ano
    assert atividade_por_periodo(commits, ano) == {
        "2025": Atividade(commits=4, contribuidores=2),
        "2026": Atividade(commits=1, contribuidores=1),
    }


def test_linha_com_erro_guarda_metadados_e_zera_metricas():
    metadados = MetadadosRepositorio(REPO, visibilidade="privado", linguagem=None)
    linha = LinhaInventario.com_erro(metadados, "repositório vazio", _data(2026, 10))
    assert linha.erro == "repositório vazio"
    assert linha.visibilidade == "privado"
    assert (linha.arquivos, linha.linhas_codigo, linha.semestres, linha.anos) == (0, 0, {}, {})
    assert linha.primeiro_commit is None


def test_papel_do_usuario():
    assert Usuario("local", Papel.ADMIN).e_admin
    assert not Usuario("u1", Papel.USUARIO).e_admin
    assert issubclass(AcessoNegado, Exception)


def test_projeto_e_job():
    projeto = Projeto(1, "Portal", [REPO])
    assert projeto.repositorios == [REPO]
    job = Job(
        id=1,
        tipo=TipoJob.INGESTAO,
        parametros={"repositorio": "fabrica-ifc/portal"},
        status=StatusJob.PENDENTE,
        solicitado_por="local",
        criado_em=_data(2026, 10),
    )
    assert job.iniciado_em is None and job.resultado is None and job.erro is None
    assert TipoJob("inventario") is TipoJob.INVENTARIO
    assert [s.value for s in StatusJob] == ["pendente", "executando", "concluido", "erro"]


def test_ramo_mais_recente():
    ramos = [
        Ramo("main", _data(2025, 1), padrao=True),
        Ramo("dev", _data(2025, 9)),
        Ramo("feat-1", _data(2025, 5)),
    ]
    assert Ramo.mais_recente(ramos).nome == "dev"
    assert Ramo.mais_recente([]) is None
