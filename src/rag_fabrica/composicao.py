"""Composição: lê o .env e liga cada adaptador à sua porta (RNF05).

É o único módulo que lê configuração. Os segredos saem daqui só para dentro
dos adaptadores, nunca para a interface, o log ou o banco.
"""

import os
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

from dotenv import dotenv_values

from rag_fabrica.adaptadores import github
from rag_fabrica.adaptadores.chroma import IndiceChroma
from rag_fabrica.adaptadores.documentos import ArmazemEmDisco, ExtratorDocumentos
from rag_fabrica.adaptadores.gemini import EmbedderGemini, GeradorGemini, cliente_gemini
from rag_fabrica.adaptadores.git import ColetorGit
from rag_fabrica.adaptadores.sistema.memoria import memoria_do_processo_mb
from rag_fabrica.adaptadores.embedder_local import EmbedderEmbeddingGemma, EmbedderHarrier
from rag_fabrica.adaptadores.provedores import ProvedoresConfigurados
from rag_fabrica.adaptadores.openai_compativel import URL_GROQ, URL_OLLAMA, GeradorOpenAICompativel
from rag_fabrica.adaptadores.sistema.pseudonimo import PseudonimizadorHmac
from rag_fabrica.adaptadores.sistema.relogio import RelogioSistema
from rag_fabrica.adaptadores.sqlite import (
    AgendaSqlite,
    CatalogoSqlite,
    ConversasSqlite,
    FeedbacksSqlite,
    DocumentosSqlite,
    FilaSqlite,
    PerfisSqlite,
    UsuariosSqlite,
)
from rag_fabrica.aplicacao.gestao.catalogo import ListarRepositorios
from rag_fabrica.aplicacao.chat.conversas import AbrirConversa, IniciarConversa, ListarConversas, Perguntar
from rag_fabrica.aplicacao.chat.feedback import AvaliarResposta, FeedbackDaConversa
from rag_fabrica.aplicacao.gestao.documentos import (
    AbrirDocumento,
    BaixarOriginal,
    DesvincularDocumento,
    EditarDescricao,
    EnviarDocumento,
    EnviarVersao,
    ListarDocumentos,
    ReindexarDocumento,
    SolicitarRemocaoDocumento,
    VincularDocumento,
)
from rag_fabrica.aplicacao.ingestao.execucao import ExecutarProximoJob
from rag_fabrica.aplicacao.ingestao.indexacao_documentos import IndexarDocumento, RemoverDocumento
from rag_fabrica.aplicacao.ingestao.ingerir import Ingerir
from rag_fabrica.aplicacao.gestao.inventario import (
    ExportarInventarioCsv,
    ExportarRamosCsv,
    ListarInventario,
)
from rag_fabrica.aplicacao.gestao.jobs import ListarJobs, PainelDaIngestao, SolicitarIngestao, SolicitarInventario
from rag_fabrica.aplicacao.ingestao.levantamento import LevantarInventario
from rag_fabrica.aplicacao.gestao.painel import PainelDeUso
from rag_fabrica.aplicacao.ingestao.reindexacao import ReindexarTudo
from rag_fabrica.aplicacao.ingestao.selecao import TAMANHO_MAXIMO
from rag_fabrica.aplicacao.gestao.sincronizacao import (
    AgendarSincronizacao,
    ConfigurarAgenda,
    SincronizarAgora,
    UltimasSincronizacoes,
    VerAgenda,
)
from rag_fabrica.aplicacao.perfil.modelos import DefinirModelos, MapaDeModelos, SemearModelos
from rag_fabrica.aplicacao.perfil.parametros import (
    ConfiguracaoResposta,
    CriarVersaoPerfil,
    DefinirConfiguracao,
    SemearPerfil,
    parametros_iniciais,
)
from rag_fabrica.aplicacao.gestao.projetos import (
    AssociarRepositorios,
    CriarProjeto,
    DefinirAcessoProjeto,
    EscopoDoProjeto,
    ListarProjetos,
    RemoverProjeto,
    RenomearProjeto,
)
from rag_fabrica.aplicacao.ingestao.remocao import RemoverRepositorio
from rag_fabrica.aplicacao.gestao.repositorios import (
    EstadoDosRepositorios,
    PausarRepositorio,
    SolicitarReindexacao,
    SolicitarRemocao,
    SolicitarSincronizacao,
)
from rag_fabrica.aplicacao.resposta.responder import Responder
from rag_fabrica.aplicacao.contas.usuarios import (
    Entrar,
    ListarUsuarios,
    RegistrarConsentimento,
    SalvarUsuario,
    SemearAdmins,
)
from rag_fabrica.dominio import Papel, ProvedorGeracao, Usuario
from rag_fabrica.dominio.resposta.agentes import ESFORCO_POR_PAPEL, Esforco, ModoResposta, PapelAgente
from rag_fabrica.portas import Embedder, Gerador

CHAVES = (
    "GEMINI_API_KEY",
    "GEMINI_MODELO_GERADOR",
    "GITHUB_TOKEN",
    "GITHUB_ORG",
    "RAG_DIR_DADOS",
    "RAG_SAL_PSEUDONIMO",
    "RAG_LOGIN",
    "GOOGLE_CLIENT_ID",
    "GOOGLE_CLIENT_SECRET",
    "RAG_COOKIE_SECRET",
    "RAG_URL_PUBLICA",
    "RAG_ADMINS",
    "RAG_EMBEDDER",
    "RAG_INGESTOES_SIMULTANEAS",
    "RAG_FILA_MAXIMA",
    "RAG_WORKER_MEMORIA_MAX_MB",
    "RAG_EMBEDDER_THREADS",
    "MODO_MULTIAGENTE",
    "RAG_MODELO_LEVE",
    "RAG_MODELO_MEDIO",
    "RAG_MODELO_FORTE",
    "RAG_MODELO_REESCRITA",
    "RAG_MODELO_ORQUESTRADOR",
    "RAG_MODELO_CODIGO",
    "RAG_MODELO_DOCUMENTACAO",
    "RAG_MODELO_PORQUE",
    "RAG_MODELO_AUTORIA",
    "RAG_MODELO_COMPOSITOR",
    "RAG_MODELO_VERIFICADOR",
    "RAG_MODELO_REVALIDACAO",
    "GROQ_API_KEY",
    "OLLAMA_URL",
)

# O modelo de cada nível de esforço do modo multiagente, como `provedor:modelo` (ADR-0025).
VARIAVEIS_ESFORCO = {
    Esforco.LEVE: "RAG_MODELO_LEVE",
    Esforco.MEDIO: "RAG_MODELO_MEDIO",
    Esforco.FORTE: "RAG_MODELO_FORTE",
}

# A cadeia de cada papel, acima da do nível (SPEC-042, ADR-0028).
VARIAVEIS_PAPEL = {papel: f"RAG_MODELO_{papel.name}" for papel in ESFORCO_POR_PAPEL}


# O dia do painel de uso é o de Araquari; o banco grava em UTC (SPEC-013).
FUSO = ZoneInfo("America/Sao_Paulo")


# Descoberta OIDC do Google, para o `st.login` (ADR-0002).
GOOGLE_OIDC = "https://accounts.google.com/.well-known/openid-configuration"

# O id do admin local, no modo sem login; é o mesmo de antes da SPEC-014, o que
# mantém as conversas já gravadas.
ID_LOCAL = "admin-local"

# O cookie do login é assinado com este segredo; curto demais, é adivinhável.
TAMANHO_MINIMO_COOKIE = 32


# Os embedders locais (ADR-0023): id no Hugging Face, revisão dos pesos fixada
# num commit e dimensão. Trocar a revisão é trocar de modelo, e o índice tem
# de ser refeito (`rag-worker reindexar`).
MODELOS_LOCAIS = {
    EmbedderEmbeddingGemma: ("google/embeddinggemma-2", "914f7f89142e33e77833254d9c9b90c3cef7303b", 768),
    EmbedderHarrier: ("microsoft/harrier-oss-v1-0.6b", "f9b9dc8d367d443f2479d27aa5d8d2850c0774ee", 1024),
}


class ConfiguracaoInvalida(Exception):
    pass


class TipoEmbedder(StrEnum):
    EMBEDDINGGEMMA = "embeddinggemma"  # padrão, local em CPU (ADR-0023)
    HARRIER = "harrier"  # alternativa local
    GEMINI = "gemini"  # o índice antigo, guardado para a SPEC-033


class Provedor(StrEnum):
    """Provedores de geração; os compatíveis com a OpenAI entram pelo mesmo adaptador."""

    GEMINI = "gemini"
    GROQ = "groq"
    OLLAMA = "ollama"


class ModoLogin(StrEnum):
    GOOGLE = "google"
    LOCAL = "local"  # sem login: todo acesso é o admin local, só nesta máquina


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
    modo_login: ModoLogin = ModoLogin.GOOGLE
    google_client_id: str | None = None
    google_client_secret: str | None = field(default=None, repr=False)
    cookie_secret: str | None = field(default=None, repr=False)
    url_publica: str | None = None
    admins: tuple[str, ...] = ()
    embedder: TipoEmbedder = TipoEmbedder.EMBEDDINGGEMMA
    modo_multiagente: bool = True  # ligado por padrão na branch do spin-off (SPEC-039)
    # A cadeia `provedor:modelo` de cada papel, já resolvida (papel acima do nível);
    # o papel ausente usa o modelo do perfil, na Gemini. Só semeia a primeira versão
    # do perfil com mapa; depois, o mapa é o do perfil, trocado pelo admin (SPEC-026).
    modelos: dict[PapelAgente, tuple[str, ...]] = field(default_factory=dict)
    groq_api_key: str | None = field(default=None, repr=False)
    ollama_url: str = URL_OLLAMA
    # Travas da ingestão (SPEC-049): quantos jobs executam ao mesmo tempo, quantos cabem na
    # fila e o teto de RAM do worker, acima do qual o job para com erro em vez de ser morto.
    ingestoes_simultaneas: int = 1
    fila_maxima: int = 60
    worker_memoria_max_mb: int | None = None
    # Threads do PyTorch no embedder local; sem valor, o padrão dele (um por núcleo) (SPEC-049).
    embedder_threads: int | None = None


@dataclass(frozen=True)
class ServicosApp:
    """O que a interface pode chamar: só casos de uso (RNF01)."""

    responder: Responder
    listar_repositorios: ListarRepositorios
    org: str | None
    listar_projetos: ListarProjetos
    escopo_do_projeto: EscopoDoProjeto
    criar_projeto: CriarProjeto
    renomear_projeto: RenomearProjeto
    definir_acesso_projeto: DefinirAcessoProjeto
    remover_projeto: RemoverProjeto
    associar_repositorios: AssociarRepositorios
    listar_inventario: ListarInventario
    exportar_inventario_csv: ExportarInventarioCsv
    exportar_ramos_csv: ExportarRamosCsv
    solicitar_inventario: SolicitarInventario
    solicitar_ingestao: SolicitarIngestao
    listar_jobs: ListarJobs
    painel_da_ingestao: PainelDaIngestao
    estado_dos_repositorios: EstadoDosRepositorios
    solicitar_sincronizacao: SolicitarSincronizacao
    ver_agenda: VerAgenda
    configurar_agenda: ConfigurarAgenda
    sincronizar_agora: SincronizarAgora
    ultimas_sincronizacoes: UltimasSincronizacoes
    solicitar_reindexacao: SolicitarReindexacao
    solicitar_remocao: SolicitarRemocao
    pausar_repositorio: PausarRepositorio
    criar_versao_perfil: CriarVersaoPerfil
    mapa_de_modelos: MapaDeModelos
    definir_modelos: DefinirModelos
    configuracao_da_resposta: ConfiguracaoResposta
    definir_configuracao: DefinirConfiguracao
    iniciar_conversa: IniciarConversa
    listar_conversas: ListarConversas
    abrir_conversa: AbrirConversa
    perguntar: Perguntar
    avaliar_resposta: AvaliarResposta
    feedback_da_conversa: FeedbackDaConversa
    painel_de_uso: PainelDeUso
    modo_login: ModoLogin
    entrar: Entrar
    registrar_consentimento: RegistrarConsentimento
    listar_usuarios: ListarUsuarios
    salvar_usuario: SalvarUsuario
    enviar_documento: EnviarDocumento
    vincular_documento: VincularDocumento
    desvincular_documento: DesvincularDocumento
    listar_documentos: ListarDocumentos
    reindexar_documento: ReindexarDocumento
    abrir_documento: AbrirDocumento
    baixar_original: BaixarOriginal
    editar_descricao: EditarDescricao
    enviar_versao: EnviarVersao
    solicitar_remocao_documento: SolicitarRemocaoDocumento


@dataclass(frozen=True)
class ServicosWorker:
    ingerir: Ingerir
    executar: ExecutarProximoJob
    reindexar: ReindexarTudo
    agendar: AgendarSincronizacao | None = None  # o `executar` do worker o chama a cada volta (SPEC-015)


def usuario_local() -> Usuario:
    """O admin local do modo sem login (`RAG_LOGIN=local`)."""
    return Usuario(ID_LOCAL, Papel.ADMIN)


def carregar_configuracao(caminho_env: Path = Path(".env")) -> Configuracao:
    """Lê o `.env`; variáveis do processo (Docker Compose) têm precedência."""
    valores = {k: v for k, v in dotenv_values(caminho_env).items() if v}
    valores |= {k: os.environ[k] for k in CHAVES if os.environ.get(k)}
    if "GEMINI_API_KEY" not in valores:
        raise ConfiguracaoInvalida("Defina GEMINI_API_KEY no .env (veja o .env.example)")
    try:
        modo_login = ModoLogin(valores.get("RAG_LOGIN", ModoLogin.GOOGLE).strip().lower())
    except ValueError:
        raise ConfiguracaoInvalida("RAG_LOGIN aceita google ou local (veja o .env.example)") from None
    try:
        embedder = TipoEmbedder(valores.get("RAG_EMBEDDER", TipoEmbedder.EMBEDDINGGEMMA).strip().lower())
    except ValueError:
        opcoes = ", ".join(t.value for t in TipoEmbedder)
        raise ConfiguracaoInvalida(f"RAG_EMBEDDER aceita {opcoes} (veja o .env.example)") from None
    modo = valores.get("MODO_MULTIAGENTE", "on").strip().lower()
    if modo not in ("on", "off"):
        raise ConfiguracaoInvalida("MODO_MULTIAGENTE aceita on ou off (veja o .env.example)")
    cadeias = {
        variavel: _cadeia(valores, variavel)
        for variavel in (*VARIAVEIS_ESFORCO.values(), *VARIAVEIS_PAPEL.values())
    }
    com_groq = [v for v, c in cadeias.items() if any(m.startswith(f"{Provedor.GROQ}:") for m in c)]
    if com_groq and "GROQ_API_KEY" not in valores:
        raise ConfiguracaoInvalida(
            f"Defina GROQ_API_KEY no .env para usar a Groq em {', '.join(com_groq)} (veja o .env.example)"
        )
    modelos = {
        papel: cadeia
        for papel, esforco in ESFORCO_POR_PAPEL.items()
        if (cadeia := cadeias[VARIAVEIS_PAPEL[papel]] or cadeias[VARIAVEIS_ESFORCO[esforco]])
    }
    return Configuracao(
        gemini_api_key=valores["GEMINI_API_KEY"],
        modelo_gerador=valores.get("GEMINI_MODELO_GERADOR"),
        github_token=valores.get("GITHUB_TOKEN"),
        dir_dados=Path(valores.get("RAG_DIR_DADOS", "dados")),
        github_org=valores.get("GITHUB_ORG"),
        sal_pseudonimo=valores.get("RAG_SAL_PSEUDONIMO"),
        modo_login=modo_login,
        google_client_id=valores.get("GOOGLE_CLIENT_ID"),
        google_client_secret=valores.get("GOOGLE_CLIENT_SECRET"),
        cookie_secret=valores.get("RAG_COOKIE_SECRET"),
        url_publica=valores.get("RAG_URL_PUBLICA"),
        admins=tuple(e.strip() for e in valores.get("RAG_ADMINS", "").split(",") if e.strip()),
        embedder=embedder,
        modo_multiagente=modo == "on",
        modelos=modelos,
        groq_api_key=valores.get("GROQ_API_KEY"),
        ollama_url=valores.get("OLLAMA_URL", URL_OLLAMA),
        ingestoes_simultaneas=_inteiro_positivo(valores, "RAG_INGESTOES_SIMULTANEAS", 1),
        fila_maxima=_inteiro_positivo(valores, "RAG_FILA_MAXIMA", 60),
        worker_memoria_max_mb=_inteiro_positivo(valores, "RAG_WORKER_MEMORIA_MAX_MB", None),
        embedder_threads=_inteiro_positivo(valores, "RAG_EMBEDDER_THREADS", None),
    )


def _inteiro_positivo(valores: dict[str, str], variavel: str, padrao: int | None) -> int | None:
    """Inteiro maior que zero; a mensagem diz a variável, nunca o valor (RNF05)."""
    bruto = valores.get(variavel, "").strip()
    if not bruto:
        return padrao
    if not bruto.isdecimal() or int(bruto) < 1:
        raise ConfiguracaoInvalida(f"{variavel} precisa ser um inteiro maior que zero (veja o .env.example)")
    return int(bruto)


def _cadeia(valores: dict[str, str], variavel: str) -> tuple[str, ...]:
    """A cadeia `provedor:modelo[,...]` validada; a mensagem diz a variável, nunca o valor (RNF05)."""
    valor = valores.get(variavel, "").strip()
    if not valor:
        return ()
    cadeia = []
    for item in valor.split(","):
        provedor, _, modelo = item.strip().partition(":")
        if provedor.strip().lower() not in {p.value for p in Provedor} or not modelo.strip():
            opcoes = ", ".join(f"{p.value}:<modelo>" for p in Provedor)
            raise ConfiguracaoInvalida(
                f"{variavel} aceita {opcoes}, separados por vírgula na ordem de tentativa (veja o .env.example)"
            )
        cadeia.append(f"{provedor.strip().lower()}:{modelo.strip()}")
    return tuple(cadeia)


def _provedores(config: Configuracao, gemini: Gerador) -> ProvedoresConfigurados:
    """Os provedores de geração, com a chave entregue aqui e nunca exibida (ADR-0018, RNF05).

    A Gemini usa o gerador do perfil; o Ollama não tem chave e conta como configurado.
    """
    return ProvedoresConfigurados(
        [
            (ProvedorGeracao(Provedor.GEMINI.value, "GEMINI_API_KEY", True), lambda: gemini),
            (
                ProvedorGeracao(Provedor.GROQ.value, "GROQ_API_KEY", config.groq_api_key is not None),
                lambda: GeradorOpenAICompativel(URL_GROQ, config.groq_api_key, Provedor.GROQ),
            ),
            (
                ProvedorGeracao(Provedor.OLLAMA.value, None, True),
                lambda: GeradorOpenAICompativel(config.ollama_url, None, Provedor.OLLAMA),
            ),
        ]
    )


def _validar_login(config: Configuracao) -> None:
    """Confere o login com Google sem mostrar nenhum valor (RNF05)."""
    faltam = [
        nome
        for nome, valor in (
            ("GOOGLE_CLIENT_ID", config.google_client_id),
            ("GOOGLE_CLIENT_SECRET", config.google_client_secret),
            ("RAG_COOKIE_SECRET", config.cookie_secret),
            ("RAG_URL_PUBLICA", config.url_publica),
        )
        if not valor
    ]
    if faltam:
        raise ConfiguracaoInvalida(
            f"Defina {', '.join(faltam)} no .env para o login com Google, ou RAG_LOGIN=local "
            "para usar sem login, só nesta máquina (veja o .env.example)"
        )
    if len(config.cookie_secret or "") < TAMANHO_MINIMO_COOKIE:
        raise ConfiguracaoInvalida(
            f"RAG_COOKIE_SECRET precisa de ao menos {TAMANHO_MINIMO_COOKIE} caracteres (veja o .env.example)"
        )
    url = urlparse(config.url_publica or "")
    local = url.hostname in ("localhost", "127.0.0.1")
    if not url.hostname or (url.scheme != "https" and not (local and url.scheme == "http")):
        raise ConfiguracaoInvalida(
            "RAG_URL_PUBLICA precisa de HTTPS; só localhost aceita http (o Google exige, RNF10)"
        )


def segredos_do_login(config: Configuracao) -> dict[str, Any]:
    """A seção `[auth]` do `st.login`, entregue ao Streamlit em memória.

    Assim o segredo do OAuth não vai para um `secrets.toml` em disco e fica só
    no `.env` (RNF05). No modo local não há login nem segredo.
    """
    if config.modo_login is ModoLogin.LOCAL:
        return {}
    _validar_login(config)
    return {
        "auth": {
            "redirect_uri": f"{(config.url_publica or '').rstrip('/')}/oauth2callback",
            "cookie_secret": config.cookie_secret,
            "google": {
                "client_id": config.google_client_id,
                "client_secret": config.google_client_secret,
                "server_metadata_url": GOOGLE_OIDC,
            },
        }
    }


def _catalogo(config: Configuracao) -> CatalogoSqlite:
    return CatalogoSqlite(config.dir_dados / "catalogo.db")


def _fila(config: Configuracao) -> FilaSqlite:
    return FilaSqlite(
        config.dir_dados / "catalogo.db",
        max_executando=config.ingestoes_simultaneas,
        limite_ativos=config.fila_maxima,
    )


def _documentos(config: Configuracao) -> DocumentosSqlite:
    return DocumentosSqlite(config.dir_dados / "catalogo.db")


def _armazem(config: Configuracao) -> ArmazemEmDisco:
    # O original fica na camada bruta, ao lado dos clones (ADR-0009).
    return ArmazemEmDisco(config.dir_dados / "bruto")


def _embedder(config: Configuracao) -> Embedder:
    """O mesmo embedder no app e no worker: a consulta usa o modelo do índice."""
    if config.embedder is TipoEmbedder.GEMINI:
        return EmbedderGemini(cliente_gemini(config.gemini_api_key))
    classe = EmbedderHarrier if config.embedder is TipoEmbedder.HARRIER else EmbedderEmbeddingGemma
    modelo, revisao, dimensao = MODELOS_LOCAIS[classe]
    return classe(modelo, revisao, dimensao, threads=config.embedder_threads)


def montar_worker(config: Configuracao) -> ServicosWorker:
    coletor = ColetorGit(config.dir_dados / "bruto", token=config.github_token, tamanho_maximo=TAMANHO_MAXIMO)
    catalogo = _catalogo(config)
    relogio = RelogioSistema()
    indice = IndiceChroma(config.dir_dados / "chroma")
    embedder = _embedder(config)
    ingerir = Ingerir(
        coletor=coletor,
        embedder=embedder,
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
        organizacao = github.OrganizacaoGitHub(config.github_token, url=github.client.URL_GRAPHQL)
        return LevantarInventario(organizacao, coletor, coletor, catalogo, relogio)(org)

    documentos = _documentos(config)
    indexar_documento = IndexarDocumento(
        documentos, _armazem(config), ExtratorDocumentos(), embedder, indice, relogio
    )
    fila = _fila(config)
    return ServicosWorker(
        ingerir=ingerir,
        reindexar=ReindexarTudo(ingerir, indexar_documento, catalogo, documentos, embedder),
        agendar=AgendarSincronizacao(AgendaSqlite(config.dir_dados / "catalogo.db"), catalogo, fila, relogio),
        executar=ExecutarProximoJob(
            fila,
            relogio,
            levantar,
            ingerir,
            catalogo,
            RemoverRepositorio(indice, catalogo),
            indexar_documento=indexar_documento,
            remover_documento=RemoverDocumento(documentos, _armazem(config), indice),
            memoria_mb=memoria_do_processo_mb,
            memoria_maxima_mb=config.worker_memoria_max_mb,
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


def _usuarios(config: Configuracao, relogio: RelogioSistema) -> UsuariosSqlite:
    """Libera os admins do `.env` e confere que o sistema tem algum admin ativo."""
    usuarios = UsuariosSqlite(config.dir_dados / "catalogo.db")
    if config.modo_login is ModoLogin.LOCAL:
        SemearAdmins(usuarios, relogio)([ID_LOCAL])
        return usuarios
    _validar_login(config)
    SemearAdmins(usuarios, relogio)(config.admins)
    if not any(u.papel is Papel.ADMIN and u.ativo for u in usuarios.listar()):
        raise ConfiguracaoInvalida("Defina RAG_ADMINS no .env com o e-mail de ao menos um admin")
    return usuarios


def montar_app(config: Configuracao) -> ServicosApp:
    if not config.sal_pseudonimo:
        raise ConfiguracaoInvalida("Defina RAG_SAL_PSEUDONIMO no .env (veja o .env.example)")
    cliente = cliente_gemini(config.gemini_api_key)
    catalogo = _catalogo(config)
    fila = _fila(config)
    agenda = AgendaSqlite(config.dir_dados / "catalogo.db")
    relogio = RelogioSistema()
    perfis = _perfis(config, relogio)
    usuarios = _usuarios(config, relogio)
    pseudonimizador = PseudonimizadorHmac(config.sal_pseudonimo)
    conversas = ConversasSqlite(config.dir_dados / "catalogo.db")
    feedbacks = FeedbacksSqlite(config.dir_dados / "catalogo.db")
    documentos = _documentos(config)
    armazem = _armazem(config)
    gemini = GeradorGemini(cliente)
    provedores = _provedores(config, gemini)
    SemearModelos(perfis, relogio)(config.modelos)
    responder = Responder(
        embedder=_embedder(config),
        indice=IndiceChroma(config.dir_dados / "chroma"),
        gerador=gemini,
        catalogo=catalogo,
        relogio=relogio,
        perfis=perfis,
        pseudonimizador=pseudonimizador,
        # A flag troca o modo sem outra mudança de código; a avaliação herda o mesmo (RF19).
        modo=ModoResposta.MULTIAGENTE if config.modo_multiagente else ModoResposta.SIMPLES,
        provedores=provedores,
    )
    return ServicosApp(
        responder=responder,
        listar_repositorios=ListarRepositorios(catalogo),
        org=config.github_org,
        listar_projetos=ListarProjetos(catalogo),
        escopo_do_projeto=EscopoDoProjeto(catalogo),
        criar_projeto=CriarProjeto(catalogo, relogio),
        renomear_projeto=RenomearProjeto(catalogo),
        definir_acesso_projeto=DefinirAcessoProjeto(catalogo, usuarios),
        remover_projeto=RemoverProjeto(catalogo),
        associar_repositorios=AssociarRepositorios(catalogo),
        listar_inventario=ListarInventario(catalogo),
        exportar_inventario_csv=ExportarInventarioCsv(catalogo),
        exportar_ramos_csv=ExportarRamosCsv(catalogo),
        solicitar_inventario=SolicitarInventario(fila, relogio, config.github_org),
        solicitar_ingestao=SolicitarIngestao(fila, relogio, catalogo),
        listar_jobs=ListarJobs(fila),
        painel_da_ingestao=PainelDaIngestao(
            fila,
            relogio,
            ingestoes_simultaneas=config.ingestoes_simultaneas,
            fila_maxima=config.fila_maxima,
            memoria_maxima_mb=config.worker_memoria_max_mb,
        ),
        estado_dos_repositorios=EstadoDosRepositorios(catalogo, fila),
        solicitar_sincronizacao=SolicitarSincronizacao(catalogo, fila, relogio),
        ver_agenda=VerAgenda(agenda),
        configurar_agenda=ConfigurarAgenda(agenda, relogio),
        sincronizar_agora=SincronizarAgora(catalogo, fila, relogio),
        ultimas_sincronizacoes=UltimasSincronizacoes(fila),
        solicitar_reindexacao=SolicitarReindexacao(catalogo, fila, relogio),
        solicitar_remocao=SolicitarRemocao(catalogo, fila, relogio),
        pausar_repositorio=PausarRepositorio(catalogo),
        criar_versao_perfil=CriarVersaoPerfil(perfis, relogio),
        mapa_de_modelos=MapaDeModelos(perfis, provedores),
        definir_modelos=DefinirModelos(perfis, provedores, relogio),
        configuracao_da_resposta=ConfiguracaoResposta(perfis, provedores),
        definir_configuracao=DefinirConfiguracao(perfis, relogio),
        iniciar_conversa=IniciarConversa(conversas, catalogo, pseudonimizador, relogio),
        listar_conversas=ListarConversas(conversas, pseudonimizador),
        abrir_conversa=AbrirConversa(conversas, catalogo, pseudonimizador),
        perguntar=Perguntar(conversas, catalogo, responder, pseudonimizador, relogio, documentos),
        avaliar_resposta=AvaliarResposta(feedbacks, pseudonimizador, relogio),
        feedback_da_conversa=FeedbackDaConversa(feedbacks, conversas, pseudonimizador),
        painel_de_uso=PainelDeUso(catalogo, relogio, FUSO),
        modo_login=config.modo_login,
        entrar=Entrar(usuarios),
        registrar_consentimento=RegistrarConsentimento(usuarios, relogio),
        listar_usuarios=ListarUsuarios(usuarios),
        salvar_usuario=SalvarUsuario(usuarios, relogio),
        enviar_documento=EnviarDocumento(documentos, armazem, fila, catalogo, relogio),
        vincular_documento=VincularDocumento(documentos, catalogo),
        desvincular_documento=DesvincularDocumento(documentos),
        listar_documentos=ListarDocumentos(documentos, fila),
        reindexar_documento=ReindexarDocumento(documentos, fila, relogio),
        abrir_documento=AbrirDocumento(documentos, armazem, catalogo),
        baixar_original=BaixarOriginal(documentos, armazem),
        editar_descricao=EditarDescricao(documentos, fila, relogio),
        enviar_versao=EnviarVersao(documentos, armazem, fila, relogio),
        solicitar_remocao_documento=SolicitarRemocaoDocumento(documentos, fila, relogio),
    )
