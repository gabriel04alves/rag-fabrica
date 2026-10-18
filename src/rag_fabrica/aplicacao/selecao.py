"""Escolhe os arquivos que viram ativos e dá a classe de cada um (RF15).

O filtro de segredos por padrão de credencial é da SPEC-003; aqui só se
descartam arquivos `.env`, por higiene.
"""

from pathlib import PurePosixPath

from rag_fabrica.dominio import ClasseAtivo

TAMANHO_MAXIMO = 200 * 1024  # bytes

DIRETORIOS_IGNORADOS = {
    ".git",
    "node_modules",
    "venv",
    ".venv",
    "env",
    "__pycache__",
    "build",
    "dist",
    ".next",
    ".nuxt",
    "vendor",
    "coverage",
    "migrations",
}

ARQUIVOS_IGNORADOS = {
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "poetry.lock",
    "uv.lock",
    "Pipfile.lock",
    "composer.lock",
    "Cargo.lock",
    "Gemfile.lock",
}

SUFIXOS_IGNORADOS = (".min.js", ".min.css", ".map")

SUFIXOS_DOCUMENTACAO = {".md", ".mdx", ".rst", ".txt", ".adoc"}

SUFIXOS_CODIGO = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte", ".astro",
    ".java", ".kt", ".go", ".rb", ".php", ".cs", ".c", ".h", ".cpp", ".rs",
    ".swift", ".dart", ".sql", ".sh", ".html", ".css", ".scss",
    ".yml", ".yaml", ".toml", ".json", ".ini", ".cfg",
}

NOMES_CODIGO = {"Dockerfile", "Makefile", "Procfile"}


def classificar(caminho: str, conteudo: str) -> ClasseAtivo | None:
    """Classe do arquivo, ou `None` se ele não deve ser ingerido."""
    path = PurePosixPath(caminho)
    if _e_ruido(path) or _conteudo_invalido(conteudo):
        return None
    if path.suffix.lower() in SUFIXOS_DOCUMENTACAO:
        return ClasseAtivo.DOCUMENTACAO
    if path.suffix.lower() in SUFIXOS_CODIGO or path.name in NOMES_CODIGO:
        return ClasseAtivo.CODIGO
    return None


def _e_ruido(path: PurePosixPath) -> bool:
    return (
        any(parte in DIRETORIOS_IGNORADOS for parte in path.parts[:-1])
        or path.name in ARQUIVOS_IGNORADOS
        or path.name.endswith(SUFIXOS_IGNORADOS)
        or path.name.startswith(".env")
    )


def _conteudo_invalido(conteudo: str) -> bool:
    return (
        not conteudo.strip()
        or "\x00" in conteudo
        or len(conteudo.encode("utf-8")) > TAMANHO_MAXIMO
    )
