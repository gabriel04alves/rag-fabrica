"""Só o módulo de composição lê o .env e o ambiente (RNF05)."""

import re
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src" / "rag_fabrica"
# Ler uma variável é proibido fora da composição. Repassar o ambiente inteiro a
# um subprocesso (`dict(os.environ)`, no adaptador git) não lê configuração.
LEITURA_DE_AMBIENTE = re.compile(r"getenv|os\.environ\[|os\.environ\.get|dotenv")


def test_so_a_composicao_le_o_ambiente():
    infratores = [
        str(arquivo.relative_to(SRC))
        for arquivo in SRC.rglob("*.py")
        if arquivo.name != "composicao.py" or arquivo.parent != SRC
        if LEITURA_DE_AMBIENTE.search(arquivo.read_text(encoding="utf-8"))
    ]
    assert infratores == []
