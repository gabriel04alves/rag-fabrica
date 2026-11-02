"""Coleta incremental de issues e PRs na camada bruta (ADR-0009, SPEC-015)."""

import json
import os
from pathlib import Path
from typing import Any
from rag_fabrica.dominio import Discussao, Repositorio
from .client import ClienteGraphQL, ErroGitHub, URL_GRAPHQL
from .queries import (
    DISCUSSOES_ISSUES,
    DISCUSSOES_PRS,
    DISCUSSOES_ISSUES_DESDE,
    DISCUSSOES_PRS_RECENTES,
)
from .mappers import issue, pr


class RastreadorGitHub(ClienteGraphQL):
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
                "issues": list(self.paginar(DISCUSSOES_ISSUES, variaveis, ("repository", "issues"))),
                "pullRequests": list(self.paginar(DISCUSSOES_PRS, variaveis, ("repository", "pullRequests"))),
            }
        issues = self.paginar(DISCUSSOES_ISSUES_DESDE, variaveis | {"since": marca}, ("repository", "issues"))
        prs = []
        for no in self.paginar(DISCUSSOES_PRS_RECENTES, variaveis, ("repository", "pullRequests")):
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
        return [issue(no) for no in bruto["issues"]] + [pr(no) for no in bruto["pullRequests"]]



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
