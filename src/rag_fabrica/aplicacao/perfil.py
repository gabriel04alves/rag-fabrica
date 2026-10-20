"""Casos de uso do perfil versionado (RF09, RNF03).

A tela de edição é da SPEC-017; aqui o perfil nasce de uma semente, e uma
versão nova só sai por `CriarVersaoPerfil`.
"""

from rag_fabrica.aplicacao.acesso import exigir_admin
from rag_fabrica.dominio import ParametrosPerfil, Perfil, Usuario
from rag_fabrica.portas import Perfis, Relogio

# Valores da semente; o modelo vem da configuração (ADR-0021).
TEMPERATURA_INICIAL = 0.2
TOP_K_INICIAL = 8
# Calibrado na verificação da SPEC-007, no índice real: perguntas legítimas
# tiveram a menor distância até 0,371, e uma fora do domínio, 0,420. A pergunta
# próxima do domínio, mas sem resposta, fica para o marcador de abstenção (RF14).
# PENDENTE: calibrar num conjunto separado do golden e congelar antes da
# rodada; calibrar no golden vazaria para a avaliação (revisão da SPEC-007).
LIMIAR_INICIAL = 0.40


def parametros_iniciais(modelo: str) -> ParametrosPerfil:
    return ParametrosPerfil(modelo, TEMPERATURA_INICIAL, TOP_K_INICIAL, LIMIAR_INICIAL)


class SemearPerfil:
    """Cria a versão 1 se ainda não há nenhuma; senão, devolve a ativa sem mudar nada."""

    def __init__(self, perfis: Perfis, relogio: Relogio):
        self._perfis = perfis
        self._relogio = relogio

    def __call__(self, parametros: ParametrosPerfil) -> Perfil:
        if ativo := self._perfis.ativo():
            return ativo
        return self._perfis.criar_versao(parametros, self._relogio.agora())


class CriarVersaoPerfil:
    def __init__(self, perfis: Perfis, relogio: Relogio):
        self._perfis = perfis
        self._relogio = relogio

    def __call__(self, usuario: Usuario, parametros: ParametrosPerfil) -> Perfil:
        exigir_admin(usuario)
        ativo = self._perfis.ativo()
        if ativo and ativo.parametros == parametros:
            raise ValueError(f"Os parâmetros são iguais aos da versão {ativo.versao}, a ativa")
        return self._perfis.criar_versao(parametros, self._relogio.agora())
