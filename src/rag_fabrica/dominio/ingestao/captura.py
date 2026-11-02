"""Arquivos, discussões e commits da camada bruta."""

from dataclasses import dataclass, field
from datetime import datetime

from rag_fabrica.dominio.ingestao.fontes import TipoFonte
from rag_fabrica.dominio.ingestao.inventario import Ramo
from rag_fabrica.dominio.ingestao.repositorio import Repositorio


@dataclass(frozen=True)
class Arquivo:
    """Uma versão de arquivo lida da camada bruta, antes da seleção.

    A identidade é o par caminho e blob: o mesmo arquivo igual em vários ramos
    vem uma vez só, com os ramos em que aparece (ADR-0017).
    """

    caminho: str
    conteudo: str
    blob: str = ""
    ramos: tuple[str, ...] = ()


@dataclass(frozen=True)
class Captura:
    """Estado de um repositório na camada bruta: os ramos e as versões de arquivo.

    O `sha` é a ponta do ramo padrão, que issues e PRs citam. A `arvore` tem
    os caminhos de todos os arquivos do ramo padrão, binários incluídos, para
    o mapa do repositório; vazia, não há mapa.
    """

    repositorio: Repositorio
    sha: str
    arquivos: list[Arquivo]
    ramos: list["Ramo"] = field(default_factory=list)
    arvore: tuple[str, ...] = ()


@dataclass(frozen=True)
class Comentario:
    """Comentário de issue ou PR. O de revisão traz o arquivo comentado."""

    corpo: str
    criado_em: datetime
    caminho: str | None = None
    autor: str | None = None  # login do GitHub; nulo se a conta foi apagada


@dataclass(frozen=True)
class Discussao:
    """Issue ou PR, com o login do GitHub de quem abriu (RF13, RNF04)."""

    tipo: TipoFonte
    numero: int
    titulo: str
    corpo: str
    estado: str
    criada_em: datetime
    comentarios: list[Comentario]
    # Falso quando a API tinha mais comentários do que a consulta trouxe.
    completa: bool = True
    autor: str | None = None  # login do GitHub
    # Nulas quando a camada bruta é anterior à SPEC-025 ou a discussão segue aberta.
    fechada_em: datetime | None = None
    integrada_em: datetime | None = None  # só de PR
    # Só de PR: o ramo de origem e o de destino (SPEC-043); a issue é do repositório, sem ramo.
    ramos: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.tipo not in (TipoFonte.ISSUE, TipoFonte.PR):
            raise ValueError(f"Discussão é issue ou PR, não {self.tipo}")

    @property
    def localizador(self) -> str:
        """Caminho da discussão no GitHub, que também é o caminho do ativo."""
        return f"{'issues' if self.tipo is TipoFonte.ISSUE else 'pull'}/{self.numero}"


@dataclass(frozen=True)
class MensagemCommit:
    """Mensagem de um commit. O autor é um id opaco, nunca o e-mail (RNF04)."""

    sha: str
    data: datetime
    mensagem: str
    arquivos: list[str]
    autor: str = ""  # hash do e-mail, feito no adaptador git
    ramos: tuple[str, ...] = ()  # os ramos do remoto que contêm o commit (SPEC-043)

    @property
    def localizador(self) -> str:
        return f"commit/{self.sha}"
