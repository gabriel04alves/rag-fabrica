"""Configuração: lê o `.env` e o ambiente e valida cada valor (RNF05).

É o único módulo do projeto que lê configuração. Os segredos saem daqui só para
dentro dos adaptadores, nunca para a interface, o log ou o banco.
"""

import os
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path

from dotenv import dotenv_values

from rag_fabrica.adaptadores.openai_compativel import URL_OLLAMA
from rag_fabrica.dominio.resposta.agentes import ESFORCO_POR_PAPEL, Esforco, PapelAgente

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
    "RAG_GOLDEN",
    "RAG_MODELO_JUIZ",
)

# O juiz do RAGAS (ADR-0035): o maior modelo da Groq na conta, fora do mapa da rodada; plano B na Gemini.
MODELO_JUIZ = "groq:openai/gpt-oss-120b"
PROVEDORES_JUIZ = ("groq", "gemini")

# O modelo de cada nível de esforço do modo multiagente, como `provedor:modelo` (ADR-0025).
VARIAVEIS_ESFORCO = {
    Esforco.LEVE: "RAG_MODELO_LEVE",
    Esforco.MEDIO: "RAG_MODELO_MEDIO",
    Esforco.FORTE: "RAG_MODELO_FORTE",
}

# A cadeia de cada papel, acima da do nível (SPEC-042, ADR-0028).
VARIAVEIS_PAPEL = {papel: f"RAG_MODELO_{papel.name}" for papel in ESFORCO_POR_PAPEL}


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
    # O golden da avaliação, versionado no repositório (SPEC-057).
    golden: Path = Path("avaliacao/golden.jsonl")
    modelo_juiz: str = MODELO_JUIZ  # `provedor:modelo`, fora do mapa de papéis da rodada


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
        golden=Path(valores.get("RAG_GOLDEN", "avaliacao/golden.jsonl")),
        modelo_juiz=_modelo_juiz(valores),
    )


def _modelo_juiz(valores: dict[str, str]) -> str:
    """`groq:<modelo>` ou `gemini:<modelo>`; a chave só é exigida ao montar o juiz."""
    valor = valores.get("RAG_MODELO_JUIZ", MODELO_JUIZ).strip()
    provedor, _, modelo = valor.partition(":")
    if provedor.strip().lower() not in PROVEDORES_JUIZ or not modelo.strip():
        raise ConfiguracaoInvalida("RAG_MODELO_JUIZ aceita groq:<modelo> ou gemini:<modelo> (veja o .env.example)")
    return f"{provedor.strip().lower()}:{modelo.strip()}"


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
