"""Tabela: os argumentos do `st.dataframe` com vazio em "—", datas no fuso da Fábrica e cor por situação (SPEC-030, SPEC-049)."""

import streamlit as st

from rag_fabrica.composicao import FUSO


def colunas_de_data(*nomes: str) -> dict:
    """Datas em dd/mm/aaaa hh:mm, no fuso da Fábrica, em vez de UTC com o deslocamento."""
    return {n: st.column_config.DatetimeColumn(format="DD/MM/YYYY HH:mm", timezone=str(FUSO)) for n in nomes}


VAZIO = "—"


def tabela(linhas: list[dict], *datas: str) -> dict:
    """Os argumentos do `st.dataframe`: sem índice, com "—" no vazio e as datas no fuso da Fábrica.

    O `st.dataframe` mostra "None" no vazio, em inglês, e não tem opção para outro texto
    (SPEC-030, R11). A coluna de data sem vazio segue tipada, com a ordenação de data; a que
    tem vazio vira texto já formatado.
    """
    colunas = {c for linha in linhas for c in linha}
    com_vazio = {c for c in colunas if any(l.get(c) is None for l in linhas)}
    # Número com vazio vira texto de propósito, alinhado à direita como número.
    numeros = {
        c for c in com_vazio - set(datas)
        if any(isinstance(l.get(c), int | float) and not isinstance(l.get(c), bool) for l in linhas)
    }

    def celula(coluna: str, valor):
        if valor is None:
            return VAZIO
        if coluna in datas and coluna in com_vazio:
            return f"{valor.astimezone(FUSO):%d/%m/%Y %H:%M}"
        return str(valor) if coluna in numeros else valor

    config = colunas_de_data(*(c for c in datas if c not in com_vazio))
    config |= {c: st.column_config.TextColumn(alignment="right") for c in numeros}
    return {
        "data": [{c: celula(c, v) for c, v in linha.items()} for linha in linhas],
        "hide_index": True,
        "column_config": config,
    }


# Cor da linha pela situação no índice (SPEC-049). Fundo translúcido: lê bem no tema claro e no escuro,
# e a coluna Situação repete o sinal em texto (a cor nunca é o único sinal).
COR_NO_INDICE = "background-color: rgba(33, 195, 84, 0.16)"


COR_DISPONIVEL = "background-color: rgba(255, 189, 69, 0.22)"


COR_FORA = "background-color: rgba(128, 132, 149, 0.16)"


DISPONIVEL = "disponível para ingerir"


FORA_DO_INDICE = "fora do índice"


def cor_da_situacao(situacao: str) -> str:
    if situacao == DISPONIVEL:
        return COR_DISPONIVEL
    if situacao == FORA_DO_INDICE:
        return COR_FORA
    return COR_NO_INDICE


def colorir_situacao(argumentos: dict) -> dict:
    """Os argumentos de `tabela` com cada linha na cor da coluna Situação."""
    import pandas as pd

    quadro = pd.DataFrame(argumentos["data"])
    if quadro.empty or "Situação" not in quadro:
        return argumentos
    estilo = quadro.style.apply(lambda linha: [cor_da_situacao(linha["Situação"])] * len(linha), axis=1)
    return argumentos | {"data": estilo}
