"""CLI da avaliação: só lê o índice e chama os casos de uso (RF19, SPEC-057).

    uv run rag-avaliacao validar

`validar` confere cada ativo de referência do golden (`RAG_GOLDEN`) contra o
catálogo do índice: caminho em algum ramo, issue, PR, commit por prefixo,
período da linha do tempo e diretório de autoria. Sai com 1 se houver problema
grave; o aviso (o ativo do ramo fora do índice) não impede a rodada.
"""

import argparse
import sys
from collections import Counter

from rag_fabrica.composicao import carregar_configuracao
from rag_fabrica.composicao.servicos_avaliacao import montar_validacao
from rag_fabrica.dominio.avaliacao import GoldenInvalido


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="rag-avaliacao", description="Avaliação do RAG (SPEC-057)")
    comandos = parser.add_subparsers(dest="comando", required=True)
    comandos.add_parser("validar", help="Confere o golden contra o catálogo do índice")
    args = parser.parse_args(argv)
    if args.comando == "validar":
        return _validar()
    return 2  # pragma: no cover - o argparse exige um comando


def _validar() -> int:
    try:
        validacao = montar_validacao(carregar_configuracao())()
    except GoldenInvalido as erro:
        print(str(erro), file=sys.stderr)
        return 1
    except FileNotFoundError as erro:
        print(f"Golden não encontrado: {erro.filename}", file=sys.stderr)
        return 1
    perguntas = validacao.perguntas
    por_categoria = Counter(p.categoria.value for p in perguntas)
    por_projeto = Counter(p.projeto for p in perguntas)
    print(f"{len(perguntas)} perguntas")
    print("por projeto: " + ", ".join(f"{k} {v}" for k, v in sorted(por_projeto.items())))
    print("por categoria: " + ", ".join(f"{k} {v}" for k, v in sorted(por_categoria.items())))
    for problema in validacao.problemas:
        rotulo = "ERRO" if problema.grave else "aviso"
        print(f"{rotulo} {problema.pergunta}: {problema.motivo}")
    if not validacao.valido:
        print("O golden não confere com o índice.", file=sys.stderr)
        return 1
    print("O golden confere com o índice.")
    return 0
