import json
import sqlite3
from datetime import UTC, datetime
from importlib import resources

import pytest

from rag_fabrica.adaptadores.sqlite import CatalogoSqlite, FilaSqlite
from rag_fabrica.dominio import (
    Atividade,
    ClasseAtivo,
    LinhaInventario,
    Ramo,
    Repositorio,
    RepositorioIndexado,
    StatusJob,
    TipoJob,
)
from tests import fakes

INSTANTE = datetime(2026, 10, 18, 12, 0, tzinfo=UTC)
OUTRO = Repositorio("fabrica-ifc", "portal-front")


@pytest.fixture
def caminho(tmp_path):
    return tmp_path / "catalogo.db"


def _linha(repo=fakes.REPO, erro=None):
    return LinhaInventario(
        repositorio=repo,
        visibilidade="privado",
        linguagem="Python",
        arquivos=12,
        linhas_codigo=340,
        tem_readme=True,
        tem_docs=False,
        tem_adr=True,
        issues_discutidas=4,
        prs_discutidos=7,
        primeiro_commit=datetime(2024, 3, 1, tzinfo=UTC),
        ultimo_commit=datetime(2025, 9, 1, tzinfo=UTC),
        semestres={"2024.1": Atividade(10, 2), "2025.2": Atividade(3, 1)},
        anos={"2024": Atividade(10, 2), "2025": Atividade(3, 1)},
        levantado_em=INSTANTE,
        erro=erro,
        ramos=3,
        ramo_padrao="main",
        ramo_mais_recente="dev",
        sha=None if erro else "abc123",
        pontas=[] if erro else [
            Ramo("main", datetime(2025, 9, 1, tzinfo=UTC), padrao=True, sha="abc123"),
            Ramo("dev", datetime(2025, 10, 1, tzinfo=UTC), sha="def456"),
        ],
    )


def test_migracao_002_preserva_o_catalogo_da_spec_001(caminho):
    migracao_001 = resources.files("rag_fabrica.adaptadores.sqlite").joinpath(
        "migracoes", "001_inicial.sql"
    )
    with sqlite3.connect(caminho) as conexao:
        conexao.executescript(migracao_001.read_text(encoding="utf-8"))
        conexao.execute("PRAGMA user_version = 1")
        conexao.execute(
            "INSERT INTO repositorios (owner, nome, sha, colecao, chunks_por_classe, ingerido_em)"
            " VALUES ('fabrica-ifc', 'portal', 'abc', 'col', '{\"codigo\": 3}', ?)",
            (INSTANTE.isoformat(),),
        )
    catalogo = CatalogoSqlite(caminho)
    assert catalogo.listar_repositorios() == [
        RepositorioIndexado(fakes.REPO, "abc", "col", {ClasseAtivo.CODIGO: 3}, INSTANTE)
    ]
    with sqlite3.connect(caminho) as conexao:
        assert conexao.execute("PRAGMA user_version").fetchone()[0] == 25


def test_inventario_salvo_e_lido(caminho):
    catalogo = CatalogoSqlite(caminho)
    catalogo.salvar_inventario([_linha(), _linha(OUTRO, erro="repositório vazio")])
    catalogo.salvar_inventario([_linha()])  # atualizar não duplica
    assert catalogo.listar_inventario() == [_linha()]


def test_repositorio_do_inventario_nao_aparece_como_indexado(caminho):
    catalogo = CatalogoSqlite(caminho)
    catalogo.salvar_inventario([_linha()])
    assert catalogo.listar_repositorios() == []


def test_inventario_nao_guarda_email_nem_nome(caminho):
    catalogo = CatalogoSqlite(caminho)
    catalogo.salvar_inventario([_linha()])
    with sqlite3.connect(caminho) as conexao:
        colunas = [c[1] for c in conexao.execute("PRAGMA table_info(inventario)")]
    assert not any(p in c for c in colunas for p in ("email", "autor", "descricao"))


def test_projeto_com_repositorios(caminho):
    catalogo = CatalogoSqlite(caminho)
    catalogo.salvar_inventario([_linha(), _linha(OUTRO)])
    projeto = catalogo.criar_projeto("Portal", INSTANTE)
    catalogo.associar(projeto.id, [fakes.REPO, OUTRO])
    catalogo.associar(projeto.id, [OUTRO, fakes.REPO])  # substitui, sem duplicar
    [lido] = catalogo.listar_projetos()
    assert (lido.nome, lido.repositorios) == ("Portal", [fakes.REPO, OUTRO])


def test_nome_de_projeto_repetido_falha(caminho):
    catalogo = CatalogoSqlite(caminho)
    catalogo.criar_projeto("Portal", INSTANTE)
    with pytest.raises(ValueError, match="Portal"):
        catalogo.criar_projeto("Portal", INSTANTE)


def test_fila_reserva_conclui_e_falha(caminho):
    fila = FilaSqlite(caminho)
    primeiro = fila.enfileirar(TipoJob.INVENTARIO, {"org": "fabrica-ifc"}, "local", INSTANTE)
    segundo = fila.enfileirar(TipoJob.INGESTAO, {"repositorio": "fabrica-ifc/portal"}, "local", INSTANTE)
    assert primeiro.status is StatusJob.PENDENTE

    reservado = fila.proximo(INSTANTE)
    assert (reservado.id, reservado.status, reservado.iniciado_em) == (primeiro.id, StatusJob.EXECUTANDO, INSTANTE)
    fila.concluir(reservado.id, {"repositorios": 2}, INSTANTE)

    reservado = fila.proximo(INSTANTE)
    assert reservado.id == segundo.id and reservado.parametros == {"repositorio": "fabrica-ifc/portal"}
    fila.falhar(reservado.id, "git clone falhou", INSTANTE)
    assert fila.proximo(INSTANTE) is None

    recentes = fila.listar(10)
    assert [(j.id, j.status) for j in recentes] == [(segundo.id, StatusJob.ERRO), (primeiro.id, StatusJob.CONCLUIDO)]
    assert recentes[0].erro == "git clone falhou"
    assert recentes[1].resultado == {"repositorios": 2}
    assert fila.obter(primeiro.id) == recentes[1]
    with pytest.raises(KeyError):
        fila.obter(999)


def test_jobs_interrompidos_viram_erro(caminho):
    fila = FilaSqlite(caminho)
    fila.enfileirar(TipoJob.INVENTARIO, {}, "local", INSTANTE)
    fila.proximo(INSTANTE)
    assert fila.interromper_executando(INSTANTE) == 1
    [job] = fila.listar(1)
    assert job.status is StatusJob.ERRO and "interrompido" in job.erro


def test_parametros_em_json(caminho):
    fila = FilaSqlite(caminho)
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": "fabrica-ifc/portal"}, "local", INSTANTE)
    with sqlite3.connect(caminho) as conexao:
        assert json.loads(conexao.execute("SELECT parametros FROM jobs").fetchone()[0]) == {
            "repositorio": "fabrica-ifc/portal"
        }


def test_novo_levantamento_substitui_as_pontas(caminho):
    catalogo = CatalogoSqlite(caminho)
    catalogo.salvar_inventario([_linha()])
    catalogo.salvar_inventario([_linha(erro="sem acesso")])
    assert catalogo.listar_inventario()[0].pontas == []
    with sqlite3.connect(caminho) as conexao:
        assert conexao.execute("SELECT count(*) FROM inventario_ramos").fetchone()[0] == 0


def test_renomear_projeto(caminho):
    catalogo = CatalogoSqlite(caminho)
    portal = catalogo.criar_projeto("Portal", INSTANTE)
    catalogo.criar_projeto("Hackathon", INSTANTE)
    catalogo.renomear_projeto(portal.id, "Portal novo")
    catalogo.renomear_projeto(portal.id, "Portal novo")  # o próprio nome não conflita
    assert [p.nome for p in catalogo.listar_projetos()] == ["Hackathon", "Portal novo"]
    with pytest.raises(ValueError, match="Hackathon"):
        catalogo.renomear_projeto(portal.id, "Hackathon")


def test_remover_projeto_desfaz_associacoes_e_mantem_repositorios(caminho):
    catalogo = CatalogoSqlite(caminho)
    catalogo.salvar_inventario([_linha(), _linha(OUTRO)])
    catalogo.registrar_repositorio(
        RepositorioIndexado(fakes.REPO, "abc", "col", {ClasseAtivo.CODIGO: 3}, INSTANTE)
    )
    portal = catalogo.criar_projeto("Portal", INSTANTE)
    outro = catalogo.criar_projeto("Outro", INSTANTE)
    catalogo.associar(portal.id, [fakes.REPO, OUTRO])
    catalogo.associar(outro.id, [fakes.REPO])
    indexados = catalogo.listar_repositorios()

    catalogo.remover_projeto(portal.id)

    assert [(p.nome, p.repositorios) for p in catalogo.listar_projetos()] == [("Outro", [fakes.REPO])]
    assert catalogo.listar_repositorios() == indexados
    assert len(catalogo.listar_inventario()) == 2
    with sqlite3.connect(caminho) as conexao:
        assert conexao.execute(
            "SELECT COUNT(*) FROM projeto_repositorios WHERE projeto_id = ?", (portal.id,)
        ).fetchone()[0] == 0
