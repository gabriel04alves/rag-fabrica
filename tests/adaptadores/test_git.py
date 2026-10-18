"""Adaptador git testado contra um repositório local, sem rede."""

import subprocess
from pathlib import Path

import pytest

from rag_fabrica.adaptadores.git import ColetorGit, ambiente_com_token
from rag_fabrica.dominio import Repositorio

REPO = Repositorio("fabrica-ifc", "portal")


def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-c", "user.name=teste", "-c", "user.email=teste@exemplo.invalid", *args],
        cwd=cwd, check=True, capture_output=True, text=True,
    ).stdout.strip()


@pytest.fixture
def origem(tmp_path) -> Path:
    raiz = tmp_path / "origem" / "fabrica-ifc" / "portal"
    raiz.mkdir(parents=True)
    _git(raiz, "init", "-q", "-b", "main")
    (raiz / "README.md").write_text("# Portal\n")
    (raiz / "src").mkdir()
    (raiz / "src" / "app.py").write_text("print('oi')\n")
    (raiz / "logo.bin").write_bytes(b"\x89PNG\x00\xff\xfe")
    (raiz / ".gitignore").write_text("ignorado.txt\n")
    (raiz / "ignorado.txt").write_text("fora do git\n")
    _git(raiz, "add", ".")
    _git(raiz, "commit", "-q", "-m", "inicial")
    return raiz


def _coletor(tmp_path) -> ColetorGit:
    return ColetorGit(tmp_path / "bruto", token=None, url_base=(tmp_path / "origem").as_uri())


def test_clona_na_camada_bruta_e_le_os_arquivos_versionados(tmp_path, origem):
    captura = _coletor(tmp_path).capturar(REPO)
    assert (tmp_path / "bruto" / "fabrica-ifc" / "portal" / ".git").is_dir()
    assert captura.sha == _git(origem, "rev-parse", "HEAD")
    conteudos = {a.caminho: a.conteudo for a in captura.arquivos}
    assert conteudos == {
        ".gitignore": "ignorado.txt\n",
        "README.md": "# Portal\n",
        "src/app.py": "print('oi')\n",
    }


def test_segunda_captura_atualiza_o_clone(tmp_path, origem):
    coletor = _coletor(tmp_path)
    coletor.capturar(REPO)
    (origem / "NOVO.md").write_text("novo\n")
    _git(origem, "add", ".")
    _git(origem, "commit", "-q", "-m", "novo")
    captura = coletor.capturar(REPO)
    assert captura.sha == _git(origem, "rev-parse", "HEAD")
    assert "NOVO.md" in {a.caminho for a in captura.arquivos}


def test_token_vai_no_cabecalho_e_nunca_na_url():
    ambiente = ambiente_com_token({"PATH": "/bin"}, "tok")
    assert ambiente["GIT_CONFIG_KEY_0"] == "http.extraHeader"
    assert ambiente["GIT_CONFIG_VALUE_0"].startswith("Authorization: Basic ")
    assert "tok" not in ambiente["GIT_CONFIG_VALUE_0"]  # vai em base64
    assert ambiente["PATH"] == "/bin"


def test_sem_token_o_ambiente_nao_muda():
    assert ambiente_com_token({"PATH": "/bin"}, None) == {"PATH": "/bin"}
