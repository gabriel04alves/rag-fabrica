"""O ambiente da rodada: commit, bibliotecas e data de coleta (SPEC-057, RNF03)."""

import os
import subprocess

from rag_fabrica.adaptadores.sistema.ambiente import DESCONHECIDO, AmbienteLocal


def test_commit_e_sujo(tmp_path):
    def git(*a):
        subprocess.run(["git", *a], cwd=tmp_path, check=True, capture_output=True)

    git("init", "-q")
    (tmp_path / "a.txt").write_text("1")
    git("add", "a.txt")
    git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x")
    ambiente = AmbienteLocal(tmp_path, tmp_path / "bruto")
    sha = ambiente.commit()
    assert len(sha) == 40 and "+" not in sha
    (tmp_path / "a.txt").write_text("2")
    assert ambiente.commit() == f"{sha}+sujo"


def test_fora_de_um_clone(tmp_path):
    assert AmbienteLocal(tmp_path / "nada", tmp_path).commit() == DESCONHECIDO


def test_bibliotecas_e_coleta(tmp_path):
    ambiente = AmbienteLocal(tmp_path, tmp_path)
    assert "chromadb" in ambiente.bibliotecas()
    assert ambiente.coleta_discussoes("o/r") is None
    arquivo = tmp_path / "o" / "r.discussoes.json"
    arquivo.parent.mkdir()
    arquivo.write_text("{}")
    os.utime(arquivo, (1_764_590_400, 1_764_590_400))
    assert ambiente.coleta_discussoes("o/r") == "2025-12-01T12:00:00+00:00"
