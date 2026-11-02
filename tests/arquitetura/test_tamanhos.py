"""Tetos de módulos, classes, funções e pastas, com catraca (R7 e R15)."""

import ast

from .catraca import EXCECOES, conferir
from .leitura import PACOTE, modulos


def definicoes(no: ast.AST, prefixo: str = ""):
    """Percorre classes e funções com qualificação e decoradores, como a medição."""
    for filho in ast.iter_child_nodes(no):
        nome = prefixo
        if isinstance(filho, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            nome = f"{prefixo}.{filho.name}" if prefixo else filho.name
            inicio = min([filho.lineno] + [d.lineno for d in filho.decorator_list])
            yield filho, nome, filho.end_lineno - inicio + 1
        yield from definicoes(filho, nome)


def conferir_tamanhos(regra: str, tamanhos: dict[str, int], teto: int):
    """Impede excedentes novos, crescimento dos antigos e exceções obsoletas."""
    conferir(regra, {nome for nome, n in tamanhos.items() if n > teto})
    for nome, (limite, motivo) in EXCECOES[regra].items():
        assert motivo and tamanhos[nome] <= limite, f"{regra}: {nome} cresceu para {tamanhos[nome]} (máximo {limite})"


def test_tamanho_dos_modulos():
    tamanhos = {nome: len((PACOTE / nome).read_text(encoding="utf-8").splitlines()) for nome, _ in modulos()}
    conferir_tamanhos("modulos", tamanhos, 400)


def test_tamanho_das_classes():
    tamanhos = {f"{arquivo}:{nome}": n for arquivo, arvore in modulos()
                for no, nome, n in definicoes(arvore) if isinstance(no, ast.ClassDef)}
    conferir_tamanhos("classes", tamanhos, 200)


def test_tamanho_das_funcoes():
    tamanhos = {f"{arquivo}:{nome}": n for arquivo, arvore in modulos()
                for no, nome, n in definicoes(arvore) if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef))}
    conferir_tamanhos("funcoes", tamanhos, 60)


def test_tamanho_das_pastas():
    tamanhos = {}
    for arquivo, _ in modulos():
        caminho = PACOTE / arquivo
        if caminho.name != "__init__.py":
            pasta = caminho.parent.relative_to(PACOTE).as_posix()
            tamanhos[pasta] = tamanhos.get(pasta, 0) + 1
    conferir_tamanhos("pastas", tamanhos, 12)
