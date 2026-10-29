"""Casos de uso do mapa de modelos por papel no perfil versionado (SPEC-026, ADR-0018, ADR-0028).

O admin escolhe a cadeia `provedor:modelo` de cada papel numa versão nova do
perfil; o `.env` só semeia a primeira versão com mapa. O papel sem cadeia usa
o modelo do perfil. Nenhum nome de provedor ou de modelo aqui: vêm da
composição (ADR-0021).
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace

from rag_fabrica.aplicacao.acesso import exigir_admin
from rag_fabrica.dominio import MapaModelos, Perfil, ProvedorGeracao, Usuario
from rag_fabrica.dominio.agentes import PapelAgente
from rag_fabrica.portas import Perfis, ProvedoresGeracao, Relogio


@dataclass(frozen=True)
class VisaoModelos:
    """O que a página Admin › Modelos mostra; a chave nunca, só se ela existe (RNF05)."""

    versao: int
    modelo_perfil: str
    papeis: tuple[tuple[PapelAgente, tuple[str, ...]], ...]  # todos, na ordem do fluxo; vazia é o do perfil
    provedores: tuple[ProvedorGeracao, ...]


def _ativo(perfis: Perfis) -> Perfil:
    ativo = perfis.ativo()
    if ativo is None:
        raise RuntimeError("Nenhuma versão do perfil: a composição semeia a primeira")
    return ativo


class MapaDeModelos:
    def __init__(self, perfis: Perfis, provedores: ProvedoresGeracao):
        self._perfis = perfis
        self._provedores = provedores

    def __call__(self, usuario: Usuario) -> VisaoModelos:
        exigir_admin(usuario)
        ativo = _ativo(self._perfis)
        mapa = ativo.parametros.modelos or MapaModelos(())
        return VisaoModelos(
            versao=ativo.versao,
            modelo_perfil=ativo.parametros.modelo,
            papeis=tuple((papel, mapa.para(papel) or ()) for papel in PapelAgente),
            provedores=tuple(self._provedores.disponiveis()),
        )


class DefinirModelos:
    def __init__(self, perfis: Perfis, provedores: ProvedoresGeracao, relogio: Relogio):
        self._perfis = perfis
        self._provedores = provedores
        self._relogio = relogio

    def __call__(self, usuario: Usuario, cadeias: Mapping[PapelAgente, Sequence[str]]) -> Perfil:
        """Cria a versão seguinte com o mapa; a cadeia vazia deixa o papel no modelo do perfil."""
        exigir_admin(usuario)
        # Sem nenhum papel, o mapa fica vazio, e não nulo: a semente do `.env` não volta.
        mapa = MapaModelos.de({papel: cadeia for papel, cadeia in cadeias.items() if cadeia})
        self._exigir_configurados(mapa)
        ativo = _ativo(self._perfis)
        parametros = replace(ativo.parametros, modelos=mapa)
        if parametros == ativo.parametros:
            raise ValueError(f"Os modelos são iguais aos da versão {ativo.versao}, a ativa")
        return self._perfis.criar_versao(parametros, self._relogio.agora())

    def _exigir_configurados(self, mapa: MapaModelos) -> None:
        """Recusa o provedor desconhecido ou sem chave, dizendo a variável, nunca o valor (RNF05)."""
        provedores = {p.nome: p for p in self._provedores.disponiveis()}
        for papel, cadeia in mapa.cadeias:
            for identificador in cadeia:
                nome = identificador.partition(":")[0]
                provedor = provedores.get(nome)
                if provedor is None:
                    raise ValueError(
                        f"Provedor desconhecido em {papel.value}: {nome}. Use um de: {', '.join(provedores)}"
                    )
                if not provedor.configurado:
                    raise ValueError(
                        f"Defina {provedor.variavel_chave} no .env para usar o provedor {nome} em {papel.value}"
                    )


class SemearModelos:
    """Leva o mapa do `.env` para o perfil uma vez só: depois, o mapa é o do perfil."""

    def __init__(self, perfis: Perfis, relogio: Relogio):
        self._perfis = perfis
        self._relogio = relogio

    def __call__(self, cadeias: Mapping[PapelAgente, Sequence[str]]) -> Perfil:
        ativo = _ativo(self._perfis)
        if ativo.parametros.modelos is not None or not cadeias:
            return ativo
        parametros = replace(ativo.parametros, modelos=MapaModelos.de(cadeias))
        return self._perfis.criar_versao(parametros, self._relogio.agora())
