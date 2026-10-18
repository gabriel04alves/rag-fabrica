"""Worker de ingestão: o único processo que escreve no índice.

    uv run rag-worker executar [--uma-vez] [--intervalo 5]
    uv run rag-worker ingerir <owner/repo>

`executar` consome a fila `jobs` que a interface preenche (RF02); `ingerir`
roda uma ingestão direto, sem passar pela fila.
"""

import argparse
import sys
import time

from rag_fabrica.composicao import carregar_configuracao, montar_worker
from rag_fabrica.dominio import Repositorio, StatusJob


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="rag-worker", description="Worker de ingestão")
    comandos = parser.add_subparsers(dest="comando", required=True)
    executar = comandos.add_parser("executar", help="Consome a fila de jobs")
    executar.add_argument("--uma-vez", action="store_true", help="Sai quando a fila esvaziar")
    executar.add_argument("--intervalo", type=float, default=5.0, help="Segundos entre consultas à fila")
    ingerir = comandos.add_parser("ingerir", help="Ingere código e documentação de um repositório")
    ingerir.add_argument("repositorio", help="owner/nome no GitHub")
    args = parser.parse_args(argv)

    if args.comando == "executar":
        return _executar(args.uma_vez, args.intervalo)
    return _ingerir(args.repositorio)


def _executar(uma_vez: bool, intervalo: float) -> int:
    try:
        servicos = montar_worker(carregar_configuracao())
    except Exception as erro:
        print(f"Falha ao iniciar o worker: {erro}", file=sys.stderr)
        return 1

    if interrompidos := servicos.executar.recuperar_interrompidos():
        print(f"{interrompidos} job interrompido marcado como erro")
    try:
        while True:
            job = servicos.executar()
            if job is None:
                if uma_vez:
                    return 0
                time.sleep(intervalo)
            elif job.status is StatusJob.ERRO:
                print(f"job {job.id} ({job.tipo.value}) erro: {job.erro}", file=sys.stderr)
            else:
                print(f"job {job.id} ({job.tipo.value}) {job.status.value}: {job.resultado}")
    except KeyboardInterrupt:
        return 0


def _ingerir(nome_completo: str) -> int:
    try:
        repositorio = Repositorio.de_nome_completo(nome_completo)
        indexado = montar_worker(carregar_configuracao()).ingerir(repositorio).indexado
    except Exception as erro:  # nenhuma falha silenciosa (RNF02)
        print(f"Falha ao ingerir {nome_completo}: {erro}", file=sys.stderr)
        return 1

    print(f"{repositorio.nome_completo} ingerido no SHA {indexado.sha}")
    print(f"collection: {indexado.colecao}")
    for classe, total in sorted(indexado.chunks_por_classe.items()):
        print(f"  {classe.value}: {total} chunks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
