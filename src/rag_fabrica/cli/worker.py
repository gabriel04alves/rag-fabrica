"""Worker de ingestão: o único processo que escreve no índice.

    uv run rag-worker executar [--uma-vez] [--intervalo 5]
    uv run rag-worker ingerir <owner/repo> [--reprocessar] [--estimar]
    uv run rag-worker reindexar

`executar` consome a fila `jobs` que a interface preenche (RF02) e, a cada volta,
enfileira a sincronização quando a agenda vence (SPEC-015); `ingerir`
roda uma ingestão direto, sem passar pela fila. `--reprocessar` refaz o índice
só a partir da camada bruta, sem chamar o GitHub (ADR-0009). `--estimar` conta
ramos, blobs, chunks e textos a embeddar sem chamar o embedding nem gravar.

`reindexar` refaz da camada bruta todos os repositórios indexados, menos os
pausados, e todos os documentos, com o embedder da configuração; serve depois
de trocar `RAG_EMBEDDER` (SPEC-032). As collections antigas ficam.

`ingerir` e `reindexar` imprimem o progresso no stderr e o resumo no stdout (SPEC-029).
"""

import argparse
import sys
import time

from rag_fabrica.composicao import carregar_configuracao, montar_worker
from rag_fabrica.dominio import ProgressoIngestao, Repositorio, StatusJob


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="rag-worker", description="Worker de ingestão")
    comandos = parser.add_subparsers(dest="comando", required=True)
    executar = comandos.add_parser("executar", help="Consome a fila de jobs")
    executar.add_argument("--uma-vez", action="store_true", help="Sai quando a fila esvaziar")
    executar.add_argument("--intervalo", type=float, default=5.0, help="Segundos entre consultas à fila")
    ingerir = comandos.add_parser("ingerir", help="Ingere código, docs, issues, PRs e commits de um repositório")
    ingerir.add_argument("repositorio", help="owner/nome no GitHub")
    ingerir.add_argument("--reprocessar", action="store_true", help="Lê só a camada bruta, sem rede")
    ingerir.add_argument(
        "--estimar", action="store_true", help="Só conta o custo, sem embedding nem índice"
    )
    comandos.add_parser(
        "reindexar", help="Refaz da camada bruta todos os repositórios e documentos, sem rede"
    )
    args = parser.parse_args(argv)

    if args.comando == "executar":
        return _executar(args.uma_vez, args.intervalo)
    if args.comando == "reindexar":
        return _reindexar()
    if args.estimar:
        return _estimar(args.repositorio, args.reprocessar)
    return _ingerir(args.repositorio, args.reprocessar)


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
            _agendar(servicos)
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


def _agendar(servicos) -> None:
    """Se a agenda venceu, enfileira a sincronização; uma falha aqui não derruba o worker."""
    if servicos.agendar is None:
        return
    try:
        enfileirados = servicos.agendar()
    except Exception as erro:
        print(f"agenda de sincronização falhou: {erro}", file=sys.stderr)
        return
    if enfileirados is not None:
        print(
            f"agenda: {len(enfileirados.jobs)} sincronizações enfileiradas, "
            f"{len(enfileirados.pulados)} repositórios pulados"
        )


def _ingerir(nome_completo: str, reprocessar: bool) -> int:
    try:
        repositorio = Repositorio.de_nome_completo(nome_completo)
        resultado = montar_worker(carregar_configuracao()).ingerir(repositorio, reprocessar, _imprimir_progresso)
    except Exception as erro:  # nenhuma falha silenciosa (RNF02)
        print(f"Falha ao ingerir {nome_completo}: {erro}", file=sys.stderr)
        return 1

    indexado = resultado.indexado
    origem = "reprocessado da camada bruta" if reprocessar else "ingerido"
    print(f"{repositorio.nome_completo} {origem} no SHA {indexado.sha}")
    print(f"collection: {indexado.colecao}")
    for classe, total in sorted(indexado.chunks_por_classe.items()):
        arquivos = resultado.arquivos_por_classe.get(classe)
        sufixo = f", {arquivos} arquivos" if arquivos else ""
        print(f"  {classe.value}: {total} chunks, {resultado.ativos_por_classe.get(classe, 0)} ativos{sufixo}")
    for tipo, total in sorted(resultado.ativos_por_tipo.items()):
        print(f"  fonte {tipo.value}: {total} ativos")
    print(f"ramos: {len(indexado.ramos)}, blobs distintos: {resultado.blobs_distintos}")
    print(f"chunks: {sum(indexado.chunks_por_classe.values())}, textos embeddados: {resultado.textos_embeddados}")
    if resultado.incremental:
        print(
            f"sincronização: {resultado.chunks_novos} novos, {resultado.chunks_atualizados} atualizados, "
            f"{resultado.chunks_removidos} removidos, {resultado.chunks_inalterados} inalterados"
        )
    print(f"segredos mascarados: {resultado.segredos_mascarados}")
    if resultado.commits_sem_handle:
        print(f"commits sem conta no GitHub: {resultado.commits_sem_handle}")
    if resultado.discussoes_truncadas:
        print(f"discussões truncadas pela API: {resultado.discussoes_truncadas}")
    return 0


def _reindexar() -> int:
    try:
        resultado = montar_worker(carregar_configuracao()).reindexar(_imprimir_progresso)
    except Exception as erro:  # nenhuma falha silenciosa (RNF02)
        print(f"Falha ao reindexar: {erro}", file=sys.stderr)
        return 1

    for nome in resultado.repositorios:
        print(f"reindexado: {nome}")
    for nome in resultado.pausados:
        print(f"pausado, fora da reindexação: {nome}")
    for item, mensagem in resultado.falhas.items():
        print(f"falha: {item}: {mensagem}", file=sys.stderr)
    print(
        f"{len(resultado.repositorios)} repositórios, {len(resultado.documentos)} documentos, "
        f"{len(resultado.falhas)} falhas"
    )
    return 1 if resultado.falhas else 0


def _imprimir_progresso(progresso: ProgressoIngestao) -> None:
    print(f"[progresso] {progresso.descricao}", file=sys.stderr, flush=True)


def _estimar(nome_completo: str, reprocessar: bool) -> int:
    try:
        repositorio = Repositorio.de_nome_completo(nome_completo)
        estimativa = montar_worker(carregar_configuracao()).ingerir.estimar(
            repositorio, atualizar=not reprocessar
        )
    except Exception as erro:  # nenhuma falha silenciosa (RNF02)
        print(f"Falha ao estimar {nome_completo}: {erro}", file=sys.stderr)
        return 1

    print(f"{repositorio.nome_completo}: estimativa, sem embedding e sem gravar")
    print(f"ramos: {estimativa.ramos}, blobs distintos: {estimativa.blobs_distintos}")
    print(f"chunks: {estimativa.chunks}, textos a embeddar: {estimativa.textos_a_embeddar}")
    print(f"caracteres a embeddar: {estimativa.caracteres}")
    poupados = estimativa.textos_todos_os_ramos - estimativa.textos_a_embeddar
    print(f"ramos no índice: {estimativa.ramos_no_indice} de {estimativa.ramos}")
    print(f"a regra de ramos poupa {poupados} de {estimativa.textos_todos_os_ramos} textos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
