"""Worker de ingestão. Na fatia vertical, roda por comando:

    uv run rag-worker ingerir <owner/repo>

A fila `jobs` chega com a SPEC-002.
"""

import argparse
import sys

from rag_fabrica.composicao import carregar_configuracao, montar_worker
from rag_fabrica.dominio import Repositorio


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="rag-worker", description="Worker de ingestão")
    comandos = parser.add_subparsers(dest="comando", required=True)
    ingerir = comandos.add_parser("ingerir", help="Ingere código e documentação de um repositório")
    ingerir.add_argument("repositorio", help="owner/nome no GitHub")
    args = parser.parse_args(argv)

    try:
        repositorio = Repositorio.de_nome_completo(args.repositorio)
        indexado = montar_worker(carregar_configuracao())(repositorio)
    except Exception as erro:  # nenhuma falha silenciosa (RNF02)
        print(f"Falha ao ingerir {args.repositorio}: {erro}", file=sys.stderr)
        return 1

    print(f"{repositorio.nome_completo} ingerido no SHA {indexado.sha}")
    print(f"collection: {indexado.colecao}")
    for classe, total in sorted(indexado.chunks_por_classe.items()):
        print(f"  {classe.value}: {total} chunks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
