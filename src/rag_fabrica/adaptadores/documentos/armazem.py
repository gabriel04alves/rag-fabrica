"""Originais e partes dos documentos enviados no disco (RF04, ADR-0009)."""

import json
from collections.abc import Sequence
from pathlib import Path

from rag_fabrica.dominio import FormatoDocumento, Parte


class ArmazemEmDisco:
    """Original e partes em `<bruto>/documentos/`, pelo hash do original."""

    def __init__(self, raiz: Path):
        self._dir = raiz / "documentos"

    def guardar_original(self, hash: str, formato: FormatoDocumento, conteudo: bytes) -> None:
        self._dir.mkdir(parents=True, exist_ok=True)
        (self._dir / f"{hash}{formato.extensao}").write_bytes(conteudo)

    def ler_original(self, hash: str, formato: FormatoDocumento) -> bytes:
        return (self._dir / f"{hash}{formato.extensao}").read_bytes()

    def guardar_partes(self, hash: str, partes: Sequence[Parte]) -> None:
        self._dir.mkdir(parents=True, exist_ok=True)
        dados = [
            {"numero": p.numero, "texto": p.texto, "pagina": p.pagina, "titulo": p.titulo} for p in partes
        ]
        (self._dir / f"{hash}.partes.json").write_text(json.dumps(dados, ensure_ascii=False), encoding="utf-8")

    def apagar(self, hash: str, formato: FormatoDocumento) -> None:
        (self._dir / f"{hash}{formato.extensao}").unlink(missing_ok=True)
        (self._dir / f"{hash}.partes.json").unlink(missing_ok=True)

    def ler_partes(self, hash: str) -> list[Parte]:
        arquivo = self._dir / f"{hash}.partes.json"
        if not arquivo.exists():
            return []
        return [Parte(**p) for p in json.loads(arquivo.read_text(encoding="utf-8"))]
