"""`ArquivosAvaliacao`: o golden no repositório e as rodadas no volume, em JSON e JSONL (SPEC-057, RNF03).

Cada rodada tem uma pasta, `<dir_rodadas>/<rodada>/`, com `registro.json`,
`saidas.jsonl`, `julgamentos.jsonl` e os relatórios.
"""

import json
import os
import re
from pathlib import Path
from typing import Any

_NOME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


class ArquivosAvaliacao:
    def __init__(self, golden: Path, dir_rodadas: Path | None = None):
        self._golden = golden
        self._dir_rodadas = dir_rodadas

    def linhas_do_golden(self) -> list[str]:
        return self._golden.read_text(encoding="utf-8").splitlines()

    def ler_registro(self, rodada: str) -> dict[str, Any] | None:
        arquivo = self._pasta(rodada) / "registro.json"
        return json.loads(arquivo.read_text(encoding="utf-8")) if arquivo.is_file() else None

    def gravar_registro(self, rodada: str, registro: dict[str, Any]) -> None:
        self._gravar(self._pasta(rodada, criar=True) / "registro.json", _json(registro, indent=2) + "\n")

    def saidas(self, rodada: str) -> list[dict[str, Any]]:
        return self._linhas(self._pasta(rodada) / "saidas.jsonl")

    def acrescentar_saida(self, rodada: str, saida: dict[str, Any]) -> None:
        self._acrescentar(self._pasta(rodada, criar=True) / "saidas.jsonl", saida)

    def julgamentos(self, rodada: str) -> list[dict[str, Any]]:
        return self._linhas(self._pasta(rodada) / "julgamentos.jsonl")

    def acrescentar_julgamento(self, rodada: str, julgamento: dict[str, Any]) -> None:
        self._acrescentar(self._pasta(rodada, criar=True) / "julgamentos.jsonl", julgamento)

    def gravar_relatorio(self, rodada: str, nome: str, texto: str) -> str:
        if nome not in ("relatorio.md", "relatorio.json"):
            raise ValueError(f"Relatório desconhecido: {nome}")
        arquivo = self._pasta(rodada, criar=True) / nome
        self._gravar(arquivo, texto)
        return str(arquivo)

    def _pasta(self, rodada: str, criar: bool = False) -> Path:
        if self._dir_rodadas is None:
            raise RuntimeError("A composição não deu a pasta das rodadas")
        if not _NOME.match(rodada):
            raise ValueError(f"Nome de rodada inválido: {rodada!r} (letras, números, ponto, hífen e sublinhado)")
        pasta = self._dir_rodadas / rodada
        if criar:
            pasta.mkdir(parents=True, exist_ok=True)
        return pasta

    @staticmethod
    def _linhas(arquivo: Path) -> list[dict[str, Any]]:
        if not arquivo.is_file():
            return []
        return [json.loads(l) for l in arquivo.read_text(encoding="utf-8").splitlines() if l.strip()]

    @staticmethod
    def _acrescentar(arquivo: Path, dados: dict[str, Any]) -> None:
        with arquivo.open("a", encoding="utf-8") as saida:
            saida.write(_json(dados) + "\n")
            saida.flush()
            os.fsync(saida.fileno())

    @staticmethod
    def _gravar(arquivo: Path, texto: str) -> None:
        temporario = arquivo.with_suffix(arquivo.suffix + ".tmp")
        temporario.write_text(texto, encoding="utf-8")
        os.replace(temporario, arquivo)


def _json(dados: Any, indent: int | None = None) -> str:
    # NaN não é JSON: a distância do contexto fixo já vem nula.
    return json.dumps(dados, ensure_ascii=False, indent=indent, allow_nan=False)
