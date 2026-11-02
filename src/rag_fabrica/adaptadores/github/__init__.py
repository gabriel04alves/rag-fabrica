"""API dos adaptadores GitHub de inventário, discussões e autoria."""

from .client import ClienteGraphQL, ErroGitHub, URL_GRAPHQL
from .organizacao import OrganizacaoGitHub, VISIBILIDADE
from .rastreador import RastreadorGitHub
from .identidades import IdentidadesGitHub, LOTE_IDENTIDADES

from .queries import (
    REPOSITORIOS, ISSUES, PULL_REQUESTS, DISCUSSOES_ISSUES, DISCUSSOES_PRS,
    DISCUSSOES_ISSUES_DESDE, DISCUSSOES_PRS_RECENTES,
)

__all__ = ["ClienteGraphQL", "ErroGitHub", "URL_GRAPHQL", "OrganizacaoGitHub", "RastreadorGitHub", "IdentidadesGitHub", "VISIBILIDADE", "LOTE_IDENTIDADES",
    "REPOSITORIOS", "ISSUES", "PULL_REQUESTS", "DISCUSSOES_ISSUES", "DISCUSSOES_PRS",
    "DISCUSSOES_ISSUES_DESDE", "DISCUSSOES_PRS_RECENTES",
]
