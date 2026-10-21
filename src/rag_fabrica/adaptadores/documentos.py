"""Texto dos documentos enviados e o armazém em disco (RF04, ADR-0009).

O PDF sai página a página, com o `pypdf`. O DOCX é um ZIP com XML: os
parágrafos saem da biblioteca padrão, e os títulos, pelos estilos, abrem as
seções. O Markdown abre uma seção a cada título. O arquivo não é confiável:
a extração só roda no worker, e o XML do DOCX tem limite de tamanho.
"""

import io
import json
import re
import zipfile
from collections.abc import Sequence
from pathlib import Path
from xml.etree import ElementTree

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from rag_fabrica.dominio import FormatoDocumento, FormatoRecusado, Parte

# O `document.xml` descompactado; contra ZIP bomba.
MAXIMO_XML = 50 * 1024 * 1024

_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
_TITULO_MD = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$")
_CERCA_MD = re.compile(r"^\s*(```|~~~)")
_ESTILO_TITULO = re.compile(r"^(heading|t[ií]tulo|title)\b", re.IGNORECASE)


class ExtratorDocumentos:
    def extrair(self, formato: FormatoDocumento, conteudo: bytes) -> list[Parte]:
        match formato:
            case FormatoDocumento.PDF:
                return _pdf(conteudo)
            case FormatoDocumento.DOCX:
                return _docx(conteudo)
            case FormatoDocumento.MARKDOWN:
                return _markdown(conteudo)


def _pdf(conteudo: bytes) -> list[Parte]:
    try:
        leitor = PdfReader(io.BytesIO(conteudo))
        if leitor.is_encrypted and not leitor.decrypt(""):
            raise FormatoRecusado("O PDF está protegido por senha")
        return [
            Parte(n, (pagina.extract_text() or "").strip(), pagina=n)
            for n, pagina in enumerate(leitor.pages, start=1)
        ]
    except FormatoRecusado:
        raise
    except (PdfReadError, ValueError, KeyError, TypeError) as erro:
        raise FormatoRecusado(f"Não consegui ler o PDF: {erro}") from erro


def _docx(conteudo: bytes) -> list[Parte]:
    try:
        with zipfile.ZipFile(io.BytesIO(conteudo)) as arquivo:
            documento = _ler_xml(arquivo, "word/document.xml")
            estilos = _ler_xml(arquivo, "word/styles.xml") if "word/styles.xml" in arquivo.namelist() else None
    except (zipfile.BadZipFile, KeyError, ElementTree.ParseError) as erro:
        raise FormatoRecusado(f"Não consegui ler o DOCX: {erro}") from erro
    titulos = _estilos_de_titulo(estilos)
    secoes: list[tuple[str, list[str]]] = [("", [])]
    for paragrafo in documento.iter(f"{_W}p"):
        texto = "".join(t.text or "" for t in paragrafo.iter(f"{_W}t")).strip()
        if not texto:
            continue
        if _e_titulo(paragrafo, titulos):
            secoes.append((texto, [texto]))
        else:
            secoes[-1][1].append(texto)
    return _numerar((titulo, "\n".join(linhas)) for titulo, linhas in secoes)


def _ler_xml(arquivo: zipfile.ZipFile, nome: str) -> ElementTree.Element:
    if arquivo.getinfo(nome).file_size > MAXIMO_XML:
        raise FormatoRecusado(f"O DOCX é grande demais para ler ({nome})")
    return ElementTree.fromstring(arquivo.read(nome))


def _estilos_de_titulo(estilos: ElementTree.Element | None) -> set[str]:
    if estilos is None:
        return set()
    ids = set()
    for estilo in estilos.iter(f"{_W}style"):
        nome = estilo.find(f"{_W}name")
        nivel = estilo.find(f"{_W}pPr/{_W}outlineLvl")
        if nivel is not None or (nome is not None and _ESTILO_TITULO.match(nome.get(f"{_W}val", ""))):
            ids.add(estilo.get(f"{_W}styleId", ""))
    return ids


def _e_titulo(paragrafo: ElementTree.Element, titulos: set[str]) -> bool:
    propriedades = paragrafo.find(f"{_W}pPr")
    if propriedades is None:
        return False
    estilo = propriedades.find(f"{_W}pStyle")
    if estilo is not None and estilo.get(f"{_W}val") in titulos:
        return True
    return propriedades.find(f"{_W}outlineLvl") is not None


def _markdown(conteudo: bytes) -> list[Parte]:
    try:
        texto = conteudo.decode("utf-8-sig")
    except UnicodeDecodeError as erro:
        raise FormatoRecusado("O Markdown precisa estar em UTF-8") from erro
    secoes: list[tuple[str, list[str]]] = [("", [])]
    em_codigo = False
    for linha in texto.splitlines():
        if _CERCA_MD.match(linha):
            em_codigo = not em_codigo
        titulo = None if em_codigo else _TITULO_MD.match(linha)
        if titulo:
            secoes.append((titulo.group(1), [linha]))
        else:
            secoes[-1][1].append(linha)
    return _numerar((titulo, "\n".join(linhas).strip()) for titulo, linhas in secoes)


def _numerar(secoes) -> list[Parte]:
    """Numera as seções a partir de 1; a abertura sem título e vazia não conta."""
    partes: list[Parte] = []
    for titulo, texto in secoes:
        if not titulo and not texto:
            continue
        partes.append(Parte(len(partes) + 1, texto, titulo=titulo))
    return partes


class ArmazemEmDisco:
    """Original e partes em `<bruto>/documentos/`, pelo hash do original."""

    def __init__(self, raiz: Path):
        self._dir = raiz / "documentos"

    def guardar_original(self, hash: str, formato: FormatoDocumento, conteudo: bytes) -> None:
        self._dir.mkdir(parents=True, exist_ok=True)
        (self._dir / f"{hash}{formato.extensao}").write_bytes(conteudo)

    def ler_original(self, hash: str, formato: FormatoDocumento) -> bytes:
        return (self._dir / f"{hash}{formato.extensao}").read_bytes()

    def guardar_partes(self, hash: str, partes: Sequence[Parte]) -> None:
        self._dir.mkdir(parents=True, exist_ok=True)
        dados = [
            {"numero": p.numero, "texto": p.texto, "pagina": p.pagina, "titulo": p.titulo} for p in partes
        ]
        (self._dir / f"{hash}.partes.json").write_text(json.dumps(dados, ensure_ascii=False), encoding="utf-8")

    def apagar(self, hash: str, formato: FormatoDocumento) -> None:
        (self._dir / f"{hash}{formato.extensao}").unlink(missing_ok=True)
        (self._dir / f"{hash}.partes.json").unlink(missing_ok=True)

    def ler_partes(self, hash: str) -> list[Parte]:
        arquivo = self._dir / f"{hash}.partes.json"
        if not arquivo.exists():
            return []
        return [Parte(**p) for p in json.loads(arquivo.read_text(encoding="utf-8"))]
