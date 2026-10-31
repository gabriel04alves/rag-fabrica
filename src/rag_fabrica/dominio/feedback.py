"""Avaliação de uma resposta pelo usuário (RF17, KM B4).

Uma consulta tem um voto só: votar de novo troca o voto, e desmarcar o retira.
"""

from dataclasses import dataclass
from datetime import datetime
from enum import IntEnum

TAMANHO_COMENTARIO = 1000


class Voto(IntEnum):
    # Os valores são os do `st.feedback("thumbs")`.
    NEGATIVO = 0
    POSITIVO = 1


@dataclass(frozen=True)
class Feedback:
    consulta_id: int
    usuario: str  # id pseudônimo, nunca o e-mail (RNF04)
    voto: Voto
    registrado_em: datetime
    comentario: str = ""

    def __post_init__(self) -> None:
        if len(self.comentario) > TAMANHO_COMENTARIO:
            raise ValueError(f"O comentário passa de {TAMANHO_COMENTARIO} caracteres")
