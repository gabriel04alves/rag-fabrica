"""Exceções temporárias do retrato inicial, com motivo e teto que não cresce."""

EXCECOES = {
    "modulos": {
    },
    "classes": {
    },
    "funcoes": {
    },
    "pastas": {
    },
    "init": {
    },
    "all": {
    },
    "privados": {
    },
    "type_checking": {
    },
    "nomes": {
    },
    "utils": {
    },
}


def conferir(regra: str, encontrados: set[str]) -> None:
    """Recusa violações novas e exceções que já podem sair da catraca."""
    esperados = set(EXCECOES.get(regra, {}))
    assert encontrados == esperados, (
        f"{regra}: novas violações={sorted(encontrados - esperados)}; "
        f"remova exceções resolvidas={sorted(esperados - encontrados)}"
    )
    assert all(EXCECOES[regra].values()), f"{regra}: exceção sem motivo"
