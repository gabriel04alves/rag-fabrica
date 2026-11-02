from dataclasses import replace
from datetime import UTC, datetime

from rag_fabrica.dominio import (
    CLASSES_DE_DOCUMENTO,
    DESCRICAO_MAXIMA,
    ORIGEM_DOCUMENTOS,
    Chunk,
    ClasseAtivo,
    Documento,
    FormatoDocumento,
    Parte,
    Repositorio,
    TipoFonte,
    TipoJob,
)

QUANDO = datetime(2026, 10, 21, tzinfo=UTC)


def _chunk_de_documento(parte: int = 3, rotulo: str = "p. 3") -> Chunk:
    return Chunk(
        repositorio=None,
        caminho="Manual.pdf",
        classe=ClasseAtivo.REUNIOES,
        sha="",
        linha_inicial=1,
        linha_final=12,
        texto="Ata da reunião",
        hash_ativo="h",
        tipo_fonte=TipoFonte.DOCUMENTO,
        documento_id=7,
        documento="Manual.pdf",
        parte=parte,
        rotulo_parte=rotulo,
    )


def test_classes_de_documento_sao_a2_e_a4_adr_0022():
    assert CLASSES_DE_DOCUMENTO == (ClasseAtivo.DOCUMENTACAO, ClasseAtivo.REUNIOES)


def test_tipo_de_job_e_de_fonte_do_documento():
    assert TipoJob("documento") is TipoJob.DOCUMENTO
    assert TipoFonte("documento") is TipoFonte.DOCUMENTO
    assert not TipoFonte.DOCUMENTO.e_arquivo


def test_formato_tem_extensao():
    assert [f.extensao for f in FormatoDocumento] == [".pdf", ".docx", ".md"]


def test_rotulo_da_parte_pagina_secao_ou_numero():
    assert Parte(5, "texto", pagina=5).rotulo == "p. 5"
    assert Parte(2, "texto", titulo="Instalação").rotulo == "seção Instalação"
    assert Parte(1, "texto").rotulo == ""


def test_documento_indexado_so_com_a_collection():
    enviado = datetime(2026, 10, 21, tzinfo=UTC)
    documento = Documento(1, "a.md", FormatoDocumento.MARKDOWN, ClasseAtivo.DOCUMENTACAO, "h", 10, enviado)
    assert not documento.indexado
    assert replace(documento, colecao="documentos__x__y", indexado_em=enviado).indexado


def test_fonte_de_documento_cita_nome_e_pagina_com_link_do_app():
    fonte = _chunk_de_documento().fonte()
    assert fonte.repositorio is None
    assert fonte.rotulo() == "Manual.pdf, p. 3"
    assert fonte.permalink() == "documento?id=7&parte=3"
    assert fonte.origem == ORIGEM_DOCUMENTOS


def test_fonte_de_documento_sem_rotulo_mostra_so_o_nome():
    assert _chunk_de_documento(parte=1, rotulo="").fonte().rotulo() == "Manual.pdf"


def test_chunk_de_documento_tem_id_e_origem_proprios():
    chunk = _chunk_de_documento()
    assert chunk.id == "doc-7:3:1-12"
    assert chunk.origem == ORIGEM_DOCUMENTOS


def test_chunk_de_repositorio_continua_com_a_origem_do_repositorio():
    chunk = Chunk(
        repositorio=Repositorio("fabrica", "portal"),
        caminho="a.py",
        classe=ClasseAtivo.CODIGO,
        sha="s",
        linha_inicial=1,
        linha_final=2,
        texto="x",
        hash_ativo="h",
        tipo_fonte=TipoFonte.CODIGO,
    )
    assert chunk.origem == "fabrica/portal"
    assert chunk.fonte().origem == "fabrica/portal"
    assert chunk.id == "a.py:1-2"


def test_documento_comeca_na_versao_1_sem_descricao():
    documento = Documento(1, "a.md", FormatoDocumento.MARKDOWN, ClasseAtivo.DOCUMENTACAO, "h", 10, QUANDO)
    assert (documento.versao, documento.descricao) == (1, "")
    assert DESCRICAO_MAXIMA == 500
    assert TipoJob("remocao_documento") is TipoJob.REMOCAO_DOCUMENTO


def test_versao_do_documento_vai_no_chunk_e_no_id():
    chunk = replace(_chunk_de_documento(), documento_versao=2)
    assert chunk.documento_versao == 2
    assert chunk.id == "doc-7:3:1-12"  # a versão troca os chunks; o id não precisa dela
