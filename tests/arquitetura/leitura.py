"""Leitura estática dos módulos e resolução de nomes de imports, sem executar src."""

import ast
from pathlib import Path

PACOTE = Path(__file__).resolve().parents[2] / "src" / "rag_fabrica"


def modulos():
    """Lê todos os módulos, incluindo os inicializadores vazios."""
    for caminho in sorted(PACOTE.rglob("*.py")):
        yield caminho.relative_to(PACOTE).as_posix(), ast.parse(caminho.read_text(encoding="utf-8"))


def nome_modulo(arquivo: str) -> str:
    """Converte o caminho relativo na identidade importável do módulo."""
    partes = list(Path(arquivo).with_suffix("").parts)
    if partes[-1] == "__init__":
        partes.pop()
    return ".".join(["rag_fabrica", *partes])


def imports(arquivo: str, arvore: ast.AST) -> dict[str, str]:
    """Resolve aliases e imports relativos, inclusive dentro de funções e condições."""
    resultado = {}
    pacote = nome_modulo(arquivo).split(".")
    if not arquivo.endswith("__init__.py"):
        pacote.pop()
    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            for alias in no.names:
                resultado[alias.asname or alias.name.split(".")[0]] = (
                    alias.name if alias.asname else alias.name.split(".")[0]
                )
        elif isinstance(no, ast.ImportFrom):
            origem = no.module or ""
            if no.level:
                origem = ".".join(pacote[:len(pacote) - no.level + 1] + ([origem] if origem else []))
            for alias in no.names:
                resultado[alias.asname or alias.name] = origem + "." + alias.name
    return resultado


def referencia(no: ast.AST, aliases: dict[str, str]) -> str:
    """Resolve uma expressão pontuada quando sua raiz é um import conhecido."""
    if isinstance(no, ast.Name):
        return aliases.get(no.id, "")
    if isinstance(no, ast.Attribute):
        raiz = referencia(no.value, aliases)
        return raiz + "." + no.attr if raiz else ""
    return ""
