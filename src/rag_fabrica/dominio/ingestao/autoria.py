"""Autoria pelo handle do GitHub, a classe A5 (RF13, RNF04).

O autor de um commit chega como id opaco, o hash do e-mail feito no
adaptador git; o login vem do GitHub. Nome do git e e-mail nunca chegam aqui.
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime
from pathlib import PurePosixPath

from rag_fabrica.dominio.ingestao.captura import MensagemCommit

# Quem fez commits com um e-mail sem conta no GitHub (decisão da SPEC-008).
SEM_CONTA = "autor sem conta no GitHub"

AUTORES_POR_CAMINHO = 5


def handle(login: str | None) -> str:
    return f"@{login}" if login else SEM_CONTA


def e_bot(login: str | None) -> bool:
    return bool(login) and login.endswith("[bot]")


@dataclass(frozen=True)
class Contribuicao:
    handle: str
    commits: int
    primeira: datetime
    ultima: datetime


def _dentro(caminho: str, diretorio: str) -> bool:
    return PurePosixPath(caminho).is_relative_to(diretorio)


def contribuicoes(
    mensagens: Iterable[MensagemCommit],
    logins: Mapping[str, str | None],
    diretorio: str = "",
) -> list[Contribuicao]:
    """Quem fez commits que tocam o diretório (vazio: o repositório), do que mais fez ao que menos fez."""
    datas: dict[str, list[datetime]] = {}
    for mensagem in mensagens:
        login = logins.get(mensagem.autor)
        if e_bot(login):
            continue
        if diretorio and not any(_dentro(a, diretorio) for a in mensagem.arquivos):
            continue
        datas.setdefault(handle(login), []).append(mensagem.data)
    return sorted(
        (Contribuicao(h, len(d), min(d), max(d)) for h, d in datas.items()),
        key=lambda c: (-c.commits, c.handle),
    )


def autores_por_caminho(
    mensagens: Iterable[MensagemCommit],
    logins: Mapping[str, str | None],
    n: int = AUTORES_POR_CAMINHO,
) -> dict[str, tuple[str, ...]]:
    """Os n autores com mais commits em cada caminho, sem bots."""
    contagem: dict[str, dict[str, int]] = {}
    for mensagem in mensagens:
        login = logins.get(mensagem.autor)
        if e_bot(login):
            continue
        for caminho in mensagem.arquivos:
            por_autor = contagem.setdefault(caminho, {})
            por_autor[handle(login)] = por_autor.get(handle(login), 0) + 1
    return {
        caminho: tuple(h for h, _ in sorted(por_autor.items(), key=lambda i: (-i[1], i[0]))[:n])
        for caminho, por_autor in contagem.items()
    }
