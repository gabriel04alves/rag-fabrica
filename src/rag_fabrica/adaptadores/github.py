"""Metadados da organização, issues, PRs e autores pela GraphQL do GitHub (ADR-0011).

Usa só a biblioteca padrão (`urllib`). O token entra no cabeçalho e não sai
daqui: as mensagens de erro levam o status e a operação, nunca o corpo da
resposta nem os cabeçalhos, para que nada vaze para `jobs` ou para a tela (RNF05).
"""

import json
import os
import re
import urllib.error
import urllib.request
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

from rag_fabrica.dominio import (
    Comentario,
    Discussao,
    Discussoes,
    MetadadosRepositorio,
    Repositorio,
    TipoFonte,
)

URL_GRAPHQL = "https://api.github.com/graphql"

VISIBILIDADE = {"PUBLIC": "publico", "PRIVATE": "privado", "INTERNAL": "interno"}

REPOSITORIOS = """
query repositorios($org: String!, $cursor: String) {
  organization(login: $org) {
    repositories(first: 100, after: $cursor, orderBy: {field: NAME, direction: ASC}) {
      pageInfo { hasNextPage endCursor }
      nodes { name visibility primaryLanguage { name } }
    }
  }
}
"""

ISSUES = """
query issues($owner: String!, $nome: String!, $cursor: String) {
  repository(owner: $owner, name: $nome) {
    issues(first: 100, after: $cursor) {
      pageInfo { hasNextPage endCursor }
      nodes { comments { totalCount } }
    }
  }
}
"""

# Comentários de revisão ficam nas threads. Um PR com mais de 100 threads é
# raro na Fábrica; acima disso, a contagem fica por baixo, o que só pode tirar
# um PR da lista de candidatos, nunca incluir um indevido.
PULL_REQUESTS = """
query pullRequests($owner: String!, $nome: String!, $cursor: String) {
  repository(owner: $owner, name: $nome) {
    pullRequests(first: 50, after: $cursor) {
      pageInfo { hasNextPage endCursor }
      nodes {
        comments { totalCount }
        reviewThreads(first: 100) { nodes { comments { totalCount } } }
      }
    }
  }
}
"""


# Conteúdo das discussões, para a classe A3, com o login de quem escreveu e
# nunca o e-mail (SPEC-008, RNF04). Os limites por página cabem no custo da GraphQL; acima deles a
# discussão fica marcada como incompleta, nunca omitida em silêncio.
DISCUSSOES_ISSUES = """
query discussoesIssues($owner: String!, $nome: String!, $cursor: String) {
  repository(owner: $owner, name: $nome) {
    issues(first: 50, after: $cursor, orderBy: {field: CREATED_AT, direction: ASC}) {
      pageInfo { hasNextPage endCursor }
      nodes {
        number title body state createdAt updatedAt closedAt author { login }
        comments(first: 100) { totalCount nodes { body createdAt author { login } } }
      }
    }
  }
}
"""

DISCUSSOES_PRS = """
query discussoesPrs($owner: String!, $nome: String!, $cursor: String) {
  repository(owner: $owner, name: $nome) {
    pullRequests(first: 20, after: $cursor, orderBy: {field: CREATED_AT, direction: ASC}) {
      pageInfo { hasNextPage endCursor }
      nodes {
        number title body state merged createdAt updatedAt closedAt mergedAt author { login }
        headRefName baseRefName
        comments(first: 100) { totalCount nodes { body createdAt author { login } } }
        reviews(first: 50) { totalCount nodes { body createdAt author { login } } }
        reviewThreads(first: 50) {
          totalCount
          nodes { path comments(first: 50) { totalCount nodes { body createdAt author { login } } } }
        }
      }
    }
  }
}
"""


# Sincronização (SPEC-015): só as issues atualizadas desde a marca e os PRs do mais recente ao
# mais antigo, que a coleta lê até a primeira página mais velha que a marca.
DISCUSSOES_ISSUES_DESDE = DISCUSSOES_ISSUES.replace(
    "$cursor: String)", "$cursor: String, $since: DateTime!)", 1
).replace("after: $cursor, orderBy", "after: $cursor, filterBy: {since: $since}, orderBy", 1)
DISCUSSOES_PRS_RECENTES = DISCUSSOES_PRS.replace(
    "orderBy: {field: CREATED_AT, direction: ASC}", "orderBy: {field: UPDATED_AT, direction: DESC}", 1
)


class ErroGitHub(RuntimeError):
    pass


class _ClienteGraphQL:
    def __init__(self, token: str, url: str = URL_GRAPHQL, timeout: float = 60):
        self._token = token
        self._url = url
        self._timeout = timeout

    def __repr__(self) -> str:
        return f"{type(self).__name__}(url={self._url!r})"

    def _paginar(self, consulta: str, variaveis: dict[str, Any], caminho: tuple[str, str]):
        cursor = None
        while True:
            dados = self._consultar(consulta, variaveis | {"cursor": cursor}, caminho[1])
            conexao = (dados.get(caminho[0]) or {}).get(caminho[1])
            if conexao is None:
                raise ErroGitHub(f"GitHub não devolveu {caminho[0]} em {caminho[1]}")
            yield from conexao["nodes"]
            if not conexao["pageInfo"]["hasNextPage"]:
                return
            cursor = conexao["pageInfo"]["endCursor"]

    def _consultar(self, consulta: str, variaveis: dict[str, Any], operacao: str) -> dict[str, Any]:
        pedido = urllib.request.Request(
            self._url,
            data=json.dumps({"query": consulta, "variables": variaveis}).encode(),
            headers={
                "Authorization": f"bearer {self._token}",
                "Content-Type": "application/json",
                "User-Agent": "rag-fabrica",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(pedido, timeout=self._timeout) as resposta:
                corpo = json.load(resposta)
        except urllib.error.HTTPError as erro:
            raise ErroGitHub(f"GitHub respondeu {erro.code} ao consultar {operacao}") from None
        except (urllib.error.URLError, TimeoutError, OSError) as erro:
            motivo = getattr(erro, "reason", erro)
            raise ErroGitHub(f"Sem conexão com o GitHub ao consultar {operacao}: {motivo}") from None
        if corpo.get("errors"):
            primeiro = corpo["errors"][0]
            mensagem = str(primeiro.get("message", "")).replace(self._token, "***")
            tipo = primeiro.get("type", "ERRO")
            raise ErroGitHub(f"GitHub recusou {operacao} ({tipo}): {mensagem}")
        return corpo["data"]


class OrganizacaoGitHub(_ClienteGraphQL):
    def listar_repositorios(self, org: str) -> list[MetadadosRepositorio]:
        return [
            MetadadosRepositorio(
                repositorio=Repositorio(org, no["name"]),
                visibilidade=VISIBILIDADE.get(no["visibility"], no["visibility"].lower()),
                linguagem=(no["primaryLanguage"] or {}).get("name"),
            )
            for no in self._paginar(REPOSITORIOS, {"org": org}, ("organization", "repositories"))
        ]

    def contar_discussoes(self, repositorio: Repositorio, minimo: int) -> Discussoes:
        variaveis = {"owner": repositorio.owner, "nome": repositorio.nome}
        issues = sum(
            1
            for no in self._paginar(ISSUES, variaveis, ("repository", "issues"))
            if no["comments"]["totalCount"] >= minimo
        )
        prs = sum(
            1
            for no in self._paginar(PULL_REQUESTS, variaveis, ("repository", "pullRequests"))
            if _comentarios_do_pr(no) >= minimo
        )
        return Discussoes(issues=issues, prs=prs)


def _comentarios_do_pr(no: dict[str, Any]) -> int:
    revisao = sum(t["comments"]["totalCount"] for t in no["reviewThreads"]["nodes"])
    return no["comments"]["totalCount"] + revisao


class RastreadorGitHub(_ClienteGraphQL):
    """Issues e PRs na camada bruta (ADR-0009): a API uma vez, o resto do disco.

    Com o bruto em disco e com `updatedAt`, a coleta traz só o que mudou desde a
    marca e mescla pelo número (SPEC-015); sem ele, traz tudo.
    """

    def __init__(self, token: str, dir_bruto: Path, url: str = URL_GRAPHQL, timeout: float = 60):
        super().__init__(token, url, timeout)
        self._dir_bruto = dir_bruto

    def _arquivo(self, repositorio: Repositorio) -> Path:
        return self._dir_bruto / repositorio.owner / f"{repositorio.nome}.discussoes.json"

    def _coletar(self, repositorio: Repositorio, anterior: dict[str, Any] | None) -> dict[str, Any]:
        variaveis = {"owner": repositorio.owner, "nome": repositorio.nome}
        marca = _marca(anterior)
        if anterior is None or marca is None:
            return {
                "issues": list(self._paginar(DISCUSSOES_ISSUES, variaveis, ("repository", "issues"))),
                "pullRequests": list(self._paginar(DISCUSSOES_PRS, variaveis, ("repository", "pullRequests"))),
            }
        issues = self._paginar(DISCUSSOES_ISSUES_DESDE, variaveis | {"since": marca}, ("repository", "issues"))
        prs = []
        for no in self._paginar(DISCUSSOES_PRS_RECENTES, variaveis, ("repository", "pullRequests")):
            if no["updatedAt"] < marca:  # em ordem decrescente: dali em diante nada mudou
                break
            prs.append(no)
        return {
            "issues": _mesclar(anterior["issues"], list(issues)),
            "pullRequests": _mesclar(anterior["pullRequests"], prs),
        }

    def discussoes(self, repositorio: Repositorio, atualizar: bool = True) -> list[Discussao]:
        arquivo = self._arquivo(repositorio)
        if atualizar and not self._token:
            # A GraphQL não aceita chamada anônima; reler o disco não precisa do token.
            raise ErroGitHub("Defina GITHUB_TOKEN no .env para coletar issues e PRs")
        if atualizar:
            bruto = self._coletar(repositorio, _ler_bruto(arquivo))
            arquivo.parent.mkdir(parents=True, exist_ok=True)
            temporario = arquivo.with_suffix(".tmp")
            temporario.write_text(json.dumps(bruto, ensure_ascii=False), encoding="utf-8")
            os.replace(temporario, arquivo)
        elif arquivo.is_file():
            bruto = json.loads(arquivo.read_text(encoding="utf-8"))
        else:
            raise ErroGitHub(f"{repositorio.nome_completo}: issues e PRs não estão na camada bruta")
        return [_issue(no) for no in bruto["issues"]] + [_pr(no) for no in bruto["pullRequests"]]


# Um commit por autor basta para achar o login: a consulta pede vários SHAs de
# uma vez, com aliases, e o e-mail nunca sai do adaptador git (RNF04).
LOTE_IDENTIDADES = 50
_SHA = re.compile(r"[0-9a-f]{4,40}")


class IdentidadesGitHub(_ClienteGraphQL):
    """Login do autor de cada commit, na camada bruta como `{sha: login}` (ADR-0009)."""

    def __init__(self, token: str, dir_bruto: Path, url: str = URL_GRAPHQL, timeout: float = 60):
        super().__init__(token, url, timeout)
        self._dir_bruto = dir_bruto

    def _arquivo(self, repositorio: Repositorio) -> Path:
        return self._dir_bruto / repositorio.owner / f"{repositorio.nome}.autores.json"

    def logins(
        self, repositorio: Repositorio, shas: Sequence[str], atualizar: bool = True
    ) -> dict[str, str | None]:
        arquivo = self._arquivo(repositorio)
        bruto: dict[str, str | None] = (
            json.loads(arquivo.read_text(encoding="utf-8")) if arquivo.is_file() else {}
        )
        if atualizar:
            if not self._token:
                raise ErroGitHub("Defina GITHUB_TOKEN no .env para achar os autores dos commits")
            if invalidos := [sha for sha in shas if not _SHA.fullmatch(sha)]:
                raise ValueError(f"SHA inválido: {invalidos[0]!r}")
            for inicio in range(0, len(shas), LOTE_IDENTIDADES):
                bruto |= self._consultar_lote(repositorio, shas[inicio : inicio + LOTE_IDENTIDADES])
            arquivo.parent.mkdir(parents=True, exist_ok=True)
            temporario = arquivo.with_suffix(".tmp")
            temporario.write_text(json.dumps(bruto, ensure_ascii=False), encoding="utf-8")
            os.replace(temporario, arquivo)
        return {sha: bruto.get(sha) for sha in shas}

    def _consultar_lote(self, repositorio: Repositorio, shas: Sequence[str]) -> dict[str, str | None]:
        campos = "\n".join(
            f'c{n}: object(oid: "{sha}") {{ ... on Commit {{ author {{ user {{ login }} }} }} }}'
            for n, sha in enumerate(shas)
        )
        consulta = (
            "query autores($owner: String!, $nome: String!) {\n"
            f"  repository(owner: $owner, name: $nome) {{\n{campos}\n  }}\n}}"
        )
        variaveis = {"owner": repositorio.owner, "nome": repositorio.nome}
        dados = self._consultar(consulta, variaveis, "autores").get("repository") or {}
        return {
            sha: ((((dados.get(f"c{n}") or {}).get("author") or {}).get("user")) or {}).get("login")
            for n, sha in enumerate(shas)
        }


def _ler_bruto(arquivo: Path) -> dict[str, Any] | None:
    try:
        bruto = json.loads(arquivo.read_text(encoding="utf-8"))
        return bruto if isinstance(bruto.get("issues"), list) and isinstance(bruto.get("pullRequests"), list) else None
    except (OSError, ValueError, AttributeError):
        return None


def _marca(bruto: dict[str, Any] | None) -> str | None:
    """O maior `updatedAt` do bruto: o relógio do GitHub, não o do worker.

    Nulo se o bruto é vazio ou anterior à SPEC-015, quando falta o campo em algum nó:
    a coleta é completa uma vez.
    """
    if bruto is None:
        return None
    nos = bruto["issues"] + bruto["pullRequests"]
    if not nos or any("updatedAt" not in no for no in nos):
        return None
    return max(no["updatedAt"] for no in nos)


def _mesclar(antigos: list[dict[str, Any]], novos: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """O nó novo troca o antigo de mesmo número; os demais ficam, em ordem de número."""
    por_numero = {no["number"]: no for no in antigos} | {no["number"]: no for no in novos}
    return [por_numero[n] for n in sorted(por_numero)]


def _data(texto: str) -> datetime:
    return datetime.fromisoformat(texto)


def _login(no: dict[str, Any]) -> str | None:
    """Login de quem escreveu; nulo se a conta foi apagada ou o bruto é anterior à SPEC-008."""
    return (no.get("author") or {}).get("login")


def _completa(*conexoes: dict[str, Any]) -> bool:
    return all(c["totalCount"] <= len(c["nodes"]) for c in conexoes)


def _comentarios(conexao: dict[str, Any], caminho: str | None = None) -> list[Comentario]:
    """Comentários com texto; uma revisão só de aprovação não tem o que dizer."""
    return [
        Comentario(no["body"], _data(no["createdAt"]), caminho, _login(no))
        for no in conexao["nodes"]
        if (no.get("body") or "").strip()
    ]


def _data_opcional(no: dict[str, Any], campo: str) -> datetime | None:
    """Nula se a discussão segue aberta ou o bruto é anterior à SPEC-025."""
    valor = no.get(campo)
    return _data(valor) if valor else None


def _issue(no: dict[str, Any]) -> Discussao:
    return Discussao(
        tipo=TipoFonte.ISSUE,
        numero=no["number"],
        titulo=no["title"],
        corpo=no.get("body") or "",
        estado=no["state"].lower(),
        criada_em=_data(no["createdAt"]),
        comentarios=_comentarios(no["comments"]),
        completa=_completa(no["comments"]),
        autor=_login(no),
        fechada_em=_data_opcional(no, "closedAt"),
    )


def _pr(no: dict[str, Any]) -> Discussao:
    threads = no["reviewThreads"]
    comentarios = _comentarios(no["comments"]) + _comentarios(no["reviews"])
    for thread in threads["nodes"]:
        comentarios += _comentarios(thread["comments"], thread["path"])
    return Discussao(
        tipo=TipoFonte.PR,
        numero=no["number"],
        titulo=no["title"],
        corpo=no.get("body") or "",
        estado="merged" if no.get("merged") else no["state"].lower(),
        criada_em=_data(no["createdAt"]),
        comentarios=sorted(comentarios, key=lambda c: c.criado_em),
        completa=_completa(
            no["comments"], no["reviews"], threads, *(t["comments"] for t in threads["nodes"])
        ),
        autor=_login(no),
        fechada_em=_data_opcional(no, "closedAt"),
        integrada_em=_data_opcional(no, "mergedAt"),
        # O bruto anterior à SPEC-043 não tem os ramos: o PR fica sem ramo.
        ramos=tuple(dict.fromkeys(r for r in (no.get("headRefName"), no.get("baseRefName")) if r)),
    )
