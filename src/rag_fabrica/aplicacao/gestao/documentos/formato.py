"""O formato do arquivo enviado: extensão conferida pela assinatura, tamanho e nome (RF04, RF15)."""

import io
import zipfile
from pathlib import PureWindowsPath

from rag_fabrica.dominio import FormatoDocumento, FormatoRecusado


TAMANHO_MAXIMO = 20 * 1024 * 1024


FORMATOS_ACEITOS = "PDF com camada de texto, DOCX ou Markdown"


_EXTENSOES = {
    ".pdf": FormatoDocumento.PDF,
    ".docx": FormatoDocumento.DOCX,
    ".md": FormatoDocumento.MARKDOWN,
    ".markdown": FormatoDocumento.MARKDOWN,
}


def formato_do_arquivo(nome: str, conteudo: bytes) -> FormatoDocumento:
    """O formato pela extensão, conferido pela assinatura do conteúdo.

    Ler o texto fica com o worker; aqui só se recusa o que claramente não serve.
    """
    sufixo = PureWindowsPath(nome).suffix.lower()
    formato = _EXTENSOES.get(sufixo)
    if formato is None:
        raise FormatoRecusado(f"Formato não aceito ({sufixo or 'sem extensão'}): envie {FORMATOS_ACEITOS}.")
    if not conteudo:
        raise FormatoRecusado("O arquivo está vazio.")
    if len(conteudo) > TAMANHO_MAXIMO:
        raise FormatoRecusado(f"O arquivo passa de {TAMANHO_MAXIMO // (1024 * 1024)} MB.")
    match formato:
        case FormatoDocumento.PDF if not conteudo.startswith(b"%PDF-"):
            raise FormatoRecusado(f"{nome_do_arquivo(nome)} não é um PDF.")
        case FormatoDocumento.DOCX if not _e_docx(conteudo):
            raise FormatoRecusado(f"{nome_do_arquivo(nome)} não é um DOCX.")
        case FormatoDocumento.MARKDOWN:
            try:
                conteudo.decode("utf-8")
            except UnicodeDecodeError as erro:
                raise FormatoRecusado(f"{nome_do_arquivo(nome)} precisa estar em UTF-8.") from erro
    return formato


def _e_docx(conteudo: bytes) -> bool:
    try:
        with zipfile.ZipFile(io.BytesIO(conteudo)) as arquivo:
            return "word/document.xml" in arquivo.namelist()
    except zipfile.BadZipFile:
        return False


def nome_do_arquivo(nome: str) -> str:
    """Só o nome do arquivo, sem pastas, como o navegador às vezes manda."""
    return PureWindowsPath(nome).name.strip()[:200]
