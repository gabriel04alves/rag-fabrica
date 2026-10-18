"""Coletor por git: clone completo na camada bruta (ADR-0009, ADR-0011).

O clone é completo, e não raso, porque a autoria (SPEC-008) lê o `git log`.
"""

import base64
import hashlib
import os
import subprocess
from collections.abc import Mapping
from datetime import datetime
from pathlib import Path

from rag_fabrica.dominio import Arquivo, Captura, Commit, MensagemCommit, Ramo, Repositorio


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

    def _destino(self, repositorio: Repositorio) -> Path:
        return self._dir_bruto / repositorio.owner / repositorio.nome

    def capturar(self, repositorio: Repositorio, atualizar: bool = True) -> Captura:
        """Clona ou atualiza o repositório; sem `atualizar`, só lê o clone (ADR-0009)."""
        destino = self._destino(repositorio)
        if not atualizar:
            destino = self._clone(repositorio)
        elif (destino / ".git").is_dir():
            self._git(destino, "fetch", "--prune", "--quiet", "origin")
            self._exigir_commits(destino)
            self._git(destino, "reset", "--hard", "--quiet", "origin/HEAD")
        else:
            destino.parent.mkdir(parents=True, exist_ok=True)
            url = f"{self._url_base}/{repositorio.nome_completo}"
            self._git(destino.parent, "clone", "--quiet", url, destino.name)
            self._exigir_commits(destino)
        return Captura(
            repositorio=repositorio,
            sha=self._git(destino, "rev-parse", "HEAD").strip(),
            arquivos=list(self._arquivos(destino)),
        )

    def _clone(self, repositorio: Repositorio) -> Path:
        destino = self._destino(repositorio)
        if not (destino / ".git").is_dir():
            raise RuntimeError(f"{repositorio.nome_completo} não está na camada bruta")
        return destino

    def commits(self, repositorio: Repositorio) -> list[Commit]:
        """Commits de todos os ramos do remoto, cada um uma vez (ADR-0017).

        O e-mail do autor vira um hash aqui mesmo e não sai do adaptador (RNF04).
        """
        destino = self._clone(repositorio)
        saida = self._git(destino, "log", "--remotes=origin", "--reverse", "--format=%aI%x09%ae")
        commits = []
        for linha in saida.splitlines():
            data, email = linha.split("\t", 1)
            autor = hashlib.sha256(email.strip().lower().encode()).hexdigest()[:16]
            commits.append(Commit(datetime.fromisoformat(data), autor))
        return commits

    def mensagens(self, repositorio: Repositorio) -> list[MensagemCommit]:
        """Mensagens de todos os ramos do remoto, cada commit uma vez (ADR-0017).

        Os merges ficam de fora: o do GitHub repete o título do PR, que entra
        inteiro como discussão, e o local só diz que ramos se juntaram. O
        autor não sai do adaptador (RNF04).
        """
        destino = self._clone(repositorio)
        saida = self._git(
            destino, "log", "--remotes=origin", "--no-merges", "--reverse", "--name-only",
            "--format=%x1e%H%x1f%aI%x1f%B%x1f",
        )
        mensagens = []
        for registro in saida.split("\x1e")[1:]:
            sha, data, mensagem, arquivos = registro.split("\x1f", 3)
            mensagens.append(
                MensagemCommit(
                    sha=sha,
                    data=datetime.fromisoformat(data),
                    mensagem=mensagem.strip(),
                    arquivos=[a for a in arquivos.splitlines() if a],
                )
            )
        return mensagens

    def ramos(self, repositorio: Repositorio) -> list[Ramo]:
        """Os ramos do remoto, com a data do último commit e qual é o padrão."""
        destino = self._clone(repositorio)
        padrao = self._git(destino, "symbolic-ref", "--quiet", "refs/remotes/origin/HEAD").strip()
        saida = self._git(
            destino, "for-each-ref", "--format=%(refname)%09%(committerdate:iso-strict)%09%(objectname)",
            "refs/remotes/origin",
        )
        ramos = []
        for linha in saida.splitlines():
            ref, data, sha = linha.split("\t", 2)
            if ref == "refs/remotes/origin/HEAD":
                continue
            ramos.append(
                Ramo(
                    ref.removeprefix("refs/remotes/origin/"),
                    datetime.fromisoformat(data),
                    ref == padrao,
                    sha,
                )
            )
        return ramos

    def _exigir_commits(self, destino: Path) -> None:
        """Um repositório criado no GitHub e nunca usado clona sem nenhum ramo."""
        if not self._git(destino, "for-each-ref", "--count=1", "refs/remotes/origin").strip():
            raise RuntimeError("repositório vazio, sem commits")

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
