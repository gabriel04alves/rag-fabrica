"""`ArquivosAvaliacao`: o golden no repositório e as rodadas no volume, em JSON e JSONL (SPEC-057, RNF03)."""

from pathlib import Path


class ArquivosAvaliacao:
    def __init__(self, golden: Path):
        self._golden = golden

    def linhas_do_golden(self) -> list[str]:
        return self._golden.read_text(encoding="utf-8").splitlines()
