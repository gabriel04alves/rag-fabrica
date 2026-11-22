"""Casos de uso da conversa compartilhada por link (RF20, KM B5, ADR-0034).

Só o dono gera, revoga e vê o link da conversa. Quem abre o link passa pela
permissão do projeto a cada abertura, como no chat (ADR-0016), e vê a conversa
até a mensagem do compartilhamento, sem o dono nem as consultas de origem.
Continuar copia esse histórico para uma conversa nova de quem recebeu. Nada aqui
grava em `consultas`: só as perguntas seguintes, com o pseudônimo de quem pergunta
(RNF04, RF16).
"""

import secrets

from rag_fabrica.aplicacao.acesso import conversa_da_pessoa, exigir_permissao
from rag_fabrica.aplicacao.chat.conversas import (
    CatalogoDaConversa,
    escopo_vigente,
    projeto_por_id,
)
from rag_fabrica.dominio import (
    Compartilhamento,
    CompartilhamentoInvalido,
    CompartilhamentoRevogado,
    Conversa,
    ConversaCompartilhada,
    Projeto,
    Usuario,
    hash_do_token,
    sem_consulta,
)
from rag_fabrica.portas import (
    CatalogoProjetos,
    Compartilhamentos,
    Conversas,
    Pseudonimizador,
    Relogio,
)

BYTES_DO_TOKEN = 32  # 43 caracteres no link


def _projeto_vigente(catalogo: CatalogoProjetos, conversa: Conversa, usuario: Usuario) -> Projeto:
    projeto = projeto_por_id(catalogo, conversa.projeto_id)
    if projeto is None:
        raise ValueError(f"O projeto {conversa.projeto} foi removido; a conversa não pode ser compartilhada")
    exigir_permissao(projeto, usuario)
    return projeto


class CompartilharConversa:
    """Gera o link; o anterior, se houver, é revogado. Devolve o token, que não volta a aparecer."""

    def __init__(
        self,
        conversas: Conversas,
        compartilhamentos: Compartilhamentos,
        catalogo: CatalogoProjetos,
        pseudonimizador: Pseudonimizador,
        relogio: Relogio,
    ):
        self._conversas = conversas
        self._compartilhamentos = compartilhamentos
        self._catalogo = catalogo
        self._pseudonimizador = pseudonimizador
        self._relogio = relogio

    def __call__(self, usuario: Usuario, conversa_id: int) -> str:
        conversa = conversa_da_pessoa(self._conversas, self._pseudonimizador, usuario, conversa_id)
        _projeto_vigente(self._catalogo, conversa, usuario)
        ultima = self._conversas.ultima_mensagem(conversa.id)
        if ultima is None:
            raise ValueError("A conversa ainda não tem mensagens para compartilhar")
        agora = self._relogio.agora()
        if ativo := self._compartilhamentos.ativo_da_conversa(conversa.id):
            self._compartilhamentos.revogar(ativo.id, agora)
        token = secrets.token_urlsafe(BYTES_DO_TOKEN)
        self._compartilhamentos.criar(conversa.id, hash_do_token(token), ultima, agora)
        return token


class RevogarCompartilhamento:
    def __init__(
        self,
        conversas: Conversas,
        compartilhamentos: Compartilhamentos,
        pseudonimizador: Pseudonimizador,
        relogio: Relogio,
    ):
        self._conversas = conversas
        self._compartilhamentos = compartilhamentos
        self._pseudonimizador = pseudonimizador
        self._relogio = relogio

    def __call__(self, usuario: Usuario, conversa_id: int) -> None:
        conversa = conversa_da_pessoa(self._conversas, self._pseudonimizador, usuario, conversa_id)
        if ativo := self._compartilhamentos.ativo_da_conversa(conversa.id):
            self._compartilhamentos.revogar(ativo.id, self._relogio.agora())


class CompartilhamentoDaConversa:
    """O link ativo da conversa, para o dono; `None` se não há."""

    def __init__(self, conversas: Conversas, compartilhamentos: Compartilhamentos, pseudonimizador: Pseudonimizador):
        self._conversas = conversas
        self._compartilhamentos = compartilhamentos
        self._pseudonimizador = pseudonimizador

    def __call__(self, usuario: Usuario, conversa_id: int) -> Compartilhamento | None:
        conversa = conversa_da_pessoa(self._conversas, self._pseudonimizador, usuario, conversa_id)
        return self._compartilhamentos.ativo_da_conversa(conversa.id)


class AbrirCompartilhada:
    """A conversa do link, só leitura, até a mensagem do compartilhamento."""

    def __init__(self, conversas: Conversas, compartilhamentos: Compartilhamentos, catalogo: CatalogoProjetos):
        self._conversas = conversas
        self._compartilhamentos = compartilhamentos
        self._catalogo = catalogo

    def __call__(self, usuario: Usuario, token: str) -> ConversaCompartilhada:
        link = self._compartilhamentos.por_hash(hash_do_token(token))
        conversa = self._conversas.obter(link.conversa_id) if link else None
        if link is None or conversa is None:
            raise CompartilhamentoInvalido()
        if not link.ativo:
            raise CompartilhamentoRevogado()
        projeto = projeto_por_id(self._catalogo, conversa.projeto_id)
        if projeto is None:
            raise ValueError(f"O projeto {conversa.projeto} foi removido; a conversa não está mais disponível")
        exigir_permissao(projeto, usuario)
        mensagens = self._conversas.mensagens(conversa.id, ate=link.ate_mensagem)
        return ConversaCompartilhada(
            titulo=conversa.titulo,
            projeto_id=projeto.id,
            projeto=projeto.nome,
            repositorios=conversa.repositorios,
            mensagens=tuple(sem_consulta(m) for m in mensagens),
            compartilhada_em=link.criado_em,
        )


class ContinuarCompartilhada:
    """Copia a conversa do link para uma conversa nova de quem recebeu, com o escopo que segue valendo."""

    def __init__(
        self,
        conversas: Conversas,
        compartilhamentos: Compartilhamentos,
        catalogo: CatalogoDaConversa,
        pseudonimizador: Pseudonimizador,
        relogio: Relogio,
    ):
        self._abrir = AbrirCompartilhada(conversas, compartilhamentos, catalogo)
        self._conversas = conversas
        self._catalogo = catalogo
        self._pseudonimizador = pseudonimizador
        self._relogio = relogio

    def __call__(self, usuario: Usuario, token: str) -> Conversa:
        vista = self._abrir(usuario, token)
        projeto = projeto_por_id(self._catalogo, vista.projeto_id)
        if projeto is None:  # removido entre a abertura e a cópia
            raise ValueError(f"O projeto {vista.projeto} foi removido; a conversa não está mais disponível")
        escopo = escopo_vigente(self._catalogo, vista.repositorios, projeto)
        if not escopo:
            raise ValueError(
                "Nenhum repositório desta conversa segue no projeto e no índice; abra uma conversa nova"
            )
        nova = self._conversas.criar(
            self._pseudonimizador.pseudonimo(usuario.id),
            projeto.id,
            projeto.nome,
            tuple(r.repositorio for r in escopo),
            vista.titulo,
            self._relogio.agora(),
        )
        self._conversas.acrescentar(nova.id, vista.mensagens)
        return nova
