"""Casos de uso das conversas do chat (RF06, B3).

A conversa nasce com o escopo fixo, um projeto e repositórios dele, e só o
dono a abre. A cada pergunta, o escopo é o da conversa, menos o que saiu do
projeto ou do índice desde então: uma conversa nunca ganha repositório de
outro projeto. Os documentos indexados do projeto entram a cada pergunta
(SPEC-016). A permissão do projeto é conferida a cada chamada, antes do
`responder`: retirada, vale na próxima interação (ADR-0016).
"""

from collections.abc import Sequence
from dataclasses import replace
from typing import Protocol

from rag_fabrica.aplicacao.acesso import exigir_admin, exigir_permissao
from rag_fabrica.aplicacao.resposta.responder import Responder
from rag_fabrica.aplicacao.segredos import sem_segredos
from rag_fabrica.dominio import (
    AcessoNegado,
    Conversa,
    Mensagem,
    PapelMensagem,
    Projeto,
    Repositorio,
    RepositorioIndexado,
    Resposta,
    Usuario,
)
from rag_fabrica.portas import CatalogoProjetos, CatalogoRepositorios, Conversas, Documentos, Observador, Pseudonimizador, Relogio


def _projeto(catalogo: CatalogoProjetos, projeto_id: int) -> Projeto | None:
    return next((p for p in catalogo.listar_projetos() if p.id == projeto_id), None)


def _da_pessoa(
    conversas: Conversas, pseudonimizador: Pseudonimizador, usuario: Usuario, conversa_id: int
) -> Conversa:
    conversa = conversas.obter(conversa_id)
    if conversa is None:
        raise ValueError(f"Conversa {conversa_id} não existe")
    if conversa.usuario != pseudonimizador.pseudonimo(usuario.id):
        raise AcessoNegado(f"A conversa {conversa_id} é de outro usuário")
    return conversa


class IniciarConversa:
    def __init__(
        self, conversas: Conversas, catalogo: CatalogoProjetos, pseudonimizador: Pseudonimizador, relogio: Relogio
    ):
        self._conversas = conversas
        self._catalogo = catalogo
        self._pseudonimizador = pseudonimizador
        self._relogio = relogio

    def __call__(
        self, usuario: Usuario, projeto_id: int, repositorios: Sequence[Repositorio], pergunta: str
    ) -> Conversa:
        projeto = _projeto(self._catalogo, projeto_id)
        if projeto is None:
            raise ValueError(f"Projeto {projeto_id} não existe")
        exigir_permissao(projeto, usuario)
        if not repositorios:
            raise ValueError("Escolha ao menos um repositório do projeto")
        if fora := [r.nome_completo for r in repositorios if r not in projeto.repositorios]:
            raise ValueError(f"Fora do projeto {projeto.nome}: {', '.join(fora)}")
        return self._conversas.criar(
            self._pseudonimizador.pseudonimo(usuario.id),
            projeto.id,
            projeto.nome,
            tuple(repositorios),
            Conversa.titulo_para(sem_segredos(pergunta)),
            self._relogio.agora(),
        )


class ListarConversas:
    def __init__(self, conversas: Conversas, pseudonimizador: Pseudonimizador):
        self._conversas = conversas
        self._pseudonimizador = pseudonimizador

    def __call__(self, usuario: Usuario) -> list[Conversa]:
        return self._conversas.listar(self._pseudonimizador.pseudonimo(usuario.id))


class AbrirConversa:
    """O histórico da conversa. O de um projeto removido ainda abre; o de um que
    deixou de ser permitido, não."""

    def __init__(self, conversas: Conversas, catalogo: CatalogoProjetos, pseudonimizador: Pseudonimizador):
        self._conversas = conversas
        self._catalogo = catalogo
        self._pseudonimizador = pseudonimizador

    def __call__(self, usuario: Usuario, conversa_id: int) -> tuple[Conversa, list[Mensagem]]:
        conversa = _da_pessoa(self._conversas, self._pseudonimizador, usuario, conversa_id)
        if projeto := _projeto(self._catalogo, conversa.projeto_id):
            exigir_permissao(projeto, usuario)
        return conversa, self._conversas.mensagens(conversa.id)


class CatalogoDaConversa(CatalogoProjetos, CatalogoRepositorios, Protocol):
    """Soma das portas de projetos e repositórios para resolver o escopo do chat."""


class Perguntar:
    """Responde dentro da conversa e grava a pergunta e a resposta.

    Se a resposta falha, nada vai para o histórico; a falha fica em `consultas`.
    O observador do modo desenvolvedor é só do admin, conferido aqui (RF11, SPEC-039).
    """

    def __init__(
        self,
        conversas: Conversas,
        catalogo: CatalogoDaConversa,
        responder: Responder,
        pseudonimizador: Pseudonimizador,
        relogio: Relogio,
        documentos: Documentos | None = None,
    ):
        self._conversas = conversas
        self._catalogo = catalogo
        self._documentos = documentos
        self._responder = responder
        self._pseudonimizador = pseudonimizador
        self._relogio = relogio

    def __call__(
        self, usuario: Usuario, conversa_id: int, pergunta: str, observador: Observador | None = None
    ) -> Resposta:
        if observador is not None:
            exigir_admin(usuario)
        conversa = _da_pessoa(self._conversas, self._pseudonimizador, usuario, conversa_id)
        projeto = _projeto(self._catalogo, conversa.projeto_id)
        if projeto is None:
            raise ValueError(f"O projeto {conversa.projeto} foi removido; abra uma conversa nova")
        exigir_permissao(projeto, usuario)
        escopo = self._escopo(conversa, projeto)
        if not escopo:
            raise ValueError(
                "Nenhum repositório desta conversa segue no projeto e no índice; abra uma conversa nova"
            )
        historico = self._conversas.mensagens(conversa.id)
        perguntada_em = self._relogio.agora()
        documentos = self._documentos.listar(projeto.id) if self._documentos else []
        resposta = self._responder(
            usuario, pergunta, escopo, historico, projeto, conversa.id, documentos, observador=observador
        )
        gravada = replace(resposta, texto=sem_segredos(resposta.texto))
        self._conversas.acrescentar(
            conversa.id,
            [
                # Segredos mascarados também no histórico, que volta à reescrita (RF18).
                Mensagem(PapelMensagem.USUARIO, sem_segredos(pergunta), perguntada_em),
                Mensagem(PapelMensagem.ASSISTENTE, gravada.texto, self._relogio.agora(), gravada),
            ],
        )
        return resposta

    def _escopo(self, conversa: Conversa, projeto: Projeto) -> list[RepositorioIndexado]:
        indexados = {r.repositorio: r for r in self._catalogo.listar_repositorios()}
        return [
            indexados[r]
            for r in conversa.repositorios
            if r in projeto.repositorios and r in indexados
        ]
