"""Só o módulo de composição lê o .env e o ambiente (RNF05)."""

import re
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src" / "rag_fabrica"
LEITURA_DE_AMBIENTE = re.compile(r"os\.environ|getenv|dotenv")


def test_so_a_composicao_le_o_ambiente():
    infratores = [
        str(arquivo.relative_to(SRC))
        for arquivo in SRC.rglob("*.py")
        if arquivo.name != "composicao.py" or arquivo.parent != SRC
        if LEITURA_DE_AMBIENTE.search(arquivo.read_text(encoding="utf-8"))
    ]
    assert infratores == []
