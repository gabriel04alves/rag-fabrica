"""Cliente GraphQL do GitHub, paginação e erros sem expor o token (RNF05)."""

import json
import urllib.error
import urllib.request
from typing import Any


URL_GRAPHQL = "https://api.github.com/graphql"



class ErroGitHub(RuntimeError):
    pass



class ClienteGraphQL:
    def __init__(self, token: str, url: str = URL_GRAPHQL, timeout: float = 60):
        self._token = token
        self._url = url
        self._timeout = timeout

    def __repr__(self) -> str:
        return f"{type(self).__name__}(url={self._url!r})"

    def paginar(self, consulta: str, variaveis: dict[str, Any], caminho: tuple[str, str]):
        cursor = None
        while True:
            dados = self.consultar(consulta, variaveis | {"cursor": cursor}, caminho[1])
            conexao = (dados.get(caminho[0]) or {}).get(caminho[1])
            if conexao is None:
                raise ErroGitHub(f"GitHub não devolveu {caminho[0]} em {caminho[1]}")
            yield from conexao["nodes"]
            if not conexao["pageInfo"]["hasNextPage"]:
                return
            cursor = conexao["pageInfo"]["endCursor"]

    def consultar(self, consulta: str, variaveis: dict[str, Any], operacao: str) -> dict[str, Any]:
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
