"""Coletor por git: clone completo na camada bruta (ADR-0009, ADR-0011).

O clone é completo, e não raso, porque a autoria (SPEC-008) lê o `git log`.
"""

import base64
import os
import subprocess
from collections.abc import Mapping
from pathlib import Path

from rag_fabrica.dominio import Arquivo, Captura, Repositorio


def ambiente_com_token(base: Mapping[str, str], token: str | None) -> dict[str, str]:
    """Põe o token num cabeçalho HTTP via variáveis do git.

    Assim o token não aparece na URL, no `.git/config` do clone nem na lista de
    processos.
    """
    ambiente = dict(base)
    if token:
        credencial = base64.b64encode(f"x-access-token:{token}".encode()).decode()
        ambiente |= {
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": "http.extraHeader",
            "GIT_CONFIG_VALUE_0": f"Authorization: Basic {credencial}",
        }
    return ambiente


class ColetorGit:
    def __init__(self, dir_bruto: Path, token: str | None, url_base: str = "https://github.com"):
        self._dir_bruto = dir_bruto
        self._url_base = url_base.rstrip("/")
        # Herda PATH e afins do processo; o token entra só como cabeçalho.
        self._ambiente = ambiente_com_token(dict(os.environ), token)

    def capturar(self, repositorio: Repositorio) -> Captura:
        destino = self._dir_bruto / repositorio.owner / repositorio.nome
        if (destino / ".git").is_dir():
            self._git(destino, "fetch", "--prune", "--quiet", "origin")
            self._git(destino, "reset", "--hard", "--quiet", "origin/HEAD")
        else:
            destino.parent.mkdir(parents=True, exist_ok=True)
            url = f"{self._url_base}/{repositorio.nome_completo}"
            self._git(destino.parent, "clone", "--quiet", url, destino.name)
        return Captura(
            repositorio=repositorio,
            sha=self._git(destino, "rev-parse", "HEAD").strip(),
            arquivos=list(self._arquivos(destino)),
        )

    def _arquivos(self, raiz: Path):
        for caminho in self._git(raiz, "ls-files", "-z").split("\0"):
            arquivo = raiz / caminho
            if not caminho or arquivo.is_symlink() or not arquivo.is_file():
                continue
            try:
                yield Arquivo(caminho, arquivo.read_bytes().decode("utf-8"))
            except UnicodeDecodeError:
                continue  # binário

    def _git(self, cwd: Path, *args: str) -> str:
        resultado = subprocess.run(
            ["git", *args], cwd=cwd, env=self._ambiente, capture_output=True, text=True
        )
        if resultado.returncode != 0:
            raise RuntimeError(f"git {args[0]} falhou: {resultado.stderr.strip()}")
        return resultado.stdout
