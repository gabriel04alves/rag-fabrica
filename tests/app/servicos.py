"""Monta os serviços do app com fakes, para os testes de interface."""

from rag_fabrica import composicao
from rag_fabrica.aplicacao.catalogo import ListarRepositorios
from rag_fabrica.aplicacao.conversas import AbrirConversa, IniciarConversa, ListarConversas, Perguntar
from rag_fabrica.aplicacao.inventario import ExportarInventarioCsv, ExportarRamosCsv, ListarInventario
from rag_fabrica.aplicacao.jobs import ListarJobs, SolicitarIngestao, SolicitarInventario
from rag_fabrica.aplicacao.painel import PainelDeUso
from rag_fabrica.aplicacao.perfil import CriarVersaoPerfil
from rag_fabrica.aplicacao.projetos import (
    AssociarRepositorios,
    CriarProjeto,
    EscopoDoProjeto,
    ListarProjetos,
    RemoverProjeto,
    RenomearProjeto,
)
from rag_fabrica.aplicacao.repositorios import (
    EstadoDosRepositorios,
    PausarRepositorio,
    SolicitarReindexacao,
    SolicitarRemocao,
    SolicitarSincronizacao,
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
    gerador=None,
    perfis=None,
    conversas=None,
    usuario: Usuario | None = None,
    org: str | None = "fabrica-ifc",
) -> composicao.ServicosApp:
    embedder = embedder or fakes.EmbedderFalso()
    indice = indice or fakes.IndiceFalso()
    catalogo = catalogo or fakes.CatalogoFalso()
    fila = fila or fakes.FilaFalsa()
    relogio = fakes.RelogioFalso()
    perfis = perfis or fakes.PerfisFalso()
    conversas = conversas or fakes.ConversasFalsas()
    pseudonimizador = fakes.PseudonimizadorFalso()
    responder = Responder(
        embedder, indice, gerador or fakes.GeradorFalso(resposta), catalogo, relogio,
        perfis, pseudonimizador,
    )
    return composicao.ServicosApp(
        responder=responder,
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
        solicitar_ingestao=SolicitarIngestao(fila, relogio, catalogo),
        listar_jobs=ListarJobs(fila),
        estado_dos_repositorios=EstadoDosRepositorios(catalogo, fila),
        solicitar_sincronizacao=SolicitarSincronizacao(catalogo, fila, relogio),
        solicitar_reindexacao=SolicitarReindexacao(catalogo, fila, relogio),
        solicitar_remocao=SolicitarRemocao(catalogo, fila, relogio),
        pausar_repositorio=PausarRepositorio(catalogo),
        criar_versao_perfil=CriarVersaoPerfil(perfis, relogio),
        iniciar_conversa=IniciarConversa(conversas, catalogo, pseudonimizador, relogio),
        listar_conversas=ListarConversas(conversas, pseudonimizador),
        abrir_conversa=AbrirConversa(conversas, pseudonimizador),
        perguntar=Perguntar(conversas, catalogo, responder, pseudonimizador, relogio),
        painel_de_uso=PainelDeUso(catalogo, relogio, composicao.FUSO),
    )
