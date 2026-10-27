"""O ramo nomeado na pergunta: nome oficial e reconhecimento (SPEC-044).

O catálogo é a lista de ramos do escopo na última ingestão, não o GitHub. O
nome sai sempre como no catálogo, com a caixa original; a comparação ignora a
caixa e os prefixos `origin/` e `refs/heads/`.
"""

import re
from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum

# Nomes comuns de ramo de integração: reconhecidos mesmo quando o escopo não os tem.
NOMES_DE_INTEGRACAO = ("dev", "develop", "development", "homolog", "staging", "main", "master")

_PREFIXOS = ("refs/heads/", "origin/")
# Um nome sem estes sinais (como `dev` ou `docs`) só conta com uma pista antes.
_NOME_COMPOSTO = re.compile(r"[/_\-\d]")
_PISTA = re.compile(r"(?:\b(?:ramo|branch|na|no|da|do|em)\s+`?|`)$", re.IGNORECASE)
_ANTES = r"(?<![\w/.\-])"
_DEPOIS = r"(?![\w/\-]|\.\w)"
_PREFIXO = r"(?:refs/heads/|origin/)"
# Depois de `ramo` ou `branch`, um nome entre crases ou com cara de ramo.
_DEPOIS_DE_RAMO = re.compile(r"\b(?:ramo|branch)\s+(`[^`\s]+`|[\w.\-]+(?:/[\w.\-]+)+|[\w.\-]+)", re.IGNORECASE)
_COM_PREFIXO = re.compile(rf"{_ANTES}{_PREFIXO}([\w.\-]+(?:/[\w.\-]+)*)", re.IGNORECASE)


class SituacaoRamo(StrEnum):
    """Onde está a evidência do ramo pedido, para o registro da consulta (RNF03)."""

    NO_RAMO = "no_ramo"  # a evidência veio do ramo pedido
    EM_OUTRO_RAMO = "em_outro_ramo"  # o ramo não tem; outro ramo do escopo tem
    SEM_CONTEUDO = "sem_conteudo"  # o ramo existe e nenhum ramo tem o conteúdo
    INEXISTENTE = "inexistente"  # nenhum repositório do escopo tem o ramo
    FORA_DO_INDICE = "fora_do_indice"  # o ramo existe, mas a regra do ADR-0027 o deixou fora (SPEC-043)


@dataclass(frozen=True)
class RamoReconhecido:
    nome: str  # como no catálogo; fora dele, como na pergunta, sem prefixo
    no_catalogo: bool


def normalizar_ramo(nome: str) -> str:
    """A forma de comparar: sem espaços, sem `refs/heads/` nem `origin/`, sem caixa."""
    return _sem_prefixo(nome.strip()).casefold()


def reconhecer_ramo(texto: str, catalogo: Iterable[str]) -> RamoReconhecido | None:
    """O ramo que a pergunta nomeia; o do catálogo vem antes do desconhecido.

    O nome casa como palavra inteira. Nome simples só conta com uma pista antes:
    `ramo`, `branch`, `na`, `no`, `da`, `do`, `em`, `origin/` ou crase. Com mais
    de um, fica o mais longo e, no empate, o primeiro na pergunta.
    """
    achados: list[tuple[int, int, str]] = []
    for nome in dict.fromkeys(catalogo):
        if (posicao := _posicao(texto, nome)) is not None:
            achados.append((-len(nome), posicao, nome))
    if achados:
        return RamoReconhecido(min(achados)[2], no_catalogo=True)
    desconhecido = _desconhecido(texto)
    return RamoReconhecido(desconhecido, no_catalogo=False) if desconhecido else None


def _posicao(texto: str, nome: str) -> int | None:
    """Onde o nome aparece na pergunta, já sem o prefixo; nulo se não aparece como ramo."""
    padrao = re.compile(rf"{_ANTES}({_PREFIXO})?({re.escape(nome)}){_DEPOIS}", re.IGNORECASE)
    simples = not _NOME_COMPOSTO.search(nome)
    for achado in padrao.finditer(texto):
        if not simples or achado.group(1) or _PISTA.search(texto[: achado.start()]):
            return achado.start(2)
    return None


def _desconhecido(texto: str) -> str | None:
    """Um nome que a pergunta trata como ramo, mesmo fora do catálogo (RF14)."""
    candidatos: list[tuple[int, str]] = []
    for achado in _DEPOIS_DE_RAMO.finditer(texto):
        nome = achado.group(1)
        if nome.startswith("`") or _NOME_COMPOSTO.search(nome) or nome.lower() in NOMES_DE_INTEGRACAO:
            candidatos.append((achado.start(1), nome.strip("`")))
    candidatos += [(a.start(), a.group(1)) for a in _COM_PREFIXO.finditer(texto)]
    for integracao in NOMES_DE_INTEGRACAO:
        if (posicao := _posicao(texto, integracao)) is not None:
            candidatos.append((posicao, texto[posicao : posicao + len(integracao)]))
    if not candidatos:
        return None
    return _sem_prefixo(min(candidatos)[1]).rstrip(".")


def _sem_prefixo(nome: str) -> str:
    for prefixo in _PREFIXOS:
        if nome.lower().startswith(prefixo):
            nome = nome[len(prefixo) :]
    return nome


def sem_ramo_no_texto(texto: str, ramo: str) -> str:
    """O texto da busca sem o nome do ramo e a pista dele ("na dev", "no ramo dev").

    Com o filtro ativo, o ramo já está na busca; no embedding, a palavra puxa
    arquivos com o nome parecido, como `.devcontainer` (verificação da SPEC-044).
    Se não sobra nada além do ramo, o texto fica como veio.
    """
    padrao = re.compile(
        rf"\s*(?:\b(?:na|no|nas|nos|da|do|em)\s+)?(?:\b(?:ramo|branch)\s+)?`?{_ANTES}{_PREFIXO}?"
        rf"{re.escape(_sem_prefixo(ramo))}{_DEPOIS}`?",
        re.IGNORECASE,
    )
    limpo = re.sub(r"\s+([?.!,;:])", r"\1", " ".join(padrao.sub(" ", texto).split()))
    return limpo if re.search(r"\w", limpo) else texto
