"""Funções genéricas que mais de um módulo dos ativos usa (R17)."""

def contagem(n: int, singular: str) -> str:
    return f"{n} {singular}{'s' if n != 1 else ''}"
