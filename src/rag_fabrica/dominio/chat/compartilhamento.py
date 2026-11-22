"""Conversa compartilhada por link interno, só leitura e revogável (RF20, KM B5, ADR-0034).

O link leva um token aleatório; o banco guarda só o hash dele. O compartilhamento
fixa a última mensagem incluída: o que o dono perguntar depois não aparece no link.
A vista não traz o dono, para nada ligar quem recebe a quem compartilhou (RNF04).
"""

import hashlib
from dataclasses import dataclass, replace
from datetime import datetime

from rag_fabrica.dominio.chat.conversa import Mensagem
from rag_fabrica.dominio.ingestao.repositorio import Repositorio


class CompartilhamentoInvalido(ValueError):
    def __init__(self) -> None:
        super().__init__("Este link de conversa não existe. Confira o endereço com quem o enviou.")


class CompartilhamentoRevogado(ValueError):
    def __init__(self) -> None:
        super().__init__("Quem compartilhou esta conversa revogou o link.")


@dataclass(frozen=True)
class Compartilhamento:
    id: int
    conversa_id: int
    ate_mensagem: int  # o id da última mensagem incluída
    criado_em: datetime
    revogado_em: datetime | None = None

    @property
    def ativo(self) -> bool:
        return self.revogado_em is None


@dataclass(frozen=True)
class ConversaCompartilhada:
    """O que quem recebe o link vê: a conversa até o compartilhamento, sem o dono."""

    titulo: str
    projeto_id: int
    projeto: str
    repositorios: tuple[Repositorio, ...]
    mensagens: tuple[Mensagem, ...]
    compartilhada_em: datetime


def hash_do_token(token: str) -> str:
    """O SHA-256 do token, que é o que o banco guarda."""
    return hashlib.sha256(token.encode()).hexdigest()


def sem_consulta(mensagem: Mensagem) -> Mensagem:
    """A mensagem sem a consulta de origem: o voto e o depurador ficam com o dono."""
    if mensagem.resposta is None or mensagem.resposta.consulta_id is None:
        return mensagem
    return replace(mensagem, resposta=replace(mensagem.resposta, consulta_id=None))
