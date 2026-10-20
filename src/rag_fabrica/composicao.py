"""Composição: lê o .env e liga cada adaptador à sua porta (RNF05).

É o único módulo que lê configuração. Os segredos saem daqui só para dentro
dos adaptadores, nunca para a interface, o log ou o banco.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from dotenv import dotenv_values

from rag_fabrica.adaptadores import github
from rag_fabrica.adaptadores.chroma import IndiceChroma
from rag_fabrica.adaptadores.gemini import EmbedderGemini, GeradorGemini, cliente_gemini
from rag_fabrica.adaptadores.git import ColetorGit
from rag_fabrica.adaptadores.pseudonimo import PseudonimizadorHmac
from rag_fabrica.adaptadores.relogio import RelogioSistema
from rag_fabrica.adaptadores.sqlite import CatalogoSqlite, ConversasSqlite, FilaSqlite, PerfisSqlite
from rag_fabrica.aplicacao.catalogo import ListarRepositorios
from rag_fabrica.aplicacao.conversas import AbrirConversa, IniciarConversa, ListarConversas, Perguntar
from rag_fabrica.aplicacao.execucao import ExecutarProximoJob
from rag_fabrica.aplicacao.ingerir import Ingerir
from rag_fabrica.aplicacao.inventario import (
    ExportarInventarioCsv,
    ExportarRamosCsv,
    ListarInventario,
)
from rag_fabrica.aplicacao.jobs import ListarJobs, SolicitarIngestao, SolicitarInventario
from rag_fabrica.aplicacao.levantamento import LevantarInventario
from rag_fabrica.aplicacao.painel import PainelDeUso
from rag_fabrica.aplicacao.perfil import CriarVersaoPerfil, SemearPerfil, parametros_iniciais
from rag_fabrica.aplicacao.projetos import (
    AssociarRepositorios,
    CriarProjeto,
    EscopoDoProjeto,
    ListarProjetos,
    RemoverProjeto,
    RenomearProjeto,
)
from rag_fabrica.aplicacao.remocao import RemoverRepositorio
from rag_fabrica.aplicacao.repositorios import (
    EstadoDosRepositorios,
    PausarRepositorio,
    SolicitarReindexacao,
    SolicitarRemocao,
    SolicitarSincronizacao,
)
from rag_fabrica.aplicacao.responder import Responder
from rag_fabrica.dominio import Papel, Usuario

CHAVES = (
    "GEMINI_API_KEY",
    "GEMINI_MODELO_GERADOR",
    "GITHUB_TOKEN",
    "GITHUB_ORG",
    "RAG_DIR_DADOS",
    "RAG_SAL_PSEUDONIMO",
)


# O dia do painel de uso é o de Araquari; o banco grava em UTC (SPEC-013).
FUSO = ZoneInfo("America/Sao_Paulo")


class ConfiguracaoInvalida(Exception):
    pass


@dataclass(frozen=True)
class Configuracao:
    gemini_api_key: str = field(repr=False)
    # PENDENTE: modelo gerador a escolher e congelar (pendência "Gerador").
    # Só semeia a versão 1 do perfil; depois, o modelo é o do perfil (SPEC-006).
    modelo_gerador: str | None
    github_token: str | None = field(repr=False)
    dir_dados: Path
    github_org: str | None = None
    sal_pseudonimo: str | None = field(default=None, repr=False)


@dataclass(frozen=True)
class ServicosApp:
    """O que a interface pode chamar: só casos de uso (RNF01)."""

    responder: Responder
    listar_repositorios: ListarRepositorios
    usuario: Usuario
    org: str | None
    listar_projetos: ListarProjetos
    escopo_do_projeto: EscopoDoProjeto
    criar_projeto: CriarProjeto
    renomear_projeto: RenomearProjeto
    remover_projeto: RemoverProjeto
    associar_repositorios: AssociarRepositorios
    listar_inventario: ListarInventario
    exportar_inventario_csv: ExportarInventarioCsv
    exportar_ramos_csv: ExportarRamosCsv
    solicitar_inventario: SolicitarInventario
    solicitar_ingestao: SolicitarIngestao
    listar_jobs: ListarJobs
    estado_dos_repositorios: EstadoDosRepositorios
    solicitar_sincronizacao: SolicitarSincronizacao
    solicitar_reindexacao: SolicitarReindexacao
    solicitar_remocao: SolicitarRemocao
    pausar_repositorio: PausarRepositorio
    criar_versao_perfil: CriarVersaoPerfil
    iniciar_conversa: IniciarConversa
    listar_conversas: ListarConversas
    abrir_conversa: AbrirConversa
    perguntar: Perguntar
    painel_de_uso: PainelDeUso


@dataclass(frozen=True)
class ServicosWorker:
    ingerir: Ingerir
    executar: ExecutarProximoJob


def usuario_local() -> Usuario:
    """O único usuário até o login com Google (SPEC-014): o admin local."""
    return Usuario("admin-local", Papel.ADMIN)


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
        github_org=valores.get("GITHUB_ORG"),
        sal_pseudonimo=valores.get("RAG_SAL_PSEUDONIMO"),
    )


def _catalogo(config: Configuracao) -> CatalogoSqlite:
    return CatalogoSqlite(config.dir_dados / "catalogo.db")


def _fila(config: Configuracao) -> FilaSqlite:
    return FilaSqlite(config.dir_dados / "catalogo.db")


def montar_worker(config: Configuracao) -> ServicosWorker:
    coletor = ColetorGit(config.dir_dados / "bruto", token=config.github_token)
    catalogo = _catalogo(config)
    relogio = RelogioSistema()
    indice = IndiceChroma(config.dir_dados / "chroma")
    ingerir = Ingerir(
        coletor=coletor,
        embedder=EmbedderGemini(cliente_gemini(config.gemini_api_key)),
        indice=indice,
        catalogo=catalogo,
        relogio=relogio,
        historico=coletor,
        rastreador=github.RastreadorGitHub(config.github_token or "", config.dir_dados / "bruto"),
        identidades=github.IdentidadesGitHub(config.github_token or "", config.dir_dados / "bruto"),
    )

    def levantar(org: str) -> dict[str, Any]:
        # A GraphQL do GitHub não aceita chamada anônima. A falta do token vira
        # erro no job, e a ingestão de repositório público segue sem ele.
        if not config.github_token:
            raise ConfiguracaoInvalida("Defina GITHUB_TOKEN no .env para levantar o inventário")
        organizacao = github.OrganizacaoGitHub(config.github_token, url=github.URL_GRAPHQL)
        return LevantarInventario(organizacao, coletor, coletor, catalogo, relogio)(org)

    return ServicosWorker(
        ingerir=ingerir,
        executar=ExecutarProximoJob(
            _fila(config), relogio, levantar, ingerir, catalogo, RemoverRepositorio(indice, catalogo)
        ),
    )


def _perfis(config: Configuracao, relogio: RelogioSistema) -> PerfisSqlite:
    """Semeia a versão 1 do perfil com o modelo do `.env`, se ainda não há perfil."""
    perfis = PerfisSqlite(config.dir_dados / "catalogo.db")
    if perfis.ativo() is None:
        if not config.modelo_gerador:
            raise ConfiguracaoInvalida("Defina GEMINI_MODELO_GERADOR no .env (veja o .env.example)")
        SemearPerfil(perfis, relogio)(parametros_iniciais(config.modelo_gerador))
    return perfis


def montar_app(config: Configuracao) -> ServicosApp:
    if not config.sal_pseudonimo:
        raise ConfiguracaoInvalida("Defina RAG_SAL_PSEUDONIMO no .env (veja o .env.example)")
    cliente = cliente_gemini(config.gemini_api_key)
    catalogo = _catalogo(config)
    fila = _fila(config)
    relogio = RelogioSistema()
    perfis = _perfis(config, relogio)
    pseudonimizador = PseudonimizadorHmac(config.sal_pseudonimo)
    conversas = ConversasSqlite(config.dir_dados / "catalogo.db")
    responder = Responder(
        embedder=EmbedderGemini(cliente),
        indice=IndiceChroma(config.dir_dados / "chroma"),
        gerador=GeradorGemini(cliente),
        catalogo=catalogo,
        relogio=relogio,
        perfis=perfis,
        pseudonimizador=pseudonimizador,
    )
    return ServicosApp(
        responder=responder,
        listar_repositorios=ListarRepositorios(catalogo),
        usuario=usuario_local(),
        org=config.github_org,
        listar_projetos=ListarProjetos(catalogo),
        escopo_do_projeto=EscopoDoProjeto(catalogo),
        criar_projeto=CriarProjeto(catalogo, relogio),
        renomear_projeto=RenomearProjeto(catalogo),
        remover_projeto=RemoverProjeto(catalogo),
        associar_repositorios=AssociarRepositorios(catalogo),
        listar_inventario=ListarInventario(catalogo),
        exportar_inventario_csv=ExportarInventarioCsv(catalogo),
        exportar_ramos_csv=ExportarRamosCsv(catalogo),
        solicitar_inventario=SolicitarInventario(fila, relogio, config.github_org),
        solicitar_ingestao=SolicitarIngestao(fila, relogio, catalogo),
        listar_jobs=ListarJobs(fila),
        estado_dos_repositorios=EstadoDosRepositorios(catalogo, fila),
        solicitar_sincronizacao=SolicitarSincronizacao(catalogo, fila, relogio),
        solicitar_reindexacao=SolicitarReindexacao(catalogo, fila, relogio),
        solicitar_remocao=SolicitarRemocao(catalogo, fila, relogio),
        pausar_repositorio=PausarRepositorio(catalogo),
        criar_versao_perfil=CriarVersaoPerfil(perfis, relogio),
        iniciar_conversa=IniciarConversa(conversas, catalogo, pseudonimizador, relogio),
        listar_conversas=ListarConversas(conversas, pseudonimizador),
        abrir_conversa=AbrirConversa(conversas, pseudonimizador),
        perguntar=Perguntar(conversas, catalogo, responder, pseudonimizador, relogio),
        painel_de_uso=PainelDeUso(catalogo, relogio, FUSO),
    )
