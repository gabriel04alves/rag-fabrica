from datetime import UTC, datetime

from rag_fabrica.dominio import ClasseAtivo, Fonte, MensagemCommit, Repositorio, TipoFonte
from rag_fabrica.dominio.ingestao.autoria import SEM_CONTA, autores_por_caminho, contribuicoes, handle

REPO = Repositorio("fabrica-ifc", "portal")


def _commit(sha, autor, arquivos, dia=1):
    return MensagemCommit(sha, datetime(2026, 3, dia, tzinfo=UTC), "msg", arquivos, autor=autor)


MENSAGENS = [
    _commit("a1", "id-ana", ["src/login.py", "README.md"], 1),
    _commit("a2", "id-ana", ["src/login.py"], 5),
    _commit("b1", "id-beto", ["src/login.py", "docs/x.md"], 3),
    _commit("c1", "id-bot", ["src/login.py"], 4),
    _commit("d1", "id-sem", ["docs/x.md"], 6),
]
LOGINS = {"id-ana": "ana", "id-beto": "beto", "id-bot": "dependabot[bot]", "id-sem": None}


def test_handle_usa_arroba_e_rotulo_generico_sem_login():
    assert handle("ana") == "@ana"
    assert handle(None) == SEM_CONTA == "autor sem conta no GitHub"


def test_autores_por_caminho_ordena_por_commits_e_tira_bots():
    autores = autores_por_caminho(MENSAGENS, LOGINS)
    assert autores["src/login.py"] == ("@ana", "@beto")
    assert autores["docs/x.md"] == ("@beto", SEM_CONTA)


def test_autores_por_caminho_limita_a_n():
    assert autores_por_caminho(MENSAGENS, LOGINS, n=1)["src/login.py"] == ("@ana",)


def test_contribuicoes_do_diretorio_com_periodo():
    [ana, beto] = contribuicoes(MENSAGENS, LOGINS, diretorio="src")
    assert (ana.handle, ana.commits, ana.primeira.day, ana.ultima.day) == ("@ana", 2, 1, 5)
    assert (beto.handle, beto.commits) == ("@beto", 1)
    assert [c.handle for c in contribuicoes(MENSAGENS, LOGINS)] == ["@ana", "@beto", SEM_CONTA]


def test_fonte_de_autoria_aponta_para_o_historico_no_github():
    raiz = Fonte(REPO, "autoria", "abc", 1, 1, ClasseAtivo.AUTORIA, TipoFonte.AUTORIA)
    pasta = Fonte(REPO, "autoria/src/app", "abc", 1, 1, ClasseAtivo.AUTORIA, TipoFonte.AUTORIA)
    assert raiz.permalink() == "https://github.com/fabrica-ifc/portal/commits/abc"
    assert pasta.permalink() == "https://github.com/fabrica-ifc/portal/commits/abc/src/app"
    assert raiz.rotulo() == "autoria do repositório"
    assert pasta.rotulo() == "autoria de src/app/"


def test_fonte_leva_os_autores():
    fonte = Fonte(REPO, "a.py", "abc", 1, 2, ClasseAtivo.CODIGO, TipoFonte.CODIGO, autores=("@ana",))
    assert fonte.autores == ("@ana",)
