"""Monta os serviços do app com fakes, para os testes de interface."""

from rag_fabrica import composicao
from rag_fabrica.aplicacao.catalogo import ListarRepositorios
from rag_fabrica.aplicacao.inventario import ExportarInventarioCsv, ExportarRamosCsv, ListarInventario
from rag_fabrica.aplicacao.jobs import ListarJobs, SolicitarIngestao, SolicitarInventario
from rag_fabrica.aplicacao.projetos import (
    AssociarRepositorios,
    CriarProjeto,
    EscopoDoProjeto,
    ListarProjetos,
    RemoverProjeto,
    RenomearProjeto,
)
from rag_fabrica.aplicacao.responder import Responder
from rag_fabrica.dominio import Usuario
from tests import fakes


def servicos_falsos(
    *,
    resposta: str = "ok",
    embedder=None,
    indice=None,
    catalogo=None,
    fila=None,
    usuario: Usuario | None = None,
    org: str | None = "fabrica-ifc",
) -> composicao.ServicosApp:
    embedder = embedder or fakes.EmbedderFalso()
    indice = indice or fakes.IndiceFalso()
    catalogo = catalogo or fakes.CatalogoFalso()
    fila = fila or fakes.FilaFalsa()
    relogio = fakes.RelogioFalso()
    return composicao.ServicosApp(
        responder=Responder(embedder, indice, fakes.GeradorFalso(resposta), catalogo, relogio),
        listar_repositorios=ListarRepositorios(catalogo),
        usuario=usuario or composicao.usuario_local(),
        org=org,
        listar_projetos=ListarProjetos(catalogo),
        escopo_do_projeto=EscopoDoProjeto(catalogo),
        criar_projeto=CriarProjeto(catalogo, relogio),
        renomear_projeto=RenomearProjeto(catalogo),
        remover_projeto=RemoverProjeto(catalogo),
        associar_repositorios=AssociarRepositorios(catalogo),
        listar_inventario=ListarInventario(catalogo),
        exportar_inventario_csv=ExportarInventarioCsv(catalogo),
        exportar_ramos_csv=ExportarRamosCsv(catalogo),
        solicitar_inventario=SolicitarInventario(fila, relogio, org),
        solicitar_ingestao=SolicitarIngestao(fila, relogio),
        listar_jobs=ListarJobs(fila),
    )
