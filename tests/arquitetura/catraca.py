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
    # Exceções permanentes da R17: funções genéricas da view, previstas em `app/utils.py` na árvore
    # aprovada, com um só chamador hoje. Saem da lista quando um segundo módulo as usar.
    "utils": {
        "app/utils.py:duracao (usado por 1 módulos do pacote)": (
            1, "Genérica (timedelta → texto); só a página Repositórios a chama; os testes a importam."
        ),
        "app/utils.py:faixa_de_data (usado por 1 módulos do pacote)": (
            1, "Genérica (datas → faixa); só a página do chat a chama; os testes a importam."
        ),
        "app/utils.py:sem_acento (usado por 1 módulos do pacote)": (
            1, "Genérica (texto → texto); só `formatters/conversas.py` a chama."
        ),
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
