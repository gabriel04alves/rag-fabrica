"""Extrator de texto e armazém em disco dos documentos enviados (RF04)."""

import io
import zipfile

import pytest

from rag_fabrica import portas
from rag_fabrica.adaptadores.documentos import ArmazemEmDisco, ExtratorDocumentos
from rag_fabrica.dominio import FormatoDocumento, FormatoRecusado, Parte


def pdf(*paginas: str) -> bytes:
    """PDF mínimo com uma linha de texto por página, montado à mão."""
    objetos = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"",  # Pages, preenchido depois
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    filhos = []
    for texto in paginas:
        conteudo = f"BT /F1 12 Tf 72 720 Td ({texto}) Tj ET".encode("latin-1") if texto else b""
        objetos.append(b"<< /Length %d >>\nstream\n%s\nendstream" % (len(conteudo), conteudo))
        conteudo_id = len(objetos)
        objetos.append(
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Resources << /Font << /F1 3 0 R >> >> /Contents %d 0 R >>" % conteudo_id
        )
        filhos.append(len(objetos))
    kids = b" ".join(b"%d 0 R" % f for f in filhos)
    objetos[1] = b"<< /Type /Pages /Kids [%s] /Count %d >>" % (kids, len(filhos))
    saida = io.BytesIO()
    saida.write(b"%PDF-1.4\n")
    posicoes = []
    for numero, objeto in enumerate(objetos, start=1):
        posicoes.append(saida.tell())
        saida.write(b"%d 0 obj\n%s\nendobj\n" % (numero, objeto))
    xref = saida.tell()
    saida.write(b"xref\n0 %d\n0000000000 65535 f \n" % (len(objetos) + 1))
    for posicao in posicoes:
        saida.write(b"%010d 00000 n \n" % posicao)
    saida.write(b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objetos) + 1, xref))
    return saida.getvalue()


W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def docx(*paragrafos: tuple[str, str | None]) -> bytes:
    """DOCX com parágrafos (texto, estilo); o estilo `T1` é um título."""
    corpo = "".join(
        "<w:p>"
        + (f'<w:pPr><w:pStyle w:val="{estilo}"/></w:pPr>' if estilo else "")
        + f"<w:r><w:t>{texto}</w:t></w:r></w:p>"
        for texto, estilo in paragrafos
    )
    estilos = (
        f"<w:styles {W}>"
        '<w:style w:styleId="T1"><w:name w:val="heading 1"/></w:style>'
        '<w:style w:styleId="Ttulo2"><w:name w:val="Título 2"/></w:style>'
        '<w:style w:styleId="Normal"><w:name w:val="Normal"/></w:style>'
        "</w:styles>"
    )
    saida = io.BytesIO()
    with zipfile.ZipFile(saida, "w") as arquivo:
        arquivo.writestr("word/document.xml", f"<w:document {W}><w:body>{corpo}</w:body></w:document>")
        arquivo.writestr("word/styles.xml", estilos)
    return saida.getvalue()


@pytest.fixture
def extrator() -> ExtratorDocumentos:
    return ExtratorDocumentos()


def test_cumprem_as_portas(tmp_path, extrator):
    assert isinstance(extrator, portas.Extrator)
    assert isinstance(ArmazemEmDisco(tmp_path), portas.ArmazemDocumentos)


def test_pdf_sai_por_pagina(extrator):
    partes = extrator.extrair(FormatoDocumento.PDF, pdf("Arquitetura do portal", "", "Deploy no servidor"))
    assert [(p.numero, p.pagina) for p in partes] == [(1, 1), (2, 2), (3, 3)]
    assert "Arquitetura do portal" in partes[0].texto
    assert partes[1].texto == ""
    assert partes[2].rotulo == "p. 3"


def test_pdf_ilegivel_e_recusado(extrator):
    with pytest.raises(FormatoRecusado, match="PDF"):
        extrator.extrair(FormatoDocumento.PDF, b"%PDF-1.4\nlixo")


def test_markdown_sai_por_secao(extrator):
    texto = "Introdução solta\n\n# Instalação\nuv sync\n\n## Testes\nuv run pytest\n"
    partes = extrator.extrair(FormatoDocumento.MARKDOWN, texto.encode())
    assert [(p.numero, p.titulo) for p in partes] == [(1, ""), (2, "Instalação"), (3, "Testes")]
    assert partes[1].texto == "# Instalação\nuv sync"
    assert partes[2].rotulo == "seção Testes"


def test_markdown_sem_titulo_e_uma_parte(extrator):
    [parte] = extrator.extrair(FormatoDocumento.MARKDOWN, b"so texto")
    assert (parte.numero, parte.titulo, parte.texto) == (1, "", "so texto")


def test_markdown_ignora_titulo_dentro_de_bloco_de_codigo(extrator):
    texto = "# Uso\n```sh\n# comentario\nrodar\n```\n"
    [parte] = extrator.extrair(FormatoDocumento.MARKDOWN, texto.encode())
    assert parte.titulo == "Uso"


def test_markdown_fora_de_utf8_e_recusado(extrator):
    with pytest.raises(FormatoRecusado, match="UTF-8"):
        extrator.extrair(FormatoDocumento.MARKDOWN, "ação".encode("latin-1"))


def test_docx_sai_por_secao_pelos_estilos_de_titulo(extrator):
    conteudo = docx(
        ("Capa", None),
        ("Visão geral", "T1"),
        ("O portal usa Django.", "Normal"),
        ("Decisões", "Ttulo2"),
        ("Trocamos o banco.", None),
    )
    partes = extrator.extrair(FormatoDocumento.DOCX, conteudo)
    assert [(p.titulo, p.texto) for p in partes] == [
        ("", "Capa"),
        ("Visão geral", "Visão geral\nO portal usa Django."),
        ("Decisões", "Decisões\nTrocamos o banco."),
    ]


def test_docx_invalido_e_recusado(extrator):
    with pytest.raises(FormatoRecusado, match="DOCX"):
        extrator.extrair(FormatoDocumento.DOCX, b"PK\x03\x04 nao e zip")


def test_docx_com_xml_grande_demais_e_recusado(extrator, monkeypatch):
    from rag_fabrica.adaptadores import documentos

    monkeypatch.setattr(documentos.extrator, "MAXIMO_XML", 100)
    with pytest.raises(FormatoRecusado, match="grande"):
        extrator.extrair(FormatoDocumento.DOCX, docx(("x" * 200, None)))


def test_armazem_guarda_original_e_partes(tmp_path):
    armazem = ArmazemEmDisco(tmp_path)
    armazem.guardar_original("abc", FormatoDocumento.PDF, b"%PDF-1.4")
    assert (tmp_path / "documentos" / "abc.pdf").read_bytes() == b"%PDF-1.4"
    assert armazem.ler_original("abc", FormatoDocumento.PDF) == b"%PDF-1.4"
    assert armazem.ler_partes("abc") == []
    partes = [Parte(1, "Ata [segredo removido]", pagina=1), Parte(2, "x", titulo="Plano")]
    armazem.guardar_partes("abc", partes)
    assert armazem.ler_partes("abc") == partes


def test_armazem_apaga_original_e_partes(tmp_path):
    armazem = ArmazemEmDisco(tmp_path)
    armazem.guardar_original("abc", FormatoDocumento.PDF, b"%PDF-1.4")
    armazem.guardar_partes("abc", [Parte(1, "x")])
    armazem.apagar("abc", FormatoDocumento.PDF)
    assert list((tmp_path / "documentos").iterdir()) == []
    armazem.apagar("abc", FormatoDocumento.PDF)  # o que não existe já está apagado
