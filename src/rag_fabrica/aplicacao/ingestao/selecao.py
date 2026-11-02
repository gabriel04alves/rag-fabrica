"""Escolhe os arquivos que viram ativos e dá a classe de cada ativo (RF15).

A regra fica toda aqui: código é A1; README, docs e ADR são A2; issue, PR e
mensagem de commit são A3, pela origem. Os arquivos `.env` saem por higiene; o
filtro de segredos por padrão de credencial está em `segredos.py`.
"""

from pathlib import PurePosixPath

from rag_fabrica.dominio import ClasseAtivo, TipoFonte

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

DIRETORIOS_DOCS = {"docs", "doc", "documentation", "wiki"}
DIRETORIOS_ADR = {"adr", "adrs", "decisions", "decisoes"}

# Marcação e dados dentro de docs ou ADR são documentação; código executável
# ali (como o `conf.py` do Sphinx) continua código.
SUFIXOS_MARCACAO = {".html", ".yml", ".yaml", ".json", ".toml"}

CLASSE_POR_FONTE = {
    TipoFonte.CODIGO: ClasseAtivo.CODIGO,
    TipoFonte.DOC: ClasseAtivo.DOCUMENTACAO,
    TipoFonte.ISSUE: ClasseAtivo.RACIOCINIO,
    TipoFonte.PR: ClasseAtivo.RACIOCINIO,
    TipoFonte.COMMIT: ClasseAtivo.RACIOCINIO,
    TipoFonte.AUTORIA: ClasseAtivo.AUTORIA,
    TipoFonte.MAPA: ClasseAtivo.CODIGO,  # a estrutura do repositório é "onde está"
    TipoFonte.LINHA_DO_TEMPO: ClasseAtivo.RACIOCINIO,  # o histórico é a trajetória (KM B3)
}


def classificar(caminho: str, conteudo: str) -> ClasseAtivo | None:
    """Classe do arquivo, ou `None` se ele não deve ser ingerido."""
    path = PurePosixPath(caminho)
    if _e_ruido(path) or _conteudo_invalido(conteudo):
        return None
    sufixo = path.suffix.lower()
    if sufixo in SUFIXOS_DOCUMENTACAO or (sufixo in SUFIXOS_MARCACAO and _em_docs(path)):
        return ClasseAtivo.DOCUMENTACAO
    if path.suffix.lower() in SUFIXOS_CODIGO or path.name in NOMES_CODIGO:
        return ClasseAtivo.CODIGO
    return None


def classe_da_fonte(tipo: TipoFonte) -> ClasseAtivo:
    """Classe pela origem: issue, PR e commit guardam o porquê (A3)."""
    return CLASSE_POR_FONTE[tipo]


def tipo_do_arquivo(classe: ClasseAtivo) -> TipoFonte:
    return TipoFonte.DOC if classe is ClasseAtivo.DOCUMENTACAO else TipoFonte.CODIGO


def _em_docs(path: PurePosixPath) -> bool:
    diretorios = {p.lower() for p in path.parts[:-1]}
    return bool(diretorios & (DIRETORIOS_DOCS | DIRETORIOS_ADR))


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
