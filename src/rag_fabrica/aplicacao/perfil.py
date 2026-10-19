"""Casos de uso do perfil versionado (RF09, RNF03).

A tela de edição é da SPEC-017; aqui o perfil nasce de uma semente, e uma
versão nova só sai por `CriarVersaoPerfil`.
"""

from rag_fabrica.aplicacao.acesso import exigir_admin
from rag_fabrica.dominio import ParametrosPerfil, Perfil, Usuario
from rag_fabrica.portas import Perfis, Relogio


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
