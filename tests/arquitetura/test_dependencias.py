"""Privacidade de símbolos, TYPE_CHECKING e escopo dos utilitários (R5, R8, R17)."""

import ast

from .catraca import conferir
from .leitura import imports, modulos, nome_modulo, referencia


def test_privado_nao_sai_do_modulo():
    encontrados = set()
    for arquivo, arvore in modulos():
        aliases = imports(arquivo, arvore)
        referencias = set(aliases.values())
        referencias.update(referencia(n, aliases) for n in ast.walk(arvore) if isinstance(n, ast.Attribute))
        for nome in referencias:
            origem, _, simbolo = nome.rpartition(".")
            if origem.startswith("rag_fabrica.") and simbolo.startswith("_") and not simbolo.startswith("__"):
                if origem != nome_modulo(arquivo):
                    encontrados.add(f"{arquivo} -> {nome}")
    conferir("privados", encontrados)


def test_sem_type_checking_no_nucleo():
    encontrados = set()
    for arquivo, arvore in modulos():
        if arquivo.split("/")[0] not in {"dominio", "portas", "aplicacao"}:
            continue
        aliases = imports(arquivo, arvore)
        if "typing.TYPE_CHECKING" in aliases.values() or any(
            referencia(n, aliases) == "typing.TYPE_CHECKING" for n in ast.walk(arvore)
        ):
            encontrados.add(arquivo)
    conferir("type_checking", encontrados)


def test_utils_com_escopo():
    problemas = []
    todos = list(modulos())
    for arquivo, arvore in todos:
        partes = arquivo.split("/")
        if partes[-1] not in {"utils.py", "helpers.py"}:
            continue
        # app é a view: o utilitário genérico dela é explicitamente previsto.
        if len(partes) < 3 and partes[0] != "app":
            problemas.append(f"{arquivo}: utilitário na raiz de camada")
        aliases = imports(arquivo, arvore)
        if any(n.startswith(("rag_fabrica.dominio", "rag_fabrica.portas", "rag_fabrica.aplicacao")) for n in aliases.values()):
            problemas.append(f"{arquivo}: dependência do núcleo")
        if any(isinstance(n, ast.ClassDef) for n in ast.walk(arvore)):
            problemas.append(f"{arquivo}: utilitário deve conter funções genéricas")
        for funcao in arvore.body:
            if not isinstance(funcao, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            alvo = nome_modulo(arquivo) + "." + funcao.name
            usuarios = set()
            for outro, outra_arvore in todos:
                # O pacote do utilitário inclui os subpacotes (em `app/`, as páginas e os formatters).
                if outro == arquivo or not outro.startswith(arquivo.rsplit("/", 1)[0] + "/"):
                    continue
                outros_aliases = imports(outro, outra_arvore)
                if any(referencia(n, outros_aliases) == alvo for n in ast.walk(outra_arvore) if isinstance(n, (ast.Name, ast.Attribute))):
                    usuarios.add(outro)
            if len(usuarios) < 2:
                problemas.append(f"{arquivo}:{funcao.name} (usado por {len(usuarios)} módulos do pacote)")
    conferir("utils", set(problemas))
