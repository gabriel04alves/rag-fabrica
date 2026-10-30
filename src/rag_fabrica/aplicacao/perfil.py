"""Casos de uso do perfil versionado (RF09, RF10, RNF03).

O perfil nasce de uma semente. Uma versão nova sai por `CriarVersaoPerfil` ou, na página
Admin › Resposta, por `DefinirConfiguracao` (SPEC-017), que muda a temperatura, o top-k, o
limiar e a política e mantém o modelo e o mapa da SPEC-026.
"""

from dataclasses import dataclass, replace

from rag_fabrica.aplicacao.acesso import exigir_admin
from rag_fabrica.aplicacao.segredos import contem_segredo
from rag_fabrica.dominio import ParametrosPerfil, Perfil, ProvedorGeracao, Usuario
from rag_fabrica.portas import Perfis, ProvedoresGeracao, Relogio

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


def perfil_ativo(perfis: Perfis) -> Perfil:
    ativo = perfis.ativo()
    if ativo is None:
        raise RuntimeError("Nenhuma versão do perfil: a composição semeia a primeira")
    return ativo


@dataclass(frozen=True)
class VisaoConfiguracao:
    """O que a página Admin › Resposta mostra; a chave nunca, só se ela existe (RNF05)."""

    versao: int
    temperatura: float
    top_k: int
    limiar: float
    politica: str
    modelo_perfil: str  # só para leitura: a escolha é da página Modelos (SPEC-026)
    provedores: tuple[ProvedorGeracao, ...]


class ConfiguracaoResposta:
    def __init__(self, perfis: Perfis, provedores: ProvedoresGeracao):
        self._perfis = perfis
        self._provedores = provedores

    def __call__(self, usuario: Usuario) -> VisaoConfiguracao:
        exigir_admin(usuario)
        ativo = perfil_ativo(self._perfis)
        parametros = ativo.parametros
        return VisaoConfiguracao(
            versao=ativo.versao,
            temperatura=parametros.temperatura,
            top_k=parametros.top_k,
            limiar=parametros.limiar,
            politica=parametros.politica,
            modelo_perfil=parametros.modelo,
            provedores=tuple(self._provedores.disponiveis()),
        )


class DefinirConfiguracao:
    def __init__(self, perfis: Perfis, relogio: Relogio):
        self._perfis = perfis
        self._relogio = relogio

    def __call__(self, usuario: Usuario, temperatura: float, top_k: int, limiar: float, politica: str) -> Perfil:
        """Cria a versão seguinte, partindo da ativa para manter o modelo e o mapa (RF09, RF10)."""
        exigir_admin(usuario)
        # O texto vai a toda chamada final e fica no banco: um segredo nele vazaria (RF18).
        if contem_segredo(politica):
            raise ValueError("A política parece conter um segredo; remova-o antes de salvar")
        ativo = perfil_ativo(self._perfis)
        parametros = replace(
            ativo.parametros, temperatura=temperatura, top_k=top_k, limiar=limiar, politica=politica
        )
        if parametros == ativo.parametros:
            raise ValueError(f"Os parâmetros são iguais aos da versão {ativo.versao}, a ativa")
        return self._perfis.criar_versao(parametros, self._relogio.agora())
