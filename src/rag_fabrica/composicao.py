"""Composição: lê o .env e liga cada adaptador à sua porta (RNF05).

É o único módulo que lê configuração. Os segredos saem daqui só para dentro
dos adaptadores, nunca para a interface, o log ou o banco.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import dotenv_values

from rag_fabrica.adaptadores.chroma import IndiceChroma
from rag_fabrica.adaptadores.gemini import EmbedderGemini, GeradorGemini, cliente_gemini
from rag_fabrica.adaptadores.git import ColetorGit
from rag_fabrica.adaptadores.relogio import RelogioSistema
from rag_fabrica.adaptadores.sqlite import CatalogoSqlite
from rag_fabrica.aplicacao.catalogo import ListarRepositorios
from rag_fabrica.aplicacao.ingerir import Ingerir
from rag_fabrica.aplicacao.responder import Responder

CHAVES = ("GEMINI_API_KEY", "GEMINI_MODELO_GERADOR", "GITHUB_TOKEN", "RAG_DIR_DADOS")


class ConfiguracaoInvalida(Exception):
    pass


@dataclass(frozen=True)
class Configuracao:
    gemini_api_key: str = field(repr=False)
    # PENDENTE: modelo gerador a escolher e congelar (pendência "Gerador").
    modelo_gerador: str | None
    github_token: str | None = field(repr=False)
    dir_dados: Path


@dataclass(frozen=True)
class ServicosApp:
    """O que a interface pode chamar: só casos de uso (RNF01)."""

    responder: Responder
    listar_repositorios: ListarRepositorios


def carregar_configuracao(caminho_env: Path = Path(".env")) -> Configuracao:
    """Lê o `.env`; variáveis do processo (Docker Compose) têm precedência."""
    valores = {k: v for k, v in dotenv_values(caminho_env).items() if v}
    valores |= {k: os.environ[k] for k in CHAVES if os.environ.get(k)}
    if "GEMINI_API_KEY" not in valores:
        raise ConfiguracaoInvalida("Defina GEMINI_API_KEY no .env (veja o .env.example)")
    return Configuracao(
        gemini_api_key=valores["GEMINI_API_KEY"],
        modelo_gerador=valores.get("GEMINI_MODELO_GERADOR"),
        github_token=valores.get("GITHUB_TOKEN"),
        dir_dados=Path(valores.get("RAG_DIR_DADOS", "dados")),
    )


def _catalogo(config: Configuracao) -> CatalogoSqlite:
    return CatalogoSqlite(config.dir_dados / "catalogo.db")


def montar_worker(config: Configuracao) -> Ingerir:
    return Ingerir(
        coletor=ColetorGit(config.dir_dados / "bruto", token=config.github_token),
        embedder=EmbedderGemini(cliente_gemini(config.gemini_api_key)),
        indice=IndiceChroma(config.dir_dados / "chroma"),
        catalogo=_catalogo(config),
        relogio=RelogioSistema(),
    )


def montar_app(config: Configuracao) -> ServicosApp:
    if not config.modelo_gerador:
        raise ConfiguracaoInvalida("Defina GEMINI_MODELO_GERADOR no .env (veja o .env.example)")
    cliente = cliente_gemini(config.gemini_api_key)
    catalogo = _catalogo(config)
    return ServicosApp(
        responder=Responder(
            embedder=EmbedderGemini(cliente),
            indice=IndiceChroma(config.dir_dados / "chroma"),
            gerador=GeradorGemini(cliente, config.modelo_gerador),
            catalogo=catalogo,
            relogio=RelogioSistema(),
        ),
        listar_repositorios=ListarRepositorios(catalogo),
    )
