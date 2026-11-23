"""O relatório de uso do estudo naturalístico, sem texto (KM B5; insumo de B6 e B1; SPEC-057).

Agrega as consultas do chat de um período: quantas por projeto, quantos
usuários distintos (pelo pseudônimo, que não sai do agregado), a abstenção por
origem, as respostas avaliadas e a taxa de votos positivos. Não traz o texto
das perguntas nem dos comentários (RNF04, decisão da SPEC-013).
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime

from rag_fabrica.dominio.chat.feedback import Voto

SEM_PROJETO = "(sem projeto)"


@dataclass(frozen=True)
class ConsultaDeUso:
    """Uma linha de `consultas` como o relatório de uso a lê: sem pergunta, resposta nem comentário."""

    criada_em: datetime
    projeto: str | None
    usuario: str  # pseudônimo; só é contado
    abstencao: bool | None
    origem_abstencao: str | None
    erro: bool
    voto: Voto | None


@dataclass(frozen=True)
class UsoDoGrupo:
    consultas: int
    usuarios: int
    erros: int
    abstencoes: Mapping[str, int]  # origem → abstenções
    avaliadas: int
    positivas: int

    @property
    def taxa_positiva(self) -> float | None:
        return self.positivas / self.avaliadas if self.avaliadas else None

    @property
    def taxa_abstencao(self) -> float | None:
        respondidas = self.consultas - self.erros
        return sum(self.abstencoes.values()) / respondidas if respondidas else None


@dataclass(frozen=True)
class RelatorioUso:
    desde: datetime
    ate: datetime
    total: UsoDoGrupo
    por_projeto: Mapping[str, UsoDoGrupo]


def agregar_uso(consultas: Iterable[ConsultaDeUso], desde: datetime, ate: datetime) -> RelatorioUso:
    lista = list(consultas)
    projetos: dict[str, list[ConsultaDeUso]] = {}
    for c in lista:
        projetos.setdefault(c.projeto or SEM_PROJETO, []).append(c)
    return RelatorioUso(desde, ate, _grupo(lista), {p: _grupo(v) for p, v in sorted(projetos.items())})


def _grupo(consultas: list[ConsultaDeUso]) -> UsoDoGrupo:
    abstencoes: dict[str, int] = {}
    for c in consultas:
        if c.abstencao:
            origem = c.origem_abstencao or "desconhecida"
            abstencoes[origem] = abstencoes.get(origem, 0) + 1
    votadas = [c for c in consultas if c.voto is not None]
    return UsoDoGrupo(
        consultas=len(consultas),
        usuarios=len({c.usuario for c in consultas if c.usuario}),
        erros=sum(1 for c in consultas if c.erro),
        abstencoes=dict(sorted(abstencoes.items())),
        avaliadas=len(votadas),
        positivas=sum(1 for c in votadas if c.voto is Voto.POSITIVO),
    )
