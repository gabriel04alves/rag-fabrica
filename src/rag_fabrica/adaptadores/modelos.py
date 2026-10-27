"""Os modelos de geração: os provedores configurados e a cadeia de cada papel (SPEC-026, ADR-0018, ADR-0028)."""

import threading
from collections.abc import Callable, Mapping, Sequence

from rag_fabrica.dominio import ProvedorGeracao
from rag_fabrica.dominio.agentes import PapelAgente
from rag_fabrica.portas import CadeiaModelos, Gerador, ModeloEscolhido


class ProvedoresConfigurados:
    """Um gerador por provedor, criado na primeira vez que um modelo dele é pedido.

    A composição entrega cada provedor com a fábrica do gerador, que já leva a
    chave; a chave não sai dela (RNF05).
    """

    def __init__(self, provedores: Sequence[tuple[ProvedorGeracao, Callable[[], Gerador]]]):
        self._provedores = {provedor.nome: (provedor, fabrica) for provedor, fabrica in provedores}
        self._geradores: dict[str, Gerador] = {}
        self._trava = threading.Lock()  # as perguntas do app rodam em threads

    def disponiveis(self) -> list[ProvedorGeracao]:
        return [provedor for provedor, _ in self._provedores.values()]

    def modelo(self, identificador: str) -> ModeloEscolhido:
        nome, _, modelo = identificador.partition(":")
        if nome not in self._provedores:
            raise ValueError(f"Provedor de geração desconhecido: {nome!r}")
        provedor, fabrica = self._provedores[nome]
        if not provedor.configurado:
            raise ValueError(f"Defina {provedor.variavel_chave} no .env para usar o provedor {nome}")
        with self._trava:
            if nome not in self._geradores:
                self._geradores[nome] = fabrica()
            gerador = self._geradores[nome]
        return ModeloEscolhido(gerador, modelo, identificador)


class SeletorModelosFixo:
    """O mapa do `.env`; a SPEC-026 o leva para o perfil versionado."""

    def __init__(self, cadeias: Mapping[PapelAgente, CadeiaModelos]):
        self._cadeias = dict(cadeias)

    def para(self, papel: PapelAgente) -> CadeiaModelos | None:
        return self._cadeias.get(papel)
