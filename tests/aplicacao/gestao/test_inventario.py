import csv
import io
from datetime import UTC, datetime

import pytest

from rag_fabrica.aplicacao.gestao.inventario import ExportarInventarioCsv, ExportarRamosCsv, ListarInventario
from rag_fabrica.aplicacao.ingestao.levantamento import MINIMO_COMENTARIOS, LevantarInventario
from rag_fabrica.dominio import (
    AcessoNegado,
    Atividade,
    Commit,
    Discussoes,
    MetadadosRepositorio,
    Papel,
    Ramo,
    Repositorio,
    Usuario,
)
from tests import fakes

ADMIN = Usuario("local", Papel.ADMIN)
VAZIO = Repositorio("fabrica-ifc", "vazio")
ARQUIVOS = {
    "README.md": "# Portal\n\nComo rodar.\n",
    "docs/adr/0001-usar-django.md": "# ADR 1\n",
    "src/app.py": "def main():\n    pass\n",
    "src/util.py": "x = 1\ny = 2\nz = 3\n",
    "node_modules/lib/index.js": "ruído\n" * 50,
    "uv.lock": "ruído\n",
}


def _data(ano, mes):
    return datetime(ano, mes, 10, tzinfo=UTC)


class ColetorPorRepo:
    """Captura o portal; o repositório vazio falha como no git."""

    def capturar(self, repositorio):
        if repositorio == VAZIO:
            raise RuntimeError("git rev-parse falhou: repositório vazio")
        return fakes.ColetorFalso(ARQUIVOS).capturar(repositorio)


@pytest.fixture
def catalogo():
    return fakes.CatalogoFalso()


@pytest.fixture
def levantar(catalogo):
    organizacao = fakes.OrganizacaoFalsa(
        [
            MetadadosRepositorio(fakes.REPO, "privado", "Python"),
            MetadadosRepositorio(VAZIO, "publico", None),
        ],
        {"fabrica-ifc/portal": Discussoes(issues=4, prs=9)},
    )
    historico = fakes.HistoricoFalso(
        {
            "fabrica-ifc/portal": [
                Commit(_data(2024, 3), "autor-um"),
                Commit(_data(2024, 9), "autor-um"),
                Commit(_data(2024, 10), "autor-dois"),
                Commit(_data(2025, 2), "autor-tres"),
            ]
        },
        ramos={
            "fabrica-ifc/portal": [
                Ramo("main", _data(2025, 2), padrao=True, sha="ponta-main"),
                Ramo("dev", _data(2025, 6), sha="ponta-dev"),
            ]
        },
    )
    return LevantarInventario(organizacao, ColetorPorRepo(), historico, catalogo, fakes.RelogioFalso())


def test_metricas_do_levantamento(levantar, catalogo):
    resultado = levantar("fabrica-ifc")
    portal, vazio = catalogo.listar_inventario()
    assert portal.repositorio == fakes.REPO and portal.erro is None
    assert (portal.visibilidade, portal.linguagem) == ("privado", "Python")
    # node_modules e lockfile ficam de fora pelo filtro de ruído da SPEC-001
    assert portal.arquivos == 4
    assert portal.linhas_codigo == 5
    assert (portal.tem_readme, portal.tem_docs, portal.tem_adr) == (True, True, True)
    assert (portal.issues_discutidas, portal.prs_discutidos) == (4, 9)
    assert (portal.primeiro_commit, portal.ultimo_commit) == (_data(2024, 3), _data(2025, 2))
    assert portal.semestres == {
        "2024.1": Atividade(1, 1),
        "2024.2": Atividade(2, 2),
        "2025.1": Atividade(1, 1),
    }
    assert portal.anos == {"2024": Atividade(3, 2), "2025": Atividade(1, 1)}
    assert (portal.ramos, portal.ramo_padrao, portal.ramo_mais_recente) == (2, "main", "dev")
    assert portal.sha == "sha1"  # o SHA do ramo padrão medido, para reproduzir a tabela (RNF03)
    assert [(r.nome, r.sha) for r in portal.pontas] == [("main", "ponta-main"), ("dev", "ponta-dev")]
    assert MINIMO_COMENTARIOS == 3

    assert vazio.repositorio == VAZIO and "vazio" in vazio.erro
    assert resultado == {
        "repositorios": 2,
        "com_erro": 1,
        "erros": [{"repositorio": "fabrica-ifc/vazio", "erro": "git rev-parse falhou: repositório vazio"}],
    }


def test_sem_readme_docs_nem_adr(catalogo):
    coletor = fakes.ColetorFalso({"src/app.py": "x = 1\n", "src/README.md": "# interno\n"})
    LevantarInventario(
        fakes.OrganizacaoFalsa([MetadadosRepositorio(fakes.REPO, "publico", "Python")]),
        coletor, fakes.HistoricoFalso({}), catalogo, fakes.RelogioFalso(),
    )("fabrica-ifc")
    [linha] = catalogo.listar_inventario()
    # README fora da raiz conta como docs, não como README do repositório
    assert (linha.tem_readme, linha.tem_docs, linha.tem_adr) == (False, True, False)
    assert linha.primeiro_commit is None and linha.semestres == {}


def test_csv_tem_colunas_por_semestre_e_ano_e_nenhum_dado_pessoal(levantar, catalogo):
    levantar("fabrica-ifc")
    texto = ExportarInventarioCsv(catalogo)(ADMIN)
    linhas = list(csv.DictReader(io.StringIO(texto)))
    portal = linhas[0]
    assert portal["repositorio"] == "fabrica-ifc/portal"
    assert portal["commits_2024.2"] == "2" and portal["contribuidores_2024.2"] == "2"
    assert portal["commits_2024"] == "3" and portal["contribuidores_2024"] == "2"
    assert portal["tem_adr"] == "sim"
    assert (portal["ramos"], portal["ramo_padrao"], portal["ramo_mais_recente"]) == ("2", "main", "dev")
    assert portal["sha"] == "sha1" and linhas[1]["sha"] == ""
    assert linhas[1]["commits_2024"] == "0" and linhas[1]["erro"]
    assert "@" not in texto
    assert not any(autor in texto for autor in ("autor-um", "autor-dois", "autor-tres"))


@pytest.mark.parametrize("caso", [ListarInventario, ExportarInventarioCsv, ExportarRamosCsv])
def test_inventario_so_para_admin(catalogo, caso):
    with pytest.raises(AcessoNegado):
        caso(catalogo)(Usuario("u1", Papel.USUARIO))


def test_listar_inventario(levantar, catalogo):
    levantar("fabrica-ifc")
    assert [l.repositorio for l in ListarInventario(catalogo)(ADMIN)] == [fakes.REPO, VAZIO]



def test_csv_dos_ramos_reproduz_as_pontas(levantar, catalogo):
    levantar("fabrica-ifc")
    linhas = list(csv.DictReader(io.StringIO(ExportarRamosCsv(catalogo)(ADMIN))))
    assert [(l["repositorio"], l["ramo"], l["padrao"], l["sha"]) for l in linhas] == [
        ("fabrica-ifc/portal", "main", "sim", "ponta-main"),
        ("fabrica-ifc/portal", "dev", "não", "ponta-dev"),
    ]
    assert linhas[0]["ultimo_commit"].startswith("2025-02-10")
    assert linhas[0]["levantado_em"]


def test_inventario_mede_arquivos_e_linhas_so_no_ramo_padrao(catalogo):
    """O inventário da SPEC-002 continua no ramo padrão (fora do escopo da SPEC-024)."""

    class ColetorDeRamos:
        def capturar(self, repositorio):
            return fakes.ColetorFalso(por_ramo={
                "main": {"src/app.py": "x = 1\n"},
                "dev": {"src/app.py": "x = 1\ny = 2\n", "src/novo.py": "z = 3\n"},
            }).capturar(repositorio)

    organizacao = fakes.OrganizacaoFalsa([MetadadosRepositorio(fakes.REPO, "publico", "Python")])
    LevantarInventario(
        organizacao, ColetorDeRamos(), fakes.HistoricoFalso({}), catalogo, fakes.RelogioFalso()
    )("fabrica-ifc")
    [portal] = catalogo.listar_inventario()
    assert (portal.arquivos, portal.linhas_codigo) == (1, 1)
