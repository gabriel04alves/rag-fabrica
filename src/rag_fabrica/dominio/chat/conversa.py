"""Conversa do chat: escopo fixo e histórico salvo (RF06, B3).

O escopo nasce com a conversa e não muda; trocar de projeto ou de
repositórios é abrir outra conversa, para que uma conversa nunca misture
projetos.
"""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from rag_fabrica.dominio.ingestao.repositorio import Repositorio
from rag_fabrica.dominio.resposta.resposta import Resposta

TAMANHO_TITULO = 60


class PapelMensagem(StrEnum):
    # Os valores são os nomes do `st.chat_message`.
    USUARIO = "user"
    ASSISTENTE = "assistant"


@dataclass(frozen=True)
class Mensagem:
    papel: PapelMensagem
    texto: str
    criada_em: datetime
    resposta: Resposta | None = None  # só do assistente


@dataclass(frozen=True)
class Conversa:
    id: int
    usuario: str  # id pseudônimo, nunca o e-mail (RNF04)
    projeto_id: int
    projeto: str  # o nome quando a conversa começou
    repositorios: tuple[Repositorio, ...]
    titulo: str
    criada_em: datetime

    def __post_init__(self) -> None:
        if not self.repositorios:
            raise ValueError("A conversa precisa de ao menos um repositório no escopo")

    @staticmethod
    def titulo_para(pergunta: str) -> str:
        titulo = " ".join(pergunta.split())
        if len(titulo) <= TAMANHO_TITULO:
            return titulo
        return titulo[: TAMANHO_TITULO - 1].rstrip() + "…"
