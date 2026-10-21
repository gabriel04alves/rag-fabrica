"""Documentos enviados e seus vínculos no SQLite (RF04, SPEC-016)."""

import json
import sqlite3
from datetime import UTC, datetime

import pytest

from rag_fabrica import portas
from rag_fabrica.adaptadores.sqlite import CatalogoSqlite, ConversasSqlite, DocumentosSqlite
from rag_fabrica.dominio import (
    ClasseAtivo,
    Consulta,
    FormatoDocumento,
    Mensagem,
    PapelMensagem,
    Resposta,
    Trecho,
)
from tests import fakes

INSTANTE = datetime(2026, 10, 21, 12, 0, tzinfo=UTC)


@pytest.fixture
def caminho(tmp_path):
    return tmp_path / "catalogo.db"


def _registrar(documentos, hash="h1", nome="Manual.pdf", classe=ClasseAtivo.DOCUMENTACAO):
    return documentos.registrar(nome, FormatoDocumento.PDF, classe, hash, 1234, INSTANTE)


def test_cumpre_a_porta(caminho):
    assert isinstance(DocumentosSqlite(caminho), portas.Documentos)


def test_registrar_obter_e_por_hash(caminho):
    documentos = DocumentosSqlite(caminho)
    registrado = _registrar(documentos)
    assert documentos.obter(registrado.id) == registrado
    assert documentos.por_hash("h1") == registrado
    assert documentos.por_hash("outro") is None
    assert documentos.obter(99) is None
    assert not registrado.indexado and registrado.projetos == ()


def test_hash_repetido_e_recusado(caminho):
    documentos = DocumentosSqlite(caminho)
    _registrar(documentos)
    with pytest.raises(ValueError, match="hash"):
        _registrar(documentos, nome="Copia.pdf")


def test_classe_fora_de_a2_e_a4_e_recusada_pelo_banco(caminho):
    documentos = DocumentosSqlite(caminho)
    with pytest.raises(sqlite3.IntegrityError):
        _registrar(documentos, classe=ClasseAtivo.CODIGO)


def test_vinculos_com_varios_projetos_e_listagem_por_projeto(caminho):
    catalogo = CatalogoSqlite(caminho)
    portal = catalogo.criar_projeto("Portal", INSTANTE)
    news = catalogo.criar_projeto("News", INSTANTE)
    documentos = DocumentosSqlite(caminho)
    manual = _registrar(documentos)
    ata = _registrar(documentos, "h2", "Ata.md", ClasseAtivo.REUNIOES)

    documentos.vincular(manual.id, portal.id)
    documentos.vincular(manual.id, portal.id)  # repetido não duplica
    documentos.vincular(manual.id, news.id)
    documentos.vincular(ata.id, news.id)

    assert documentos.obter(manual.id).projetos == (portal.id, news.id)
    assert [d.nome for d in documentos.listar(portal.id)] == ["Manual.pdf"]
    assert [d.nome for d in documentos.listar(news.id)] == ["Ata.md", "Manual.pdf"]
    assert [d.nome for d in documentos.listar()] == ["Ata.md", "Manual.pdf"]

    documentos.desvincular(manual.id, news.id)
    assert [d.nome for d in documentos.listar(news.id)] == ["Ata.md"]


def test_remover_projeto_desfaz_os_vinculos(caminho):
    catalogo = CatalogoSqlite(caminho)
    portal = catalogo.criar_projeto("Portal", INSTANTE)
    documentos = DocumentosSqlite(caminho)
    manual = _registrar(documentos)
    documentos.vincular(manual.id, portal.id)
    catalogo.remover_projeto(portal.id)
    assert documentos.obter(manual.id).projetos == ()


def test_registrar_indexacao(caminho):
    documentos = DocumentosSqlite(caminho)
    manual = _registrar(documentos)
    documentos.registrar_indexacao(manual.id, "documentos__e__j", 4, 9, INSTANTE)
    indexado = documentos.obter(manual.id)
    assert indexado.indexado
    assert (indexado.colecao, indexado.partes, indexado.chunks, indexado.indexado_em) == (
        "documentos__e__j",
        4,
        9,
        INSTANTE,
    )


def test_consulta_grava_o_trecho_de_documento(caminho):
    catalogo = CatalogoSqlite(caminho)
    documento = fakes.chunk_documento(7, "Ata", parte=2, classe=ClasseAtivo.REUNIOES)
    catalogo.registrar_consulta(
        Consulta(
            "pergunta",
            ["fabrica-ifc/portal"],
            [Trecho(documento, 0.2)],
            "m",
            10,
            INSTANTE,
            resposta=Resposta("Resposta [1]", [documento.fonte()]),
        )
    )
    with sqlite3.connect(caminho) as conexao:
        ativos, fontes = conexao.execute("SELECT ativos, fontes FROM consultas").fetchone()
    [ativo] = json.loads(ativos)
    assert ativo["repositorio"] is None
    assert (ativo["documento_id"], ativo["documento"], ativo["parte"]) == (7, "Manual.pdf", 2)
    assert json.loads(fontes)[0]["permalink"] == "documento?id=7&parte=2"
    [registrada] = catalogo.listar_consultas(None)
    assert registrada.classes == frozenset({ClasseAtivo.REUNIOES})


def test_mensagem_guarda_e_le_a_fonte_de_documento(caminho):
    conversas = ConversasSqlite(caminho)
    conversa = conversas.criar("p-1", 1, "Portal", (fakes.REPO,), "t", INSTANTE)
    fonte = fakes.chunk_documento(7, "Ata", parte=2).fonte()
    resposta = Resposta("Resposta [1]", [fonte])
    conversas.acrescentar(conversa.id, [Mensagem(PapelMensagem.ASSISTENTE, resposta.texto, INSTANTE, resposta)])
    [mensagem] = conversas.mensagens(conversa.id)
    assert mensagem.resposta.fontes == [fonte]
