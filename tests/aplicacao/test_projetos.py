import pytest

from rag_fabrica.aplicacao.acesso import exigir_admin
from rag_fabrica.aplicacao.ingerir import Ingerir
from rag_fabrica.aplicacao.projetos import (
    AssociarRepositorios,
    CriarProjeto,
    EscopoDoProjeto,
    ListarProjetos,
    RemoverProjeto,
    RenomearProjeto,
)
from rag_fabrica.dominio import AcessoNegado, Papel, Repositorio, Usuario
from tests import fakes

ADMIN = Usuario("local", Papel.ADMIN)
USUARIO = Usuario("u1", Papel.USUARIO)
FRONT = Repositorio("fabrica-ifc", "portal-front")
NAO_INGERIDO = Repositorio("fabrica-ifc", "rascunho")


@pytest.fixture
def catalogo():
    catalogo = fakes.CatalogoFalso()
    for repo in (fakes.REPO, FRONT):
        Ingerir(
            fakes.ColetorFalso({"a.py": "x = 1"}), fakes.EmbedderFalso(), fakes.IndiceFalso(),
            catalogo, fakes.RelogioFalso(), **fakes.sem_a3(),
        )(repo)
    return catalogo


def test_exigir_admin():
    exigir_admin(ADMIN)
    with pytest.raises(AcessoNegado):
        exigir_admin(USUARIO)


def test_projeto_com_dois_repositorios_vira_escopo(catalogo):
    projeto = CriarProjeto(catalogo, fakes.RelogioFalso())(ADMIN, "  Portal  ")
    AssociarRepositorios(catalogo)(ADMIN, projeto.id, [fakes.REPO, FRONT, NAO_INGERIDO])
    [lido] = ListarProjetos(catalogo)()
    assert lido.nome == "Portal"
    escopo = EscopoDoProjeto(catalogo)(lido)
    # só os ingeridos entram no escopo do responder
    assert [r.repositorio for r in escopo] == [fakes.REPO, FRONT]


def test_nome_vazio_e_recusado(catalogo):
    with pytest.raises(ValueError, match="nome"):
        CriarProjeto(catalogo, fakes.RelogioFalso())(ADMIN, "   ")


@pytest.mark.parametrize(
    "chamar",
    [
        lambda c: CriarProjeto(c, fakes.RelogioFalso())(USUARIO, "Portal"),
        lambda c: AssociarRepositorios(c)(USUARIO, 1, [fakes.REPO]),
    ],
)
def test_casos_de_admin_recusam_usuario(catalogo, chamar):
    with pytest.raises(AcessoNegado):
        chamar(catalogo)
    assert catalogo.listar_projetos() == []


def _portal(catalogo):
    projeto = CriarProjeto(catalogo, fakes.RelogioFalso())(ADMIN, "Portal")
    AssociarRepositorios(catalogo)(ADMIN, projeto.id, [fakes.REPO, FRONT])
    return projeto


def test_renomear_projeto(catalogo):
    projeto = _portal(catalogo)
    CriarProjeto(catalogo, fakes.RelogioFalso())(ADMIN, "Hackathon")
    RenomearProjeto(catalogo)(ADMIN, projeto.id, "  Portal novo  ")
    assert [p.nome for p in ListarProjetos(catalogo)()] == ["Hackathon", "Portal novo"]
    with pytest.raises(ValueError, match="nome"):
        RenomearProjeto(catalogo)(ADMIN, projeto.id, "  ")
    with pytest.raises(ValueError, match="Hackathon"):
        RenomearProjeto(catalogo)(ADMIN, projeto.id, "Hackathon")


def test_editar_repositorios_muda_o_escopo(catalogo):
    projeto = _portal(catalogo)
    AssociarRepositorios(catalogo)(ADMIN, projeto.id, [FRONT])
    [lido] = ListarProjetos(catalogo)()
    assert [r.repositorio for r in EscopoDoProjeto(catalogo)(lido)] == [FRONT]


def test_remover_projeto_mantem_os_repositorios(catalogo):
    projeto = _portal(catalogo)
    indexados = catalogo.listar_repositorios()
    RemoverProjeto(catalogo)(ADMIN, projeto.id)
    assert ListarProjetos(catalogo)() == []
    assert catalogo.listar_repositorios() == indexados


@pytest.mark.parametrize(
    "chamar",
    [
        lambda c, id: RenomearProjeto(c)(USUARIO, id, "Outro"),
        lambda c, id: RemoverProjeto(c)(USUARIO, id),
    ],
)
def test_editar_e_remover_recusam_usuario(catalogo, chamar):
    projeto = _portal(catalogo)
    antes = catalogo.listar_projetos()
    with pytest.raises(AcessoNegado):
        chamar(catalogo, projeto.id)
    assert catalogo.listar_projetos() == antes
