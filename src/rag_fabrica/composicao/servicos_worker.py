"""Serviços do worker: monta a ingestão, a reindexação, a agenda e o laço da fila (RF02, RF03)."""

from dataclasses import dataclass
from typing import Any

from rag_fabrica.adaptadores import github
from rag_fabrica.adaptadores.chroma import IndiceChroma
from rag_fabrica.adaptadores.documentos import ExtratorDocumentos
from rag_fabrica.adaptadores.git import ColetorGit
from rag_fabrica.adaptadores.sistema.cpu import MedidorCpu, nucleos_disponiveis
from rag_fabrica.adaptadores.sistema.memoria import memoria_do_processo_mb
from rag_fabrica.adaptadores.sistema.relogio import RelogioSistema
from rag_fabrica.adaptadores.sqlite import AgendaSqlite
from rag_fabrica.aplicacao.gestao.sincronizacao import AgendarSincronizacao
from rag_fabrica.aplicacao.ingestao.execucao import ExecutarProximoJob
from rag_fabrica.aplicacao.ingestao.indexacao_documentos import IndexarDocumento, RemoverDocumento
from rag_fabrica.aplicacao.ingestao.ingerir import Ingerir
from rag_fabrica.aplicacao.ingestao.levantamento import LevantarInventario
from rag_fabrica.aplicacao.ingestao.reindexacao import ReindexarTudo
from rag_fabrica.aplicacao.ingestao.remocao import RemoverRepositorio
from rag_fabrica.aplicacao.ingestao.selecao import TAMANHO_MAXIMO
from rag_fabrica.composicao import factories
from rag_fabrica.composicao.settings import Configuracao, ConfiguracaoInvalida


@dataclass(frozen=True)
class ServicosWorker:
    ingerir: Ingerir
    executar: ExecutarProximoJob
    reindexar: ReindexarTudo
    agendar: AgendarSincronizacao | None = None  # o `executar` do worker o chama a cada volta (SPEC-015)


def montar_worker(config: Configuracao) -> ServicosWorker:
    coletor = ColetorGit(config.dir_dados / "bruto", token=config.github_token, tamanho_maximo=TAMANHO_MAXIMO)
    catalogo = factories.catalogo(config)
    relogio = RelogioSistema()
    indice = IndiceChroma(config.dir_dados / "chroma")
    embedder = factories.embedder(config)
    ingerir = Ingerir(
        coletor=coletor,
        embedder=embedder,
        indice=indice,
        catalogo=catalogo,
        relogio=relogio,
        historico=coletor,
        rastreador=github.RastreadorGitHub(config.github_token or "", config.dir_dados / "bruto"),
        identidades=github.IdentidadesGitHub(config.github_token or "", config.dir_dados / "bruto"),
    )

    def levantar(org: str) -> dict[str, Any]:
        # A GraphQL do GitHub não aceita chamada anônima. A falta do token vira
        # erro no job, e a ingestão de repositório público segue sem ele.
        if not config.github_token:
            raise ConfiguracaoInvalida("Defina GITHUB_TOKEN no .env para levantar o inventário")
        organizacao = github.OrganizacaoGitHub(config.github_token, url=github.client.URL_GRAPHQL)
        return LevantarInventario(organizacao, coletor, coletor, catalogo, relogio)(org)

    documentos = factories.documentos(config)
    indexar_documento = IndexarDocumento(
        documentos, factories.armazem(config), ExtratorDocumentos(), embedder, indice, relogio
    )
    fila = factories.fila(config)
    return ServicosWorker(
        ingerir=ingerir,
        reindexar=ReindexarTudo(ingerir, indexar_documento, catalogo, documentos, embedder),
        agendar=AgendarSincronizacao(AgendaSqlite(config.dir_dados / "catalogo.db"), catalogo, fila, relogio),
        executar=ExecutarProximoJob(
            fila,
            relogio,
            levantar,
            ingerir,
            catalogo,
            RemoverRepositorio(indice, catalogo),
            indexar_documento=indexar_documento,
            remover_documento=RemoverDocumento(documentos, factories.armazem(config), indice),
            memoria_mb=memoria_do_processo_mb,
            memoria_maxima_mb=config.worker_memoria_max_mb,
            cpu_pct=MedidorCpu(),
            threads=config.embedder_threads,
            nucleos=nucleos_disponiveis(),
        ),
    )
