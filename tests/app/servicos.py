"""Monta os serviços do app com fakes, para os testes de interface."""

from datetime import UTC, datetime

from rag_fabrica import composicao
from rag_fabrica.aplicacao.gestao.catalogo import ListarRepositorios
from rag_fabrica.aplicacao.chat.compartilhamento import (
    AbrirCompartilhada,
    CompartilhamentoDaConversa,
    CompartilharConversa,
    ContinuarCompartilhada,
    RevogarCompartilhamento,
)
from rag_fabrica.aplicacao.chat.conversas import AbrirConversa, IniciarConversa, ListarConversas, Perguntar
from rag_fabrica.aplicacao.chat.feedback import AvaliarResposta, FeedbackDaConversa
from rag_fabrica.aplicacao.gestao.documentos import (
    AbrirDocumento,
    BaixarOriginal,
    DesvincularDocumento,
    EditarDescricao,
    EnviarDocumento,
    EnviarVersao,
    ListarDocumentos,
    ReindexarDocumento,
    SolicitarRemocaoDocumento,
    VincularDocumento,
)
from rag_fabrica.aplicacao.gestao.inventario import ExportarInventarioCsv, ExportarRamosCsv, ListarInventario
from rag_fabrica.aplicacao.gestao.jobs import ListarJobs, PainelDaIngestao, SolicitarIngestao, SolicitarInventario
from rag_fabrica.aplicacao.perfil.modelos import DefinirModelos, MapaDeModelos
from rag_fabrica.aplicacao.gestao.painel import PainelDeUso
from rag_fabrica.aplicacao.perfil.parametros import ConfiguracaoResposta, CriarVersaoPerfil, DefinirConfiguracao
from rag_fabrica.aplicacao.gestao.projetos import (
    AssociarRepositorios,
    CriarProjeto,
    DefinirAcessoProjeto,
    EscopoDoProjeto,
    ListarProjetos,
    RemoverProjeto,
    RenomearProjeto,
)
from rag_fabrica.aplicacao.gestao.repositorios import (
    EstadoDosRepositorios,
    PausarRepositorio,
    SolicitarReindexacao,
    SolicitarRemocao,
    SolicitarSincronizacao,
)
from rag_fabrica.aplicacao.resposta.responder import Responder
from rag_fabrica.aplicacao.gestao.sincronizacao import ConfigurarAgenda, SincronizarAgora, UltimasSincronizacoes, VerAgenda
from rag_fabrica.aplicacao.contas.usuarios import (
    Entrar,
    ListarUsuarios,
    RegistrarConsentimento,
    SalvarUsuario,
)
from rag_fabrica.dominio import Consentimento, Papel, UsuarioCadastrado
from rag_fabrica.dominio.contas.consentimento import VERSAO_TERMO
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
    papel: Papel = Papel.ADMIN,
    org: str | None = "fabrica-ifc",
    usuarios=None,
    modo_login: composicao.ModoLogin = composicao.ModoLogin.LOCAL,
    documentos=None,
    armazem=None,
    feedbacks=None,
    provedores=None,
    agenda=None,
    compartilhamentos=None,
) -> composicao.ServicosApp:
    embedder = embedder or fakes.EmbedderFalso()
    indice = indice or fakes.IndiceFalso()
    catalogo = catalogo or fakes.CatalogoFalso()
    fila = fila or fakes.FilaFalsa()
    relogio = fakes.RelogioFalso()
    perfis = perfis or fakes.PerfisFalso()
    conversas = conversas or fakes.ConversasFalsas()
    pseudonimizador = fakes.PseudonimizadorFalso()
    documentos = documentos or fakes.DocumentosFalsos()
    armazem = armazem or fakes.ArmazemFalso()
    feedbacks = feedbacks or fakes.FeedbacksFalsos(catalogo)
    provedores = provedores or fakes.ProvedoresFalsos()
    agenda = agenda or fakes.AgendaFalsa()
    links = compartilhamentos if compartilhamentos is not None else fakes.CompartilhamentosFalsos()
    usuarios = usuarios if usuarios is not None else fakes.UsuariosFalsos(
        UsuarioCadastrado(
            composicao.ID_LOCAL, papel, True, datetime(2026, 10, 1, tzinfo=UTC),
            Consentimento(VERSAO_TERMO, datetime(2026, 10, 1, tzinfo=UTC)),
        )
    )
    responder = Responder(
        embedder, indice, gerador or fakes.GeradorFalso(resposta), catalogo, relogio,
        perfis, pseudonimizador, provedores=provedores,
    )
    return composicao.ServicosApp(
        responder=responder,
        listar_repositorios=ListarRepositorios(catalogo),
        org=org,
        listar_projetos=ListarProjetos(catalogo),
        escopo_do_projeto=EscopoDoProjeto(catalogo),
        criar_projeto=CriarProjeto(catalogo, relogio),
        renomear_projeto=RenomearProjeto(catalogo),
        definir_acesso_projeto=DefinirAcessoProjeto(catalogo, usuarios),
        remover_projeto=RemoverProjeto(catalogo),
        associar_repositorios=AssociarRepositorios(catalogo),
        listar_inventario=ListarInventario(catalogo),
        exportar_inventario_csv=ExportarInventarioCsv(catalogo),
        exportar_ramos_csv=ExportarRamosCsv(catalogo),
        solicitar_inventario=SolicitarInventario(fila, relogio, org),
        solicitar_ingestao=SolicitarIngestao(fila, relogio, catalogo),
        listar_jobs=ListarJobs(fila),
        painel_da_ingestao=PainelDaIngestao(
            fila, relogio, ingestoes_simultaneas=1, fila_maxima=60, memoria_maxima_mb=4500
        ),
        estado_dos_repositorios=EstadoDosRepositorios(catalogo, fila),
        solicitar_sincronizacao=SolicitarSincronizacao(catalogo, fila, relogio),
        ver_agenda=VerAgenda(agenda),
        configurar_agenda=ConfigurarAgenda(agenda, relogio),
        sincronizar_agora=SincronizarAgora(catalogo, fila, relogio),
        ultimas_sincronizacoes=UltimasSincronizacoes(fila),
        solicitar_reindexacao=SolicitarReindexacao(catalogo, fila, relogio),
        solicitar_remocao=SolicitarRemocao(catalogo, fila, relogio),
        pausar_repositorio=PausarRepositorio(catalogo),
        criar_versao_perfil=CriarVersaoPerfil(perfis, relogio),
        mapa_de_modelos=MapaDeModelos(perfis, provedores),
        definir_modelos=DefinirModelos(perfis, provedores, relogio),
        configuracao_da_resposta=ConfiguracaoResposta(perfis, provedores),
        definir_configuracao=DefinirConfiguracao(perfis, relogio),
        iniciar_conversa=IniciarConversa(conversas, catalogo, pseudonimizador, relogio),
        listar_conversas=ListarConversas(conversas, pseudonimizador),
        abrir_conversa=AbrirConversa(conversas, catalogo, pseudonimizador),
        perguntar=Perguntar(conversas, catalogo, responder, pseudonimizador, relogio, documentos),
        avaliar_resposta=AvaliarResposta(feedbacks, pseudonimizador, relogio),
        feedback_da_conversa=FeedbackDaConversa(feedbacks, conversas, pseudonimizador),
        compartilhar_conversa=CompartilharConversa(conversas, links, catalogo, pseudonimizador, relogio),
        revogar_compartilhamento=RevogarCompartilhamento(conversas, links, pseudonimizador, relogio),
        compartilhamento_da_conversa=CompartilhamentoDaConversa(conversas, links, pseudonimizador),
        abrir_compartilhada=AbrirCompartilhada(conversas, links, catalogo),
        continuar_compartilhada=ContinuarCompartilhada(conversas, links, catalogo, pseudonimizador, relogio),
        painel_de_uso=PainelDeUso(catalogo, relogio, composicao.FUSO),
        modo_login=modo_login,
        entrar=Entrar(usuarios),
        registrar_consentimento=RegistrarConsentimento(usuarios, relogio),
        listar_usuarios=ListarUsuarios(usuarios),
        salvar_usuario=SalvarUsuario(usuarios, relogio),
        enviar_documento=EnviarDocumento(documentos, armazem, fila, catalogo, relogio),
        vincular_documento=VincularDocumento(documentos, catalogo),
        desvincular_documento=DesvincularDocumento(documentos),
        listar_documentos=ListarDocumentos(documentos, fila),
        reindexar_documento=ReindexarDocumento(documentos, fila, relogio),
        abrir_documento=AbrirDocumento(documentos, armazem, catalogo),
        baixar_original=BaixarOriginal(documentos, armazem),
        editar_descricao=EditarDescricao(documentos, fila, relogio),
        enviar_versao=EnviarVersao(documentos, armazem, fila, relogio),
        solicitar_remocao_documento=SolicitarRemocaoDocumento(documentos, fila, relogio),
    )
