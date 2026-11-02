"""Login dos autores de commits por SHA e persistência na camada bruta (RNF04)."""

import json
import os
import re
from collections.abc import Sequence
from pathlib import Path
from rag_fabrica.dominio import Repositorio
from .client import ClienteGraphQL, ErroGitHub, URL_GRAPHQL


LOTE_IDENTIDADES = 50

_SHA = re.compile(r"[0-9a-f]{4,40}")



class IdentidadesGitHub(ClienteGraphQL):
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
        dados = self.consultar(consulta, variaveis, "autores").get("repository") or {}
        return {
            sha: ((((dados.get(f"c{n}") or {}).get("author") or {}).get("user")) or {}).get("login")
            for n, sha in enumerate(shas)
        }
