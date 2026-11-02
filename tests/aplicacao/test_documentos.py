"""Casos de uso dos documentos enviados pelo admin (RF04, RF11, RF15, SPEC-016)."""

import hashlib

import pytest

from rag_fabrica.aplicacao.gestao.documentos import (
    TAMANHO_MAXIMO,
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
    formato_do_arquivo,
)
from rag_fabrica.dominio import (
    AcessoNegado,
    ClasseAtivo,
    FormatoDocumento,
    FormatoRecusado,
    Papel,
    Parte,
    StatusJob,
    TipoJob,
    Usuario,
    Visibilidade,
)
from tests import fakes
from tests.adaptadores.test_documentos import docx, pdf

ADMIN = Usuario("admin@ifc.edu.br", Papel.ADMIN)
USUARIO = Usuario("bolsista@ifc.edu.br", Papel.USUARIO)


class Ambiente:
    def __init__(self):
        self.documentos = fakes.DocumentosFalsos()
        self.armazem = fakes.ArmazemFalso()
        self.fila = fakes.FilaFalsa()
        self.catalogo = fakes.CatalogoFalso()
        self.relogio = fakes.RelogioFalso()
        self.portal = self.catalogo.criar_projeto("Portal", self.relogio.agora())
        self.news = self.catalogo.criar_projeto("News", self.relogio.agora())
        self.enviar = EnviarDocumento(self.documentos, self.armazem, self.fila, self.catalogo, self.relogio)


@pytest.fixture
def amb() -> Ambiente:
    return Ambiente()


@pytest.mark.parametrize(
    ("nome", "conteudo", "formato"),
    [
        ("Manual.pdf", pdf("texto"), FormatoDocumento.PDF),
        ("Guia.DOCX", docx(("texto", None)), FormatoDocumento.DOCX),
        ("README.md", "# Título".encode(), FormatoDocumento.MARKDOWN),
        ("notas.markdown", b"texto", FormatoDocumento.MARKDOWN),
    ],
)
def test_formatos_aceitos(nome, conteudo, formato):
    assert formato_do_arquivo(nome, conteudo) is formato


@pytest.mark.parametrize(
    ("nome", "conteudo", "mensagem"),
    [
        ("notas.txt", b"texto", "Formato não aceito"),
        ("planilha.xlsx", b"PK\x03\x04", "Formato não aceito"),
        ("Manual.pdf", b"nao e pdf", "não é um PDF"),
        ("Guia.docx", b"PK\x03\x04 nao e zip", "não é um DOCX"),
        ("README.md", "ação".encode("latin-1"), "UTF-8"),
        ("vazio.md", b"", "vazio"),
    ],
)
def test_formatos_recusados_com_mensagem_clara(nome, conteudo, mensagem):
    with pytest.raises(FormatoRecusado, match=mensagem):
        formato_do_arquivo(nome, conteudo)


def test_arquivo_acima_do_limite_e_recusado():
    with pytest.raises(FormatoRecusado, match="20 MB"):
        formato_do_arquivo("grande.md", b"x" * (TAMANHO_MAXIMO + 1))


def test_envio_guarda_o_original_registra_vincula_e_enfileira(amb):
    conteudo = pdf("Arquitetura")
    envio = amb.enviar(ADMIN, amb.portal.id, "docs/Manual.pdf", conteudo, ClasseAtivo.DOCUMENTACAO)

    documento = envio.documento
    assert envio.novo
    assert (documento.nome, documento.formato, documento.classe) == (
        "Manual.pdf",
        FormatoDocumento.PDF,
        ClasseAtivo.DOCUMENTACAO,
    )
    assert documento.hash == hashlib.sha256(conteudo).hexdigest()
    assert amb.armazem.originais[(documento.hash, FormatoDocumento.PDF)] == conteudo
    assert amb.documentos.obter(documento.id).projetos == (amb.portal.id,)
    assert (envio.job.tipo, envio.job.parametros, envio.job.solicitado_por) == (
        TipoJob.DOCUMENTO,
        {"documento_id": documento.id},
        ADMIN.id,
    )


def test_envio_aceita_atas_e_planos_a4(amb):
    envio = amb.enviar(ADMIN, amb.portal.id, "Ata.md", b"# Ata", ClasseAtivo.REUNIOES)
    assert envio.documento.classe is ClasseAtivo.REUNIOES


@pytest.mark.parametrize("classe", [ClasseAtivo.CODIGO, ClasseAtivo.RACIOCINIO, ClasseAtivo.AUTORIA])
def test_envio_recusa_classe_fora_de_a2_e_a4(amb, classe):
    with pytest.raises(ValueError, match="classe"):
        amb.enviar(ADMIN, amb.portal.id, "Ata.md", b"# Ata", classe)
    assert not amb.documentos.documentos and not amb.fila.jobs


def test_envio_repetido_guarda_uma_vez_e_so_vincula(amb):
    primeiro = amb.enviar(ADMIN, amb.portal.id, "Manual.md", b"texto", ClasseAtivo.DOCUMENTACAO)
    segundo = amb.enviar(ADMIN, amb.news.id, "Copia.md", b"texto", ClasseAtivo.REUNIOES)

    assert not segundo.novo and segundo.job is None
    assert segundo.documento.id == primeiro.documento.id
    assert len(amb.documentos.documentos) == 1 and len(amb.fila.jobs) == 1
    assert amb.documentos.obter(primeiro.documento.id).projetos == (amb.portal.id, amb.news.id)
    assert amb.documentos.obter(primeiro.documento.id).nome == "Manual.md"


def test_envio_recusa_projeto_inexistente(amb):
    with pytest.raises(ValueError, match="Projeto"):
        amb.enviar(ADMIN, 99, "a.md", b"x", ClasseAtivo.DOCUMENTACAO)


def test_vincular_e_desvincular_varios_de_uma_vez(amb):
    a = amb.enviar(ADMIN, amb.portal.id, "a.md", b"x", ClasseAtivo.DOCUMENTACAO).documento
    b = amb.enviar(ADMIN, amb.portal.id, "b.md", b"y", ClasseAtivo.DOCUMENTACAO).documento
    VincularDocumento(amb.documentos, amb.catalogo)(ADMIN, amb.news.id, [a.id, b.id])
    assert [d.nome for d in amb.documentos.listar(amb.news.id)] == ["a.md", "b.md"]
    DesvincularDocumento(amb.documentos)(ADMIN, amb.portal.id, [a.id, b.id])
    assert amb.documentos.listar(amb.portal.id) == []


def test_vincular_recusa_documento_ou_projeto_inexistente(amb):
    vincular = VincularDocumento(amb.documentos, amb.catalogo)
    envio = amb.enviar(ADMIN, amb.portal.id, "a.md", b"x", ClasseAtivo.DOCUMENTACAO)
    with pytest.raises(ValueError, match="Documento"):
        vincular(ADMIN, amb.news.id, [envio.documento.id, 99])
    assert amb.documentos.listar(amb.news.id) == []  # nada vinculado com um id inválido
    with pytest.raises(ValueError, match="Projeto"):
        vincular(ADMIN, 99, [envio.documento.id])


def test_listar_traz_o_ultimo_job_de_cada_documento(amb):
    envio = amb.enviar(ADMIN, amb.portal.id, "a.md", b"x", ClasseAtivo.DOCUMENTACAO)
    amb.enviar(ADMIN, amb.news.id, "b.md", b"y", ClasseAtivo.DOCUMENTACAO)
    amb.fila.falhar(envio.job.id, "PDF sem camada de texto", amb.relogio.agora())

    [estado] = ListarDocumentos(amb.documentos, amb.fila)(ADMIN, amb.portal.id)

    assert estado.documento.nome == "a.md"
    assert estado.erro == "PDF sem camada de texto"
    assert not estado.ocupado
    assert len(ListarDocumentos(amb.documentos, amb.fila)(ADMIN)) == 2


def test_reindexar_reenfileira_e_recusa_com_job_ativo(amb):
    envio = amb.enviar(ADMIN, amb.portal.id, "a.md", b"x", ClasseAtivo.DOCUMENTACAO)
    reindexar = ReindexarDocumento(amb.documentos, amb.fila, amb.relogio)
    with pytest.raises(ValueError, match="fila"):
        reindexar(ADMIN, envio.documento.id)
    amb.fila.falhar(envio.job.id, "erro", amb.relogio.agora())
    job = reindexar(ADMIN, envio.documento.id)
    assert job.parametros == {"documento_id": envio.documento.id}
    assert job.status is StatusJob.PENDENTE


def test_abrir_documento_traz_as_partes_mascaradas(amb):
    envio = amb.enviar(ADMIN, amb.portal.id, "a.pdf", pdf("x"), ClasseAtivo.DOCUMENTACAO)
    partes = [Parte(1, "senha [segredo removido]", pagina=1)]
    amb.armazem.guardar_partes(envio.documento.hash, partes)

    documento, lidas = AbrirDocumento(amb.documentos, amb.armazem, amb.catalogo)(USUARIO, envio.documento.id)

    assert documento.id == envio.documento.id and lidas == partes


def test_abrir_documento_fora_de_projeto_so_para_admin(amb):
    envio = amb.enviar(ADMIN, amb.portal.id, "a.md", b"x", ClasseAtivo.DOCUMENTACAO)
    DesvincularDocumento(amb.documentos)(ADMIN, amb.portal.id, [envio.documento.id])
    abrir = AbrirDocumento(amb.documentos, amb.armazem, amb.catalogo)
    with pytest.raises(ValueError, match="não existe"):
        abrir(USUARIO, envio.documento.id)
    assert abrir(ADMIN, envio.documento.id)[0].id == envio.documento.id
    with pytest.raises(ValueError, match="não existe"):
        abrir(USUARIO, 99)


def test_abrir_documento_so_de_projeto_permitido(amb):
    """Pendência da revisão da SPEC-016: o projeto restrito vale também na citação."""
    envio = amb.enviar(ADMIN, amb.portal.id, "a.md", b"x", ClasseAtivo.DOCUMENTACAO)
    amb.catalogo.definir_acesso(amb.portal.id, Visibilidade.RESTRITO, ["outro@ifc.edu.br"])
    abrir = AbrirDocumento(amb.documentos, amb.armazem, amb.catalogo)
    with pytest.raises(ValueError, match="não existe"):
        abrir(USUARIO, envio.documento.id)
    assert abrir(ADMIN, envio.documento.id)[0].id == envio.documento.id
    # Vinculado também a um projeto aberto, abre pelo aberto.
    VincularDocumento(amb.documentos, amb.catalogo)(ADMIN, amb.news.id, [envio.documento.id])
    assert abrir(USUARIO, envio.documento.id)[0].id == envio.documento.id
    amb.catalogo.definir_acesso(amb.portal.id, Visibilidade.RESTRITO, [USUARIO.id])
    DesvincularDocumento(amb.documentos)(ADMIN, amb.news.id, [envio.documento.id])
    assert abrir(USUARIO, envio.documento.id)[0].id == envio.documento.id


def test_baixar_original_so_admin(amb):
    envio = amb.enviar(ADMIN, amb.portal.id, "a.md", b"senha=123", ClasseAtivo.DOCUMENTACAO)
    baixar = BaixarOriginal(amb.documentos, amb.armazem)
    assert baixar(ADMIN, envio.documento.id) == b"senha=123"
    with pytest.raises(AcessoNegado):
        baixar(USUARIO, envio.documento.id)


def test_casos_de_admin_conferem_o_papel_no_nucleo(amb):
    envio = amb.enviar(ADMIN, amb.portal.id, "a.md", b"x", ClasseAtivo.DOCUMENTACAO)
    chamadas = [
        lambda: amb.enviar(USUARIO, amb.portal.id, "b.md", b"y", ClasseAtivo.DOCUMENTACAO),
        lambda: VincularDocumento(amb.documentos, amb.catalogo)(USUARIO, amb.news.id, [envio.documento.id]),
        lambda: DesvincularDocumento(amb.documentos)(USUARIO, amb.portal.id, [envio.documento.id]),
        lambda: EditarDescricao(amb.documentos, amb.fila, amb.relogio)(USUARIO, envio.documento.id, "x"),
        lambda: EnviarVersao(amb.documentos, amb.armazem, amb.fila, amb.relogio)(
            USUARIO, envio.documento.id, "a.md", b"novo"
        ),
        lambda: SolicitarRemocaoDocumento(amb.documentos, amb.fila, amb.relogio)(USUARIO, envio.documento.id),
        lambda: ListarDocumentos(amb.documentos, amb.fila)(USUARIO, amb.portal.id),
        lambda: ReindexarDocumento(amb.documentos, amb.fila, amb.relogio)(USUARIO, envio.documento.id),
    ]
    for chamada in chamadas:
        with pytest.raises(AcessoNegado):
            chamada()
    assert len(amb.documentos.documentos) == 1
    assert amb.documentos.obter(envio.documento.id).projetos == (amb.portal.id,)


TOKEN = "ghp_" + "a1B2" * 9


def test_envio_com_descricao_mascarada(amb):
    envio = amb.enviar(
        ADMIN, amb.portal.id, "a.md", b"x", ClasseAtivo.DOCUMENTACAO, descricao=f"  Plano do deploy {TOKEN} "
    )
    assert envio.documento.descricao == "Plano do deploy [segredo removido]"


def test_descricao_longa_demais_e_recusada(amb):
    with pytest.raises(ValueError, match="500"):
        amb.enviar(ADMIN, amb.portal.id, "a.md", b"x", ClasseAtivo.DOCUMENTACAO, descricao="x" * 501)
    assert not amb.documentos.documentos


def test_editar_descricao_reindexa(amb):
    envio = amb.enviar(ADMIN, amb.portal.id, "a.md", b"x", ClasseAtivo.DOCUMENTACAO)
    editar = EditarDescricao(amb.documentos, amb.fila, amb.relogio)
    # O job do envio ainda está pendente: ele já lê a descrição nova.
    assert editar(ADMIN, envio.documento.id, "Guia do servidor") is None
    assert amb.documentos.obter(envio.documento.id).descricao == "Guia do servidor"
    amb.fila.concluir(envio.job.id, {}, amb.relogio.agora())
    job = editar(ADMIN, envio.documento.id, "")
    assert job.tipo is TipoJob.DOCUMENTO and job.parametros == {"documento_id": envio.documento.id}
    assert amb.documentos.obter(envio.documento.id).descricao == ""


def test_versao_nova_guarda_o_original_e_reindexa(amb):
    envio = amb.enviar(ADMIN, amb.portal.id, "Manual.md", b"velho", ClasseAtivo.DOCUMENTACAO)
    amb.fila.concluir(envio.job.id, {}, amb.relogio.agora())

    nova = EnviarVersao(amb.documentos, amb.armazem, amb.fila, amb.relogio)(
        ADMIN, envio.documento.id, "Manual-v2.pdf", pdf("novo")
    )

    documento = nova.documento
    assert (documento.id, documento.nome, documento.versao, documento.formato) == (
        envio.documento.id,
        "Manual.md",
        2,
        FormatoDocumento.PDF,
    )
    assert documento.projetos == (amb.portal.id,)
    assert amb.armazem.originais[(documento.hash, FormatoDocumento.PDF)] == pdf("novo")
    assert (envio.documento.hash, FormatoDocumento.MARKDOWN) in amb.armazem.originais  # a anterior fica
    assert nova.job.tipo is TipoJob.DOCUMENTO
    assert [v.versao for v in amb.documentos.versoes(documento.id)] == [1, 2]


def test_versao_igual_a_atual_ou_de_outro_documento_e_recusada(amb):
    a = amb.enviar(ADMIN, amb.portal.id, "a.md", b"x", ClasseAtivo.DOCUMENTACAO).documento
    amb.enviar(ADMIN, amb.portal.id, "b.md", b"y", ClasseAtivo.DOCUMENTACAO)
    enviar = EnviarVersao(amb.documentos, amb.armazem, amb.fila, amb.relogio)
    with pytest.raises(ValueError, match="igual à versão atual"):
        enviar(ADMIN, a.id, "a.md", b"x")
    with pytest.raises(ValueError, match="b.md"):
        enviar(ADMIN, a.id, "a.md", b"y")
    with pytest.raises(FormatoRecusado):
        enviar(ADMIN, a.id, "a.txt", b"z")
    assert amb.documentos.obter(a.id).versao == 1


def test_remocao_vai_para_a_fila_e_recusa_com_job_ativo(amb):
    envio = amb.enviar(ADMIN, amb.portal.id, "a.md", b"x", ClasseAtivo.DOCUMENTACAO)
    remover = SolicitarRemocaoDocumento(amb.documentos, amb.fila, amb.relogio)
    with pytest.raises(ValueError, match="fila"):
        remover(ADMIN, envio.documento.id)
    amb.fila.concluir(envio.job.id, {}, amb.relogio.agora())
    job = remover(ADMIN, envio.documento.id)
    assert (job.tipo, job.parametros) == (TipoJob.REMOCAO_DOCUMENTO, {"documento_id": envio.documento.id})
    [estado] = ListarDocumentos(amb.documentos, amb.fila)(ADMIN, amb.portal.id)
    assert estado.removendo
    with pytest.raises(ValueError, match="removido"):
        EnviarVersao(amb.documentos, amb.armazem, amb.fila, amb.relogio)(ADMIN, envio.documento.id, "a.md", b"z")
