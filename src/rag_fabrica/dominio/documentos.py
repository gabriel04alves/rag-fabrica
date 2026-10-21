"""Documentos técnicos enviados pelo admin (RF04, ADR-0022).

O documento é guardado uma vez, pelo hash do conteúdo, e vinculado a vários
projetos. O texto sai em partes: a página no PDF, a seção no DOCX e no
Markdown, que é o que a citação mostra (RF12).
"""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from rag_fabrica.dominio.taxonomia import ClasseAtivo

# No upload, o admin escolhe entre documentação (A2) e atas e planos (A4).
CLASSES_DE_DOCUMENTO = (ClasseAtivo.DOCUMENTACAO, ClasseAtivo.REUNIOES)

# Origem dos trechos de documento na junção e na citação: os documentos do
# projeto contam como uma origem só, ao lado de cada repositório.
ORIGEM_DOCUMENTOS = "documentos"

# A descrição opcional vai no cabeçalho de cada chunk; curta para não pesar no chunk.
DESCRICAO_MAXIMA = 500

# Caminho da página do app que mostra a parte citada de um documento.
ROTA_DOCUMENTO = "documento"


class FormatoDocumento(StrEnum):
    PDF = "pdf"
    DOCX = "docx"
    MARKDOWN = "markdown"

    @property
    def extensao(self) -> str:
        return ".md" if self is FormatoDocumento.MARKDOWN else f".{self.value}"


class FormatoRecusado(ValueError):
    """Arquivo que o upload não aceita: formato, tamanho ou conteúdo."""


class DocumentoSemTexto(ValueError):
    """Nenhuma parte com texto, como o PDF escaneado; OCR fica fora do escopo."""


@dataclass(frozen=True)
class Parte:
    """Página do PDF ou seção do DOCX e do Markdown, numerada a partir de 1."""

    numero: int
    texto: str
    pagina: int | None = None
    titulo: str = ""

    @property
    def rotulo(self) -> str:
        if self.pagina is not None:
            return f"p. {self.pagina}"
        return f"seção {self.titulo}" if self.titulo else ""


@dataclass(frozen=True)
class Documento:
    id: int
    nome: str
    formato: FormatoDocumento
    classe: ClasseAtivo
    hash: str  # sha256 do original: o mesmo conteúdo é o mesmo documento
    tamanho: int
    enviado_em: datetime
    projetos: tuple[int, ...] = ()
    descricao: str = ""  # opcional; apoia a recuperação (SPEC-016)
    versao: int = 1  # sobe a cada versão nova; hash, formato e tamanho são os dela
    # Da última indexação; nulos antes de o worker indexar.
    colecao: str | None = None
    partes: int = 0
    chunks: int = 0
    indexado_em: datetime | None = None

    @property
    def indexado(self) -> bool:
        return self.colecao is not None


@dataclass(frozen=True)
class VersaoDocumento:
    """Uma versão enviada; as anteriores ficam para reproduzir consultas antigas (RNF03)."""

    versao: int
    hash: str
    formato: FormatoDocumento
    tamanho: int
    enviada_em: datetime
