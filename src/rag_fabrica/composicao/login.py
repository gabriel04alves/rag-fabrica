"""Login: o admin local, a conferência das credenciais e a seção `[auth]` do `st.login` (SPEC-014, RNF05)."""

from typing import Any
from urllib.parse import urlparse

from rag_fabrica.composicao.settings import Configuracao, ConfiguracaoInvalida, ModoLogin
from rag_fabrica.dominio import Papel, Usuario

# Descoberta OIDC do Google, para o `st.login` (ADR-0002).
GOOGLE_OIDC = "https://accounts.google.com/.well-known/openid-configuration"

# O id do admin local, no modo sem login; é o mesmo de antes da SPEC-014, o que
# mantém as conversas já gravadas.
ID_LOCAL = "admin-local"

# O cookie do login é assinado com este segredo; curto demais, é adivinhável.
TAMANHO_MINIMO_COOKIE = 32


def usuario_local() -> Usuario:
    """O admin local do modo sem login (`RAG_LOGIN=local`)."""
    return Usuario(ID_LOCAL, Papel.ADMIN)


def validar_login(config: Configuracao) -> None:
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
    validar_login(config)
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
