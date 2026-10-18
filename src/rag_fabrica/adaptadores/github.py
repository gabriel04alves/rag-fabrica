"""Metadados da organização pela GraphQL do GitHub (ADR-0011).

Usa só a biblioteca padrão (`urllib`). O token entra no cabeçalho e não sai
daqui: as mensagens de erro levam o status e a operação, nunca o corpo da
resposta nem os cabeçalhos, para que nada vaze para `jobs` ou para a tela (RNF05).
"""

import json
import urllib.error
import urllib.request
from typing import Any

from rag_fabrica.dominio import Discussoes, MetadadosRepositorio, Repositorio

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


class ErroGitHub(RuntimeError):
    pass


class OrganizacaoGitHub:
    def __init__(self, token: str, url: str = URL_GRAPHQL, timeout: float = 60):
        self._token = token
        self._url = url
        self._timeout = timeout

    def __repr__(self) -> str:
        return f"OrganizacaoGitHub(url={self._url!r})"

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


def _comentarios_do_pr(no: dict[str, Any]) -> int:
    revisao = sum(t["comments"]["totalCount"] for t in no["reviewThreads"]["nodes"])
    return no["comments"]["totalCount"] + revisao
