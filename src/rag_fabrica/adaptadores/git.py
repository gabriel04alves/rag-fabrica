"""Coletor por git: clone completo na camada bruta (ADR-0009, ADR-0011).

O clone é completo, e não raso, porque a autoria (SPEC-008) lê o `git log`.
Os arquivos saem da árvore de cada ramo do remoto, sem checkout (ADR-0017), e o clone novo
nem cria a cópia de trabalho: só o `.git` fica em disco (SPEC-049).
Com `tamanho_maximo`, o blob maior que ele não é lido: a RAM do worker não cresce
com datasets e binários commitados, que a seleção descartaria depois (SPEC-049).
"""

import base64
import hashlib
import os
import subprocess
from collections.abc import Mapping
from datetime import datetime
from pathlib import Path

from rag_fabrica.dominio import Arquivo, Captura, Commit, MensagemCommit, Ramo, Repositorio

MODO_LINK = "120000"


def _autor_opaco(email: str) -> str:
    """Id estável do autor, sem o e-mail (RNF04). O login vem depois, do GitHub."""
    return hashlib.sha256(email.strip().lower().encode()).hexdigest()[:16]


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
    def __init__(
        self,
        dir_bruto: Path,
        token: str | None,
        url_base: str = "https://github.com",
        tamanho_maximo: int | None = None,
    ):
        self._dir_bruto = dir_bruto
        self._tamanho_maximo = tamanho_maximo
        self._url_base = url_base.rstrip("/")
        # Herda PATH e afins do processo; o token entra só como cabeçalho.
        self._ambiente = ambiente_com_token(dict(os.environ), token)

    def _destino(self, repositorio: Repositorio) -> Path:
        return self._dir_bruto / repositorio.owner / repositorio.nome

    def capturar(self, repositorio: Repositorio, atualizar: bool = True) -> Captura:
        """Clona ou atualiza o repositório; sem `atualizar`, só lê o clone (ADR-0009).

        Os arquivos são as versões de todos os ramos do remoto, cada par
        caminho e blob uma vez, com os ramos que o contêm. A árvore são os
        caminhos do ramo padrão, binários incluídos (SPEC-038).
        """
        destino = self._destino(repositorio)
        if not atualizar:
            destino = self._clone(repositorio)
        elif (destino / ".git").is_dir():
            self._git(destino, "fetch", "--prune", "--quiet", "origin")
            self._exigir_commits(destino)
        else:
            destino.parent.mkdir(parents=True, exist_ok=True)
            url = f"{self._url_base}/{repositorio.nome_completo}"
            # Sem checkout: nada lê a cópia de trabalho (54% da camada bruta, SPEC-049).
            self._git(destino.parent, "clone", "--no-checkout", "--quiet", url, destino.name)
            self._exigir_commits(destino)
        ramos = self._ramos(destino)
        padrao = next(r for r in ramos if r.padrao)
        arquivos, arvore = self._versoes(destino, ramos)
        return Captura(
            repositorio=repositorio,
            sha=padrao.sha,
            arquivos=arquivos,
            ramos=ramos,
            arvore=arvore,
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
            commits.append(Commit(datetime.fromisoformat(data), _autor_opaco(email)))
        return commits

    def mensagens(self, repositorio: Repositorio) -> list[MensagemCommit]:
        """Mensagens de todos os ramos do remoto, cada commit uma vez (ADR-0017).

        Os merges ficam de fora: o do GitHub repete o título do PR, que entra
        inteiro como discussão, e o local só diz que ramos se juntaram. O
        e-mail do autor vira o mesmo id opaco de `commits` e não sai do
        adaptador (RNF04).
        """
        destino = self._clone(repositorio)
        saida = self._git(
            destino, "log", "--remotes=origin", "--no-merges", "--reverse", "--name-only",
            "--format=%x1e%H%x1f%aI%x1f%ae%x1f%B%x1f",
        )
        ramos_do_commit = self._ramos_dos_commits(destino)
        mensagens = []
        for registro in saida.split("\x1e")[1:]:
            sha, data, email, mensagem, arquivos = registro.split("\x1f", 4)
            mensagens.append(
                MensagemCommit(
                    sha=sha,
                    data=datetime.fromisoformat(data),
                    mensagem=mensagem.strip(),
                    arquivos=[a for a in arquivos.splitlines() if a],
                    autor=_autor_opaco(email),
                    ramos=tuple(ramos_do_commit.get(sha, ())),
                )
            )
        return mensagens

    def _ramos_dos_commits(self, destino: Path) -> dict[str, list[str]]:
        """Os ramos do remoto que contêm cada commit, em ordem de nome (SPEC-043)."""
        ramos_do_commit: dict[str, list[str]] = {}
        for ramo in sorted(self._ramos(destino), key=lambda r: r.nome):
            for sha in self._git(destino, "rev-list", f"refs/remotes/origin/{ramo.nome}").split():
                ramos_do_commit.setdefault(sha, []).append(ramo.nome)
        return ramos_do_commit

    def ramos(self, repositorio: Repositorio) -> list[Ramo]:
        """Os ramos do remoto, com a data do último commit e qual é o padrão."""
        return self._ramos(self._clone(repositorio))

    def _ramos(self, destino: Path) -> list[Ramo]:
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

    def _versoes(self, raiz: Path, ramos: list[Ramo]) -> tuple[list[Arquivo], tuple[str, ...]]:
        """Os pares caminho e blob de todos os ramos, lidos sem checkout, e a árvore do padrão.

        O blob acima do `tamanho_maximo` fica na árvore, mas não vira `Arquivo` nem é lido.
        """
        ramos_da_versao: dict[tuple[str, str], list[str]] = {}
        do_padrao: list[str] = []
        for ramo in sorted(ramos, key=lambda r: r.nome):
            arvore = self._git(raiz, "ls-tree", "-r", "-l", "-z", f"refs/remotes/origin/{ramo.nome}")
            for entrada in filter(None, arvore.split("\0")):
                meta, caminho = entrada.split("\t", 1)
                modo, tipo, blob, tamanho = meta.split()
                # link simbólico e submódulo não são arquivos do repositório
                if tipo == "blob" and modo != MODO_LINK:
                    if ramo.padrao:
                        do_padrao.append(caminho)
                    if self._tamanho_maximo is not None and int(tamanho) > self._tamanho_maximo:
                        continue
                    ramos_da_versao.setdefault((caminho, blob), []).append(ramo.nome)
        conteudos = self._blobs(raiz, {blob for _, blob in ramos_da_versao})
        versoes = []
        for (caminho, blob), nomes in sorted(ramos_da_versao.items()):
            try:
                conteudo = conteudos[blob].decode("utf-8")
            except UnicodeDecodeError:
                continue  # binário
            versoes.append(Arquivo(caminho, conteudo, blob, tuple(nomes)))
        return versoes, tuple(sorted(do_padrao))

    def _blobs(self, raiz: Path, blobs: set[str]) -> dict[str, bytes]:
        """Lê todos os blobs num só processo, com `git cat-file --batch`."""
        ordem = sorted(blobs)
        saida = self._executar(raiz, ["cat-file", "--batch"], "".join(f"{b}\n" for b in ordem).encode())
        conteudos = {}
        posicao = 0
        for blob in ordem:
            fim_cabecalho = saida.index(b"\n", posicao)
            _, _, tamanho = saida[posicao:fim_cabecalho].split()
            inicio = fim_cabecalho + 1
            conteudos[blob] = saida[inicio : inicio + int(tamanho)]
            posicao = inicio + int(tamanho) + 1  # o conteúdo termina com uma quebra de linha
        return conteudos

    def _git(self, cwd: Path, *args: str) -> str:
        # Mesmas quebras de linha do modo texto do `subprocess`, para o `git log`.
        return self._executar(cwd, list(args)).decode().replace("\r\n", "\n").replace("\r", "\n")

    def _executar(self, cwd: Path, args: list[str], entrada: bytes | None = None) -> bytes:
        resultado = subprocess.run(
            ["git", *args], cwd=cwd, env=self._ambiente, input=entrada, capture_output=True
        )
        if resultado.returncode != 0:
            raise RuntimeError(f"git {args[0]} falhou: {resultado.stderr.decode(errors='replace').strip()}")
        return resultado.stdout
