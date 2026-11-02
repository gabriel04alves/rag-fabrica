"""Forma dos pacotes, nomes e documentação conferidos por AST (R9, R10, R12, R14)."""

import ast

from .catraca import conferir
from .leitura import PACOTE, modulos


def pacotes():
    """Inclui diretórios com Python, mesmo quando lhes falta __init__.py."""
    pastas = {PACOTE}
    for caminho in PACOTE.rglob("*.py"):
        pastas.update(p for p in caminho.parents if p == PACOTE or PACOTE in p.parents)
    return sorted(pastas)


def atribuicao_all(no):
    """Reconhece somente a atribuição direta do __all__."""
    return isinstance(no, ast.Assign) and len(no.targets) == 1 and isinstance(no.targets[0], ast.Name) and no.targets[0].id == "__all__"


def test_init_so_reexporta():
    encontrados = set()
    for arquivo, arvore in modulos():
        if not arquivo.endswith("__init__.py"):
            continue
        for indice, no in enumerate(arvore.body):
            doc = indice == 0 and isinstance(no, ast.Expr) and isinstance(no.value, ast.Constant) and isinstance(no.value.value, str)
            if not (doc or isinstance(no, (ast.Import, ast.ImportFrom)) or atribuicao_all(no)):
                encontrados.add(arquivo)
    conferir("init", encontrados)


def test_all_coerente():
    encontrados = set()
    for arquivo, arvore in modulos():
        if not arquivo.endswith("__init__.py"):
            continue
        reexportados = []
        declaracoes = []
        for no in arvore.body:
            if isinstance(no, (ast.Import, ast.ImportFrom)):
                reexportados.extend(a.asname or (a.name.split(".")[0] if isinstance(no, ast.Import) else a.name) for a in no.names)
            elif atribuicao_all(no):
                declaracoes.append(no.value)
        try:
            declarados = ast.literal_eval(declaracoes[0]) if len(declaracoes) == 1 else []
            coerente = isinstance(declarados, (list, tuple)) and all(isinstance(n, str) for n in declarados)
            coerente = coerente and len(declarados) == len(set(declarados)) and set(declarados) == set(reexportados)
            coerente = coerente and len(declaracoes) <= 1 and "*" not in reexportados
            # Definições no inicializador também precisam sair, mesmo sem imports.
            coerente = coerente and not any(isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) for n in arvore.body)
        except (ValueError, TypeError, SyntaxError):
            coerente = False
        if not coerente:
            encontrados.add(arquivo)
    conferir("all", encontrados)


def test_todo_pacote_tem_init():
    assert all((p / "__init__.py").is_file() for p in pacotes()), "R10: pacote sem __init__.py"


def test_todo_pacote_tem_readme():
    faltam = [str(p.relative_to(PACOTE)) for p in pacotes() if not (p / "README.md").is_file()]
    assert not faltam, f"R12: pacotes sem README: {faltam}"


def test_readme_cita_cada_modulo():
    faltam = []
    for pasta in pacotes():
        readme = pasta / "README.md"
        texto = readme.read_text(encoding="utf-8") if readme.exists() else ""
        filhos = [p.name for p in pasta.glob("*.py") if p.name != "__init__.py"]
        filhos += [p.name + "/" for p in pacotes() if p.parent == pasta]
        faltam.extend(f"{pasta.relative_to(PACOTE)}/{nome}" for nome in filhos if nome not in texto)
    assert not faltam, f"R12: módulos sem descrição no README: {faltam}"


def test_todo_modulo_tem_docstring():
    faltam = [arquivo for arquivo, arvore in modulos() if not ast.get_docstring(arvore)]
    assert not faltam, f"R14: módulos sem docstring: {faltam}"


def test_nomes_proibidos():
    encontrados = set()
    for arquivo, _ in modulos():
        partes = arquivo.removesuffix(".py").split("/")
        if any(n in {"comum", "misc", "geral"} for n in partes):
            encontrados.add(arquivo)
        if partes[-1] == "modelos" and partes[0] in {"dominio", "adaptadores"} and len(partes) == 2:
            encontrados.add(arquivo)
    conferir("nomes", encontrados)


def test_contextos_espelhados():
    """R16: o domínio e a aplicação têm as mesmas pastas de contexto."""
    def contextos(camada):
        return {c.name for c in (PACOTE / camada).iterdir() if c.is_dir() and (c / "__init__.py").is_file()}

    dominio, aplicacao = contextos("dominio"), contextos("aplicacao")
    assert dominio == aplicacao, f"R16: só no domínio={sorted(dominio - aplicacao)}; só na aplicação={sorted(aplicacao - dominio)}"
