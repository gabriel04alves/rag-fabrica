"""Mede a arquitetura estaticamente, sem carregar o app ou seus adaptadores (SPEC-034).

Emite Markdown no stdout para registrar e comparar os retratos da revisão.
"""

import ast
from collections import Counter
from pathlib import Path
import sys
import tomllib

import grimp

RAIZ = Path(__file__).resolve().parents[1]
PACOTE = RAIZ / "src" / "rag_fabrica"
TETOS = {"módulo": 400, "classe": 200, "função": 60}


def tabela(titulo: str, colunas: tuple[str, ...], linhas) -> None:
    """Escreve uma tabela Markdown, inclusive quando não há ocorrências."""
    print(f"\n### {titulo}\n")
    print("| " + " | ".join(colunas) + " |")
    print("| " + " | ".join("---" for _ in colunas) + " |")
    for linha in linhas:
        print("| " + " | ".join(str(valor).replace("|", "\\|") for valor in linha) + " |")


def simbolos(no: ast.AST, prefixo: str = ""):
    """Percorre definições com nome qualificado, incluindo métodos e funções locais."""
    for filho in ast.iter_child_nodes(no):
        nome = prefixo
        if isinstance(filho, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            nome = f"{prefixo}.{filho.name}" if prefixo else filho.name
            inicio = min([filho.lineno] + [d.lineno for d in filho.decorator_list])
            tipo = "classe" if isinstance(filho, ast.ClassDef) else "função"
            yield tipo, nome, inicio, filho.end_lineno - inicio + 1
        yield from simbolos(filho, nome)


def medir_codigo() -> tuple[dict, set[str]]:
    """Conta linhas físicas e intervalos das definições, preservando comentários e vazios."""
    medidas = {}
    externos = set()
    for caminho in sorted(PACOTE.rglob("*.py")):
        texto = caminho.read_text(encoding="utf-8")
        arvore = ast.parse(texto, filename=str(caminho))
        relativo = caminho.relative_to(PACOTE).as_posix()
        medidas[relativo] = (len(texto.splitlines()), list(simbolos(arvore)))
        for no in ast.walk(arvore):
            if isinstance(no, ast.Import):
                externos.update(alias.name.split(".")[0] for alias in no.names)
            elif isinstance(no, ast.ImportFrom) and not no.level and no.module:
                externos.add(no.module.split(".")[0])
    externos -= sys.stdlib_module_names | {"rag_fabrica", "__future__"}
    return medidas, externos


def componentes(arestas: dict[str, set[str]]) -> list[tuple[str, ...]]:
    """Encontra componentes fortemente conexas pelo alcance mútuo no grafo interno."""
    alcances = {}
    for origem in sorted(arestas):
        visitados = set()
        pendentes = list(arestas[origem])
        while pendentes:
            atual = pendentes.pop()
            if atual not in visitados:
                visitados.add(atual)
                pendentes.extend(arestas[atual] - visitados)
        alcances[origem] = visitados
    restantes = set(arestas)
    resultado = []
    while restantes:
        origem = min(restantes)
        grupo = {origem} | {
            destino for destino in alcances[origem] if origem in alcances[destino]
        }
        restantes -= grupo
        if len(grupo) > 1 or origem in arestas[origem]:
            resultado.append(tuple(sorted(grupo)))
    return resultado


def grupo(modulo: str, contextos: bool = False) -> str:
    """Agrupa pela camada ou pelo contexto físico, sem inferir pastas futuras."""
    partes = modulo.split(".")[1:]
    if not partes:
        return "(raiz)"
    if contextos and partes[0] in {"dominio", "aplicacao"}:
        if len(partes) > 2:
            return ".".join(partes[:2])
        return partes[0] + ".(raiz sem contexto)"
    return partes[0]


def medir_imports() -> None:
    """Relata imports internos diretos e ciclos, incluindo TYPE_CHECKING."""
    grafo = grimp.build_graph("rag_fabrica", cache_dir=None)
    arestas = {
        modulo: grafo.find_modules_directly_imported_by(modulo)
        for modulo in sorted(grafo.modules)
    }
    for contextos, titulo in ((False, "Importações entre camadas"), (True, "Importações entre contextos físicos")):
        contagens = Counter(
            (grupo(origem, contextos), grupo(destino, contextos))
            for origem, destinos in arestas.items() for destino in destinos
            if grupo(origem, contextos) != grupo(destino, contextos)
        )
        tabela(titulo, ("Origem", "Destino", "Arestas diretas"),
               ((*par, total) for par, total in sorted(contagens.items())))
    ciclos = componentes(arestas)
    tabela("Ciclos (componentes fortemente conexas)", ("Módulos",),
           ((" ↔ ".join(ciclo),) for ciclo in ciclos))
    tabela("Arestas dentro dos ciclos", ("Origem", "Destino"),
           ((origem, destino) for ciclo in ciclos for origem in ciclo
            for destino in sorted(arestas[origem]) if destino in ciclo))
    print(f"\nGrafo: {len(arestas)} módulos, {sum(map(len, arestas.values()))} imports internos diretos; {len(ciclos)} componentes cíclicas.")


def relatar_codigo(medidas: dict) -> None:
    """Emite tamanhos, excedentes e contagem de módulos imediatos por pasta."""
    definicoes = [(arquivo, *simbolo) for arquivo, (_, itens) in medidas.items() for simbolo in itens]
    print(f"\nTotal: {sum(n for n, _ in medidas.values())} linhas em {len(medidas)} módulos; "
          f"{sum(d[1] == 'classe' for d in definicoes)} classes; "
          f"{sum(d[1] == 'função' for d in definicoes)} funções e métodos.")
    tabela("Linhas por módulo", ("Módulo (relativo a src/rag_fabrica)", "Linhas"),
           ((arquivo, linhas) for arquivo, (linhas, _) in medidas.items()))
    tabela("Módulos acima de 400 linhas", ("Módulo", "Linhas"),
           ((arquivo, n) for arquivo, (n, _) in medidas.items() if n > TETOS["módulo"]))
    tabela("Classes e funções acima do teto", ("Arquivo", "Tipo", "Símbolo", "Início", "Linhas", "Teto"),
           ((arquivo, tipo, nome, inicio, n, TETOS[tipo])
            for arquivo, tipo, nome, inicio, n in definicoes if n > TETOS[tipo]))
    pastas = Counter(str(Path(arquivo).parent) for arquivo in medidas if Path(arquivo).name != "__init__.py")
    tabela("Módulos imediatos por pasta (sem __init__)", ("Pasta", "Módulos", "Acima de 12"),
           ((pasta, n, "sim" if n > 12 else "não") for pasta, n in sorted(pastas.items())))


def relatar_dependencias(externos: set[str]) -> None:
    """Lista declarações e raízes de imports externos, sem importar bibliotecas do artefato."""
    config = tomllib.loads((RAIZ / "pyproject.toml").read_text(encoding="utf-8"))
    linhas = [("produção", item) for item in config["project"]["dependencies"]]
    linhas += [(grupo, item) for grupo, itens in config["dependency-groups"].items() for item in itens]
    tabela("Dependências declaradas", ("Grupo", "Declaração"), linhas)
    tabela("Raízes externas importadas em src", ("Import",), ((nome,) for nome in sorted(externos)))


def main() -> None:
    """Produz o retrato determinístico de src, imports e declarações do projeto."""
    print("## Medição da arquitetura (SPEC-034)")
    medidas, externos = medir_codigo()
    relatar_codigo(medidas)
    medir_imports()
    relatar_dependencias(externos)


if __name__ == "__main__":
    main()
