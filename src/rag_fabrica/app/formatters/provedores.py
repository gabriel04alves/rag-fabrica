"""Provedores de geração em linhas de tabela: a variável da chave, nunca o valor (ADR-0018, RNF05)."""

from collections.abc import Sequence

from rag_fabrica.dominio import ProvedorGeracao


def tabela_provedores(provedores: Sequence[ProvedorGeracao]) -> list[dict]:
    """A variável da chave e se ela existe, nunca o valor (RNF05)."""
    return [
        {
            "Provedor": p.nome,
            "Variável no .env": p.variavel_chave,
            "Chave": "sem chave" if p.variavel_chave is None else ("definida" if p.configurado else f"falta {p.variavel_chave}"),
        }
        for p in provedores
    ]
