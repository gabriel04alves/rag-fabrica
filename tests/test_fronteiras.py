"""Fronteiras da arquitetura checadas pelo import-linter (RNF01)."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
LINT_IMPORTS = Path(sys.executable).with_name("lint-imports")


def _lint_imports(raiz_pacote: Path) -> subprocess.CompletedProcess:
    ambiente = {**os.environ, "PYTHONPATH": str(raiz_pacote)}
    return subprocess.run(
        [str(LINT_IMPORTS), "--config", str(RAIZ / "pyproject.toml"), "--no-cache"],
        cwd=raiz_pacote,
        env=ambiente,
        capture_output=True,
        text=True,
    )


def test_contratos_passam():
    resultado = _lint_imports(RAIZ / "src")
    assert resultado.returncode == 0, resultado.stdout


def test_dominio_importando_sdk_quebra_o_contrato(tmp_path):
    shutil.copytree(RAIZ / "src" / "rag_fabrica", tmp_path / "rag_fabrica")
    (tmp_path / "rag_fabrica" / "dominio" / "infrator.py").write_text("import chromadb\n")
    resultado = _lint_imports(tmp_path)
    assert resultado.returncode != 0
    assert "rag_fabrica.dominio.infrator -> chromadb" in resultado.stdout


def test_app_importando_adaptador_quebra_o_contrato(tmp_path):
    shutil.copytree(RAIZ / "src" / "rag_fabrica", tmp_path / "rag_fabrica")
    (tmp_path / "rag_fabrica" / "app" / "infrator.py").write_text(
        "import rag_fabrica.adaptadores\n"
    )
    resultado = _lint_imports(tmp_path)
    assert resultado.returncode != 0


def test_pagina_executando_trabalho_do_worker_quebra_o_contrato(tmp_path):
    shutil.copytree(RAIZ / "src" / "rag_fabrica", tmp_path / "rag_fabrica")
    (tmp_path / "rag_fabrica" / "app" / "app_pages" / "infratora.py").write_text(
        "from rag_fabrica.aplicacao.ingerir import Ingerir\n"
    )
    resultado = _lint_imports(tmp_path)
    assert resultado.returncode != 0
    assert "rag_fabrica.app.app_pages.infratora -> rag_fabrica.aplicacao.ingerir" in resultado.stdout
