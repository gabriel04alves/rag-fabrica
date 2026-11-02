"""Feedback nas respostas do chat (RF17, KM B4).

O voto se liga à linha de `consultas`, e só quem fez a pergunta avalia a
resposta: a mesma regra das conversas, conferida aqui, não na interface.
"""

from rag_fabrica.aplicacao.acesso import conversa_da_pessoa
from rag_fabrica.aplicacao.segredos import sem_segredos
from rag_fabrica.dominio import AcessoNegado, Feedback, Usuario, Voto
from rag_fabrica.portas import Conversas, Feedbacks, Pseudonimizador, Relogio


class AvaliarResposta:
    """Grava o voto da consulta, troca o que havia ou, com `voto=None`, o retira."""

    def __init__(self, feedbacks: Feedbacks, pseudonimizador: Pseudonimizador, relogio: Relogio):
        self._feedbacks = feedbacks
        self._pseudonimizador = pseudonimizador
        self._relogio = relogio

    def __call__(self, usuario: Usuario, consulta_id: int, voto: Voto | None, comentario: str = "") -> None:
        pseudonimo = self._pseudonimizador.pseudonimo(usuario.id)
        dono = self._feedbacks.dono(consulta_id)
        if dono is None:
            raise ValueError(f"Consulta {consulta_id} não existe")
        if dono != pseudonimo:
            raise AcessoNegado(f"A consulta {consulta_id} é de outro usuário")
        if voto is None:
            self._feedbacks.retirar(consulta_id)
            return
        # O comentário é texto livre, como a pergunta: segredos mascarados antes de gravar (RF18).
        self._feedbacks.gravar(
            Feedback(consulta_id, pseudonimo, Voto(voto), self._relogio.agora(), sem_segredos(comentario.strip()))
        )


class FeedbackDaConversa:
    """Os votos já dados na conversa, para o chat mostrá-los ao reabrir."""

    def __init__(self, feedbacks: Feedbacks, conversas: Conversas, pseudonimizador: Pseudonimizador):
        self._feedbacks = feedbacks
        self._conversas = conversas
        self._pseudonimizador = pseudonimizador

    def __call__(self, usuario: Usuario, conversa_id: int) -> dict[int, Feedback]:
        conversa = conversa_da_pessoa(self._conversas, self._pseudonimizador, usuario, conversa_id)
        return self._feedbacks.da_conversa(conversa.id)
