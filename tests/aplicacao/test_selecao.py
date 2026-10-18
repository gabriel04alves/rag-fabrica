import pytest

from rag_fabrica.aplicacao.selecao import TAMANHO_MAXIMO, classificar
from rag_fabrica.dominio import ClasseAtivo


@pytest.mark.parametrize(
    ("caminho", "classe"),
    [
        ("README.md", ClasseAtivo.DOCUMENTACAO),
        ("docs/arquitetura.rst", ClasseAtivo.DOCUMENTACAO),
        ("docs/adr/0001-x.md", ClasseAtivo.DOCUMENTACAO),
        ("notas.txt", ClasseAtivo.DOCUMENTACAO),
        ("src/app.py", ClasseAtivo.CODIGO),
        ("frontend/src/App.vue", ClasseAtivo.CODIGO),
        ("docs/conf.py", ClasseAtivo.CODIGO),
        ("Dockerfile", ClasseAtivo.CODIGO),
        ("docker-compose.yml", ClasseAtivo.CODIGO),
    ],
)
def test_classifica_codigo_e_documentacao(caminho, classe):
    assert classificar(caminho, "conteúdo") is classe


@pytest.mark.parametrize(
    "caminho",
    [
        "node_modules/lib/index.js",
        "frontend/node_modules/x.js",
        ".venv/lib/site.py",
        "build/app.js",
        "dist/bundle.js",
        "package-lock.json",
        "web/yarn.lock",
        "uv.lock",
        "static/app.min.js",
        "static/app.js.map",
        ".env",
        "config/.env.production",
        "app/migrations/0001_initial.py",
        "logo.png",
        "LICENSE",
    ],
)
def test_descarta_ruido(caminho):
    assert classificar(caminho, "conteúdo") is None


def test_descarta_arquivo_grande():
    assert classificar("src/dados.py", "x" * (TAMANHO_MAXIMO + 1)) is None


def test_descarta_binario():
    assert classificar("src/app.py", "abc\x00def") is None


def test_descarta_vazio():
    assert classificar("src/app.py", "  \n\n") is None
