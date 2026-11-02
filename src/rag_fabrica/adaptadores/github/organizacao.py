"""Inventário e contagem de discussões da organização no GitHub."""

from rag_fabrica.dominio import Discussoes, MetadadosRepositorio, Repositorio
from .client import ClienteGraphQL
from .queries import REPOSITORIOS, ISSUES, PULL_REQUESTS
from .mappers import comentarios_do_pr


VISIBILIDADE = {"PUBLIC": "publico", "PRIVATE": "privado", "INTERNAL": "interno"}



class OrganizacaoGitHub(ClienteGraphQL):
    def listar_repositorios(self, org: str) -> list[MetadadosRepositorio]:
        return [
            MetadadosRepositorio(
                repositorio=Repositorio(org, no["name"]),
                visibilidade=VISIBILIDADE.get(no["visibility"], no["visibility"].lower()),
                linguagem=(no["primaryLanguage"] or {}).get("name"),
            )
            for no in self.paginar(REPOSITORIOS, {"org": org}, ("organization", "repositories"))
        ]

    def contar_discussoes(self, repositorio: Repositorio, minimo: int) -> Discussoes:
        variaveis = {"owner": repositorio.owner, "nome": repositorio.nome}
        issues = sum(
            1
            for no in self.paginar(ISSUES, variaveis, ("repository", "issues"))
            if no["comments"]["totalCount"] >= minimo
        )
        prs = sum(
            1
            for no in self.paginar(PULL_REQUESTS, variaveis, ("repository", "pullRequests"))
            if comentarios_do_pr(no) >= minimo
        )
        return Discussoes(issues=issues, prs=prs)
