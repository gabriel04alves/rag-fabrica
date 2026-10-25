"""Lançador do app: o segredo do login vai do `.env` ao Streamlit em memória (RNF05, SPEC-014)."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SERVIDOR = Path(__file__).parents[2] / "src" / "rag_fabrica" / "app" / "servidor.py"

# Roda num processo à parte: o `st.App` fixa o script principal no processo todo.
SONDA = """
import json, runpy
modulo = runpy.run_path({caminho!r})
app = modulo["app"]
print(json.dumps({{"tipo": type(app).__name__, "segredos": app._programmatic_secrets}}))
"""


def _lancar(tmp_path: Path, env: str) -> dict:
    (tmp_path / ".env").write_text(env)
    saida = subprocess.run(
        [sys.executable, "-c", SONDA.format(caminho=str(SERVIDOR))],
        cwd=tmp_path, capture_output=True, text=True, check=True, timeout=60,
        env={"PATH": "/usr/bin:/bin"},
    )
    return json.loads(saida.stdout.strip().splitlines()[-1])


@pytest.mark.parametrize(
    ("env", "tem_auth"),
    [
        (
            "GEMINI_API_KEY=k\nRAG_LOGIN=google\nGOOGLE_CLIENT_ID=id\nGOOGLE_CLIENT_SECRET=s\n"
            f"RAG_COOKIE_SECRET={'c' * 32}\nRAG_URL_PUBLICA=http://localhost:8501\n",
            True,
        ),
        ("GEMINI_API_KEY=k\nRAG_LOGIN=local\n", False),
        # Configuração incompleta: o lançador sobe sem login, e o app mostra o erro.
        ("GEMINI_API_KEY=k\nRAG_LOGIN=google\n", False),
    ],
)
def test_lancador_entrega_o_auth_so_com_o_google_configurado(tmp_path, env, tem_auth):
    lancado = _lancar(tmp_path, env)
    assert lancado["tipo"] == "App"
    segredos = lancado["segredos"] or {}
    assert ("auth" in segredos) is tem_auth
    if tem_auth:
        assert segredos["auth"]["redirect_uri"] == "http://localhost:8501/oauth2callback"
