"""Serviços do app: monta os casos de uso que a interface chama, por área (RNF01)."""

from dataclasses import dataclass
from typing import Any
from zoneinfo import ZoneInfo

from rag_fabrica.adaptadores.chroma import IndiceChroma
from rag_fabrica.adaptadores.documentos import ArmazemEmDisco
from rag_fabrica.adaptadores.gemini import GeradorGemini
from rag_fabrica.adaptadores.provedores import ProvedoresConfigurados
from rag_fabrica.adaptadores.sistema.pseudonimo import PseudonimizadorHmac
from rag_fabrica.adaptadores.sistema.relogio import RelogioSistema
from rag_fabrica.adaptadores.sqlite import (
    AgendaSqlite,
    CatalogoSqlite,
    CompartilhamentosSqlite,
    ConversasSqlite,
    DocumentosSqlite,
    FeedbacksSqlite,
    FilaSqlite,
    PerfisSqlite,
    UsuariosSqlite,
)
from rag_fabrica.aplicacao.chat.compartilhamento import (
    AbrirCompartilhada,
    CompartilhamentoDaConversa,
    CompartilharConversa,
    ContinuarCompartilhada,
    RevogarCompartilhamento,
)
from rag_fabrica.aplicacao.chat.conversas import AbrirConversa, IniciarConversa, ListarConversas, Perguntar
from rag_fabrica.aplicacao.chat.feedback import AvaliarResposta, FeedbackDaConversa
from rag_fabrica.aplicacao.contas.usuarios import (
    Entrar,
    ListarUsuarios,
    RegistrarConsentimento,
    SalvarUsuario,
    SemearAdmins,
)
from rag_fabrica.aplicacao.gestao.catalogo import ListarRepositorios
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
from rag_fabrica.aplicacao.gestao.inventario import (
    ExportarInventarioCsv,
    ExportarRamosCsv,
    ListarInventario,
)
from rag_fabrica.aplicacao.gestao.jobs import ListarJobs, PainelDaIngestao, SolicitarIngestao, SolicitarInventario
from rag_fabrica.aplicacao.gestao.painel import PainelDeUso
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
from rag_fabrica.aplicacao.gestao.sincronizacao import (
    ConfigurarAgenda,
    SincronizarAgora,
    UltimasSincronizacoes,
    VerAgenda,
)
from rag_fabrica.aplicacao.perfil.modelos import DefinirModelos, MapaDeModelos, SemearModelos
from rag_fabrica.aplicacao.perfil.parametros import (
    ConfiguracaoResposta,
    CriarVersaoPerfil,
    DefinirConfiguracao,
    SemearPerfil,
    parametros_iniciais,
)
from rag_fabrica.aplicacao.resposta.responder import Responder
from rag_fabrica.composicao import factories
from rag_fabrica.composicao.login import ID_LOCAL, validar_login
from rag_fabrica.composicao.settings import Configuracao, ConfiguracaoInvalida, ModoLogin
from rag_fabrica.dominio import Papel
from rag_fabrica.dominio.resposta.agentes import ModoResposta

# O dia do painel de uso é o de Araquari; o banco grava em UTC (SPEC-013).
FUSO = ZoneInfo("America/Sao_Paulo")


@dataclass(frozen=True)
class ServicosApp:
    """O que a interface pode chamar: só casos de uso (RNF01)."""

    responder: Responder
    listar_repositorios: ListarRepositorios
    org: str | None
    listar_projetos: ListarProjetos
    escopo_do_projeto: EscopoDoProjeto
    criar_projeto: CriarProjeto
    renomear_projeto: RenomearProjeto
    definir_acesso_projeto: DefinirAcessoProjeto
    remover_projeto: RemoverProjeto
    associar_repositorios: AssociarRepositorios
    listar_inventario: ListarInventario
    exportar_inventario_csv: ExportarInventarioCsv
    exportar_ramos_csv: ExportarRamosCsv
    solicitar_inventario: SolicitarInventario
    solicitar_ingestao: SolicitarIngestao
    listar_jobs: ListarJobs
    painel_da_ingestao: PainelDaIngestao
    estado_dos_repositorios: EstadoDosRepositorios
    solicitar_sincronizacao: SolicitarSincronizacao
    ver_agenda: VerAgenda
    configurar_agenda: ConfigurarAgenda
    sincronizar_agora: SincronizarAgora
    ultimas_sincronizacoes: UltimasSincronizacoes
    solicitar_reindexacao: SolicitarReindexacao
    solicitar_remocao: SolicitarRemocao
    pausar_repositorio: PausarRepositorio
    criar_versao_perfil: CriarVersaoPerfil
    mapa_de_modelos: MapaDeModelos
    definir_modelos: DefinirModelos
    configuracao_da_resposta: ConfiguracaoResposta
    definir_configuracao: DefinirConfiguracao
    iniciar_conversa: IniciarConversa
    listar_conversas: ListarConversas
    abrir_conversa: AbrirConversa
    perguntar: Perguntar
    avaliar_resposta: AvaliarResposta
    feedback_da_conversa: FeedbackDaConversa
    compartilhar_conversa: CompartilharConversa
    revogar_compartilhamento: RevogarCompartilhamento
    compartilhamento_da_conversa: CompartilhamentoDaConversa
    abrir_compartilhada: AbrirCompartilhada
    continuar_compartilhada: ContinuarCompartilhada
    painel_de_uso: PainelDeUso
    modo_login: ModoLogin
    entrar: Entrar
    registrar_consentimento: RegistrarConsentimento
    listar_usuarios: ListarUsuarios
    salvar_usuario: SalvarUsuario
    enviar_documento: EnviarDocumento
    vincular_documento: VincularDocumento
    desvincular_documento: DesvincularDocumento
    listar_documentos: ListarDocumentos
    reindexar_documento: ReindexarDocumento
    abrir_documento: AbrirDocumento
    baixar_original: BaixarOriginal
    editar_descricao: EditarDescricao
    enviar_versao: EnviarVersao
    solicitar_remocao_documento: SolicitarRemocaoDocumento


@dataclass(frozen=True)
class _Base:
    """Os adaptadores que as montagens por área dividem."""

    catalogo: CatalogoSqlite
    fila: FilaSqlite
    agenda: AgendaSqlite
    relogio: RelogioSistema
    perfis: PerfisSqlite
    usuarios: UsuariosSqlite
    pseudonimizador: PseudonimizadorHmac
    conversas: ConversasSqlite
    compartilhamentos: CompartilhamentosSqlite
    feedbacks: FeedbacksSqlite
    documentos: DocumentosSqlite
    armazem: ArmazemEmDisco
    gemini: GeradorGemini
    provedores: ProvedoresConfigurados


def montar_app(config: Configuracao) -> ServicosApp:
    if not config.sal_pseudonimo:
        raise ConfiguracaoInvalida("Defina RAG_SAL_PSEUDONIMO no .env (veja o .env.example)")
    base = _montar_base(config)
    SemearModelos(base.perfis, base.relogio)(config.modelos)
    responder = _montar_responder(config, base)
    return ServicosApp(
        responder=responder,
        org=config.github_org,
        modo_login=config.modo_login,
        **_projetos(base),
        **_ingestao(config, base),
        **_perfil(base),
        **_chat(base, responder),
        **_contas(base),
        **_documentos(base),
    )


def _montar_base(config: Configuracao) -> _Base:
    """Cria os adaptadores na ordem de sempre; o perfil e os admins semeiam o banco."""
    gemini = factories.gerador_gemini(config)
    catalogo = factories.catalogo(config)
    fila = factories.fila(config)
    agenda = AgendaSqlite(config.dir_dados / "catalogo.db")
    relogio = RelogioSistema()
    perfis = _perfis(config, relogio)
    usuarios = _usuarios(config, relogio)
    return _Base(
        catalogo=catalogo,
        fila=fila,
        agenda=agenda,
        relogio=relogio,
        perfis=perfis,
        usuarios=usuarios,
        pseudonimizador=PseudonimizadorHmac(config.sal_pseudonimo),
        conversas=ConversasSqlite(config.dir_dados / "catalogo.db"),
        compartilhamentos=CompartilhamentosSqlite(config.dir_dados / "catalogo.db"),
        feedbacks=FeedbacksSqlite(config.dir_dados / "catalogo.db"),
        documentos=factories.documentos(config),
        armazem=factories.armazem(config),
        gemini=gemini,
        provedores=factories.provedores(config, gemini),
    )


def _perfis(config: Configuracao, relogio: RelogioSistema) -> PerfisSqlite:
    """Semeia a versão 1 do perfil com o modelo do `.env`, se ainda não há perfil."""
    perfis = PerfisSqlite(config.dir_dados / "catalogo.db")
    if perfis.ativo() is None:
        if not config.modelo_gerador:
            raise ConfiguracaoInvalida("Defina GEMINI_MODELO_GERADOR no .env (veja o .env.example)")
        SemearPerfil(perfis, relogio)(parametros_iniciais(config.modelo_gerador))
    return perfis


def _usuarios(config: Configuracao, relogio: RelogioSistema) -> UsuariosSqlite:
    """Libera os admins do `.env` e confere que o sistema tem algum admin ativo."""
    usuarios = UsuariosSqlite(config.dir_dados / "catalogo.db")
    if config.modo_login is ModoLogin.LOCAL:
        SemearAdmins(usuarios, relogio)([ID_LOCAL])
        return usuarios
    validar_login(config)
    SemearAdmins(usuarios, relogio)(config.admins)
    if not any(u.papel is Papel.ADMIN and u.ativo for u in usuarios.listar()):
        raise ConfiguracaoInvalida("Defina RAG_ADMINS no .env com o e-mail de ao menos um admin")
    return usuarios


def _montar_responder(config: Configuracao, base: _Base) -> Responder:
    return Responder(
        embedder=factories.embedder(config),
        indice=IndiceChroma(config.dir_dados / "chroma"),
        gerador=base.gemini,
        catalogo=base.catalogo,
        relogio=base.relogio,
        perfis=base.perfis,
        pseudonimizador=base.pseudonimizador,
        # A flag troca o modo sem outra mudança de código; a avaliação herda o mesmo (RF19).
        modo=ModoResposta.MULTIAGENTE if config.modo_multiagente else ModoResposta.SIMPLES,
        provedores=base.provedores,
    )


def _projetos(base: _Base) -> dict[str, Any]:
    catalogo = base.catalogo
    return {
        "listar_repositorios": ListarRepositorios(catalogo),
        "listar_projetos": ListarProjetos(catalogo),
        "escopo_do_projeto": EscopoDoProjeto(catalogo),
        "criar_projeto": CriarProjeto(catalogo, base.relogio),
        "renomear_projeto": RenomearProjeto(catalogo),
        "definir_acesso_projeto": DefinirAcessoProjeto(catalogo, base.usuarios),
        "remover_projeto": RemoverProjeto(catalogo),
        "associar_repositorios": AssociarRepositorios(catalogo),
    }


def _ingestao(config: Configuracao, base: _Base) -> dict[str, Any]:
    """O que o admin opera: inventário, fila, sincronização, reindexação e remoção."""
    catalogo, fila, relogio = base.catalogo, base.fila, base.relogio
    return {
        "listar_inventario": ListarInventario(catalogo),
        "exportar_inventario_csv": ExportarInventarioCsv(catalogo),
        "exportar_ramos_csv": ExportarRamosCsv(catalogo),
        "solicitar_inventario": SolicitarInventario(fila, relogio, config.github_org),
        "solicitar_ingestao": SolicitarIngestao(fila, relogio, catalogo),
        "listar_jobs": ListarJobs(fila),
        "painel_da_ingestao": PainelDaIngestao(
            fila,
            relogio,
            ingestoes_simultaneas=config.ingestoes_simultaneas,
            fila_maxima=config.fila_maxima,
            memoria_maxima_mb=config.worker_memoria_max_mb,
        ),
        "estado_dos_repositorios": EstadoDosRepositorios(catalogo, fila),
        "solicitar_sincronizacao": SolicitarSincronizacao(catalogo, fila, relogio),
        "ver_agenda": VerAgenda(base.agenda),
        "configurar_agenda": ConfigurarAgenda(base.agenda, relogio),
        "sincronizar_agora": SincronizarAgora(catalogo, fila, relogio),
        "ultimas_sincronizacoes": UltimasSincronizacoes(fila),
        "solicitar_reindexacao": SolicitarReindexacao(catalogo, fila, relogio),
        "solicitar_remocao": SolicitarRemocao(catalogo, fila, relogio),
        "pausar_repositorio": PausarRepositorio(catalogo),
        "painel_de_uso": PainelDeUso(catalogo, relogio, FUSO),
    }


def _perfil(base: _Base) -> dict[str, Any]:
    perfis, provedores, relogio = base.perfis, base.provedores, base.relogio
    return {
        "criar_versao_perfil": CriarVersaoPerfil(perfis, relogio),
        "mapa_de_modelos": MapaDeModelos(perfis, provedores),
        "definir_modelos": DefinirModelos(perfis, provedores, relogio),
        "configuracao_da_resposta": ConfiguracaoResposta(perfis, provedores),
        "definir_configuracao": DefinirConfiguracao(perfis, relogio),
    }


def _chat(base: _Base, responder: Responder) -> dict[str, Any]:
    conversas, catalogo, pseudonimizador, relogio = base.conversas, base.catalogo, base.pseudonimizador, base.relogio
    return {
        "iniciar_conversa": IniciarConversa(conversas, catalogo, pseudonimizador, relogio),
        "listar_conversas": ListarConversas(conversas, pseudonimizador),
        "abrir_conversa": AbrirConversa(conversas, catalogo, pseudonimizador),
        "perguntar": Perguntar(conversas, catalogo, responder, pseudonimizador, relogio, base.documentos),
        "avaliar_resposta": AvaliarResposta(base.feedbacks, pseudonimizador, relogio),
        "feedback_da_conversa": FeedbackDaConversa(base.feedbacks, conversas, pseudonimizador),
        **_compartilhamento(base),
    }


def _compartilhamento(base: _Base) -> dict[str, Any]:
    conversas, links, catalogo = base.conversas, base.compartilhamentos, base.catalogo
    pseudonimizador, relogio = base.pseudonimizador, base.relogio
    return {
        "compartilhar_conversa": CompartilharConversa(conversas, links, catalogo, pseudonimizador, relogio),
        "revogar_compartilhamento": RevogarCompartilhamento(conversas, links, pseudonimizador, relogio),
        "compartilhamento_da_conversa": CompartilhamentoDaConversa(conversas, links, pseudonimizador),
        "abrir_compartilhada": AbrirCompartilhada(conversas, links, catalogo),
        "continuar_compartilhada": ContinuarCompartilhada(conversas, links, catalogo, pseudonimizador, relogio),
    }


def _contas(base: _Base) -> dict[str, Any]:
    return {
        "entrar": Entrar(base.usuarios),
        "registrar_consentimento": RegistrarConsentimento(base.usuarios, base.relogio),
        "listar_usuarios": ListarUsuarios(base.usuarios),
        "salvar_usuario": SalvarUsuario(base.usuarios, base.relogio),
    }


def _documentos(base: _Base) -> dict[str, Any]:
    documentos, armazem, fila, relogio = base.documentos, base.armazem, base.fila, base.relogio
    return {
        "enviar_documento": EnviarDocumento(documentos, armazem, fila, base.catalogo, relogio),
        "vincular_documento": VincularDocumento(documentos, base.catalogo),
        "desvincular_documento": DesvincularDocumento(documentos),
        "listar_documentos": ListarDocumentos(documentos, fila),
        "reindexar_documento": ReindexarDocumento(documentos, fila, relogio),
        "abrir_documento": AbrirDocumento(documentos, armazem, base.catalogo),
        "baixar_original": BaixarOriginal(documentos, armazem),
        "editar_descricao": EditarDescricao(documentos, fila, relogio),
        "enviar_versao": EnviarVersao(documentos, armazem, fila, relogio),
        "solicitar_remocao_documento": SolicitarRemocaoDocumento(documentos, fila, relogio),
    }
