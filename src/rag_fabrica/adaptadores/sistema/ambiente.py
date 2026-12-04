"""`AmbienteLocal`: o commit, as bibliotecas e a data de coleta para o registro da rodada (RNF03, SPEC-057)."""

import subprocess
from datetime import UTC, datetime
from importlib import metadata
from pathlib import Path

# As bibliotecas que mudam o resultado: índice, embedding, geração e juiz.
BIBLIOTECAS = (
    "rag-fabrica",
    "chromadb",
    "sentence-transformers",
    "transformers",
    "torch",
    "google-genai",
    "ragas",
    "openai",
    "instructor",
    "langchain-core",
)

DESCONHECIDO = "desconhecido"


class AmbienteLocal:
    def __init__(self, raiz: Path, dir_bruto: Path):
        self._raiz = raiz
        self._dir_bruto = dir_bruto

    def commit(self) -> str:
        """O HEAD, com `+sujo` quando há mudança não commitada: o código avaliado não é o do SHA."""
        try:
            sha = self._git("rev-parse", "HEAD")
            sujo = bool(self._git("status", "--porcelain", "--untracked-files=no"))
        except (OSError, subprocess.CalledProcessError):
            return DESCONHECIDO
        return f"{sha}+sujo" if sujo else sha

    def bibliotecas(self) -> dict[str, str]:
        versoes = {}
        for nome in BIBLIOTECAS:
            try:
                versoes[nome] = metadata.version(nome)
            except metadata.PackageNotFoundError:
                continue
        return versoes

    def coleta_discussoes(self, repositorio: str) -> str | None:
        """A hora da última escrita do bruto das discussões, que a coleta grava inteiro (ADR-0009)."""
        owner, _, nome = repositorio.partition("/")
        arquivo = self._dir_bruto / owner / f"{nome}.discussoes.json"
        if not arquivo.is_file():
            return None
        return datetime.fromtimestamp(arquivo.stat().st_mtime, UTC).isoformat(timespec="seconds")

    def _git(self, *argumentos: str) -> str:
        saida = subprocess.run(
            ["git", *argumentos], cwd=self._raiz, capture_output=True, text=True, check=True, timeout=30
        )
        return saida.stdout.strip()
