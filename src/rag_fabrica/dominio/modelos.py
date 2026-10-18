"""Entidades do domínio."""

from dataclasses import dataclass, field
from datetime import datetime

from rag_fabrica.dominio.taxonomia import ClasseAtivo


@dataclass(frozen=True)
class Repositorio:
    owner: str
    nome: str

    @classmethod
    def de_nome_completo(cls, nome_completo: str) -> "Repositorio":
        partes = nome_completo.split("/")
        if len(partes) != 2 or not all(partes):
            raise ValueError(f"Repositório deve ser 'owner/nome': {nome_completo!r}")
        return cls(*partes)

    @property
    def nome_completo(self) -> str:
        return f"{self.owner}/{self.nome}"

    @property
    def url(self) -> str:
        return f"https://github.com/{self.nome_completo}"


@dataclass(frozen=True)
class Arquivo:
    """Arquivo lido da camada bruta, antes da seleção."""

    caminho: str
    conteudo: str


@dataclass(frozen=True)
class Captura:
    """Estado de um repositório na camada bruta: o SHA e os arquivos dele."""

    repositorio: Repositorio
    sha: str
    arquivos: list[Arquivo]


@dataclass(frozen=True)
class RepositorioIndexado:
    """Repositório já ingerido, com a collection onde estão seus chunks."""

    repositorio: Repositorio
    sha: str
    colecao: str
    chunks_por_classe: dict[ClasseAtivo, int]
    ingerido_em: datetime


@dataclass(frozen=True)
class Fonte:
    """Ativo citado numa resposta, com link permanente (RF12)."""

    repositorio: Repositorio
    caminho: str
    sha: str
    linha_inicial: int
    linha_final: int
    classe: ClasseAtivo

    def permalink(self) -> str:
        return (
            f"{self.repositorio.url}/blob/{self.sha}/{self.caminho}"
            f"#L{self.linha_inicial}-L{self.linha_final}"
        )


@dataclass(frozen=True)
class Chunk:
    repositorio: Repositorio
    caminho: str
    classe: ClasseAtivo
    sha: str
    linha_inicial: int
    linha_final: int
    texto: str
    hash_ativo: str

    @property
    def id(self) -> str:
        return f"{self.caminho}:{self.linha_inicial}-{self.linha_final}"

    def fonte(self) -> Fonte:
        return Fonte(
            repositorio=self.repositorio,
            caminho=self.caminho,
            sha=self.sha,
            linha_inicial=self.linha_inicial,
            linha_final=self.linha_final,
            classe=self.classe,
        )


@dataclass(frozen=True)
class Trecho:
    """Chunk recuperado, com a distância cosseno à pergunta."""

    chunk: Chunk
    distancia: float


@dataclass(frozen=True)
class Resposta:
    texto: str
    fontes: list[Fonte]
    # Falso quando o modelo não citou nada e as fontes são os trechos consultados.
    fontes_citadas: bool = True


@dataclass(frozen=True)
class Consulta:
    """Registro de uma pergunta respondida (RF16, parcial)."""

    pergunta: str
    repositorios: list[str]
    trechos: list[Trecho]
    modelo: str
    latencia_ms: int
    criada_em: datetime = field(compare=False)
