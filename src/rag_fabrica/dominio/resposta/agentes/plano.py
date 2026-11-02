"""Tarefas e plano do orquestrador, sem escolha de repositório (ADR-0025)."""

from dataclasses import dataclass
from typing import Any

from rag_fabrica.dominio.resposta.agentes.leitura import especialista, ler_json
from rag_fabrica.dominio.resposta.agentes.papeis import PapelAgente, Risco


class PlanoInvalido(ValueError):
    pass


@dataclass(frozen=True)
class TarefaAgente:
    papel: PapelAgente
    subpergunta: str


@dataclass(frozen=True)
class Plano:
    """O que o orquestrador decidiu. Não tem repositório: o escopo é do usuário (B2)."""

    tarefas: tuple[TarefaAgente, ...]
    mapa: bool = False  # o compositor recebe o mapa do repositório
    historico: bool = False  # o especialista do porquê recebe a linha do tempo inteira
    risco: Risco = Risco.NENHUM

    @classmethod
    def de_json(cls, texto: str) -> "Plano":
        """Leitura tolerante: agente desconhecido ou repetido sai; sem agente válido, inválido."""
        try:
            bruto = ler_json(texto)
        except ValueError as erro:
            raise PlanoInvalido(f"O plano não é JSON: {erro}") from None
        if not isinstance(bruto, dict) or not isinstance(bruto.get("agentes"), list):
            raise PlanoInvalido("O plano precisa de um objeto com a lista 'agentes'")
        tarefas: dict[PapelAgente, TarefaAgente] = {}
        for item in bruto["agentes"]:
            if not isinstance(item, dict):
                continue
            papel = especialista(item.get("agente"))
            subpergunta = " ".join(str(item.get("subpergunta") or "").split())
            if papel and subpergunta and papel not in tarefas:
                tarefas[papel] = TarefaAgente(papel, subpergunta)
        if not tarefas:
            raise PlanoInvalido("O plano não aciona nenhum agente conhecido")
        try:
            risco = Risco(str(bruto.get("risco", "")).strip().lower())
        except ValueError:
            risco = Risco.NENHUM
        return cls(
            tarefas=tuple(tarefas.values()),
            mapa=bruto.get("mapa") is True,
            historico=bruto.get("historico") is True,
            risco=risco,
        )

    def como_dict(self) -> dict[str, Any]:
        return {
            "agentes": [{"agente": t.papel.value, "subpergunta": t.subpergunta} for t in self.tarefas],
            "mapa": self.mapa,
            "historico": self.historico,
            "risco": self.risco.value,
        }
