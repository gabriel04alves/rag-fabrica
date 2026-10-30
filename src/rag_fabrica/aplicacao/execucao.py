"""Caso de uso do worker: executa o próximo job da fila (RF02, RNF02).

Só o worker chama este módulo, porque a ingestão escreve no índice. Toda
execução termina com status, resultado ou erro gravados em `jobs`. Durante a
ingestão, o último progresso também fica lá (SPEC-029). O job `documento`
indexa um documento enviado pelo admin (SPEC-016).
"""

from collections.abc import Callable
from typing import Any

from rag_fabrica.dominio import (
    Job,
    ProgressoIngestao,
    Repositorio,
    RepositorioPausado,
    ResultadoIngestao,
    StatusJob,
    TipoJob,
)
from rag_fabrica.portas import Catalogo, Fila, Relogio


class ExecutarProximoJob:
    def __init__(
        self,
        fila: Fila,
        relogio: Relogio,
        levantar: Callable[[str], dict[str, Any]],
        ingerir: Callable[[Repositorio, bool, Callable[[ProgressoIngestao], None]], ResultadoIngestao],
        catalogo: Catalogo,
        remover: Callable[[Repositorio], dict[str, Any]],
        *,
        indexar_documento: Callable[[int], dict[str, Any]] | None = None,
        remover_documento: Callable[[int], dict[str, Any]] | None = None,
    ):
        self._fila = fila
        self._relogio = relogio
        self._levantar = levantar
        self._ingerir = ingerir
        self._catalogo = catalogo
        self._remover = remover
        self._indexar_documento = indexar_documento
        self._remover_documento = remover_documento

    def recuperar_interrompidos(self) -> int:
        """Chamado ao iniciar o worker: nenhum job fica em execução para sempre."""
        return self._fila.interromper_executando(self._relogio.agora())

    def __call__(self) -> Job | None:
        """Executa um job e devolve como ele terminou, ou `None` se a fila está vazia."""
        job = self._fila.proximo(self._relogio.agora())
        if job is None:
            return None
        try:
            resultado = self._executar(job)
        except Exception as erro:  # nenhuma falha silenciosa (RNF02)
            self._fila.falhar(job.id, str(erro) or type(erro).__name__, self._relogio.agora())
        else:
            self._fila.concluir(job.id, resultado, self._relogio.agora())
        return self._fila.obter(job.id)

    def _executar(self, job: Job) -> dict[str, Any]:
        match job.tipo:
            case TipoJob.INVENTARIO:
                return self._levantar(job.parametros["org"])
            case TipoJob.INGESTAO:
                repositorio = Repositorio.de_nome_completo(job.parametros["repositorio"])
                # Pausado depois de enfileirado: o job termina em erro, não some (RNF02).
                if repositorio in self._catalogo.pausados():
                    raise RepositorioPausado(f"{repositorio.nome_completo} está pausado; o job não foi executado")
                reprocessar = bool(job.parametros.get("reprocessar", False))
                resultado = self._ingerir(repositorio, reprocessar, self._gravar_progresso(job))
                return resultado_da_ingestao(resultado) | {"reprocessado": reprocessar}
            case TipoJob.REMOCAO:
                return self._remover(Repositorio.de_nome_completo(job.parametros["repositorio"]))
            case TipoJob.DOCUMENTO:
                if self._indexar_documento is None:
                    raise RuntimeError("Este worker não foi montado com a indexação de documentos")
                return self._indexar_documento(int(job.parametros["documento_id"]))
            case TipoJob.REMOCAO_DOCUMENTO:
                if self._remover_documento is None:
                    raise RuntimeError("Este worker não foi montado com a remoção de documentos")
                return self._remover_documento(int(job.parametros["documento_id"]))

    def _gravar_progresso(self, job: Job) -> Callable[[ProgressoIngestao], None]:
        """O único caminho que escreve o progresso em `jobs`: só o worker (SPEC-029)."""

        def gravar(progresso: ProgressoIngestao) -> None:
            self._fila.registrar_progresso(job.id, progresso, self._relogio.agora())

        return gravar


def resultado_da_ingestao(resultado: ResultadoIngestao) -> dict[str, Any]:
    """O que fica em `jobs`: contagens, segredos e índice, nunca texto (RNF02, RF18)."""
    indexado = resultado.indexado
    return {
        "sha": indexado.sha,
        "colecao": indexado.colecao,
        "chunks_por_classe": {c.value: n for c, n in indexado.chunks_por_classe.items()},
        "ativos_por_classe": {c.value: n for c, n in resultado.ativos_por_classe.items()},
        "ativos_por_tipo": {t.value: n for t, n in resultado.ativos_por_tipo.items()},
        "segredos_mascarados": resultado.segredos_mascarados,
        "discussoes_truncadas": resultado.discussoes_truncadas,
        "commits_sem_handle": resultado.commits_sem_handle,
        "indice": resultado.parametros_indice,
        # Todos os ramos (SPEC-024): as pontas reproduzem o índice (RNF03).
        "ramos": {r.nome: r.sha for r in indexado.ramos},
        "ramo_padrao": next((r.nome for r in indexado.ramos if r.padrao), None),
        # A regra do ADR-0027 (SPEC-043): a classe de cada ramo e quais ficaram fora.
        "classe_dos_ramos": {r.nome: r.classe.value for r in indexado.ramos if r.classe},
        "ramos_fora_do_indice": [r.nome for r in indexado.ramos if not r.no_indice],
        "ramos_entraram": list(resultado.ramos_entraram),
        "ramos_sairam": list(resultado.ramos_sairam),
        "blobs_distintos": resultado.blobs_distintos,
        "arquivos_por_classe": {c.value: n for c, n in resultado.arquivos_por_classe.items()},
        "chunks": sum(indexado.chunks_por_classe.values()),
        "textos_embeddados": resultado.textos_embeddados,
        "embedder": resultado.embedder,
        # Sincronização incremental (SPEC-015, RF03): o que mudou no índice desde o SHA anterior.
        "incremental": resultado.incremental,
        "sha_anterior": resultado.sha_anterior,
        "chunks_novos": resultado.chunks_novos,
        "chunks_atualizados": resultado.chunks_atualizados,
        "chunks_removidos": resultado.chunks_removidos,
        "chunks_inalterados": resultado.chunks_inalterados,
        "sem_mudancas": resultado.incremental
        and not (resultado.chunks_novos or resultado.chunks_atualizados or resultado.chunks_removidos),
    }
