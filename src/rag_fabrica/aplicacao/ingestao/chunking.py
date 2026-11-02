"""Chunking por janela deslizante de linhas, e do ativo da prata aos chunks.

A janela deslizante fica na fronteira de Pareto entre custo e qualidade no
estudo de 864 configurações (arXiv 2605.04763). O teto em caracteres mantém o
chunk abaixo de 2.048 tokens, mesmo no pior caso de 2 caracteres por token. O
teto vem do ADR-0010 e não depende do modelo de embedding (ADR-0021).
"""

import hashlib
from dataclasses import dataclass, replace

from rag_fabrica.dominio import Ativo, Chunk, Repositorio


@dataclass(frozen=True)
class Janela:
    linhas: int
    sobreposicao: int
    max_caracteres: int

    @property
    def nome(self) -> str:
        """Entra no nome da collection: trocar o chunking cria collection nova."""
        return f"janela-{self.linhas}-{self.sobreposicao}"


JANELA_PADRAO = Janela(linhas=60, sobreposicao=15, max_caracteres=4000)


def janelas(conteudo: str, janela: Janela) -> list[tuple[int, int, str]]:
    """Lista de (linha inicial, linha final, texto), com linhas contadas de 1."""
    linhas = conteudo.splitlines()
    resultado = []
    inicio = 0
    while inicio < len(linhas):
        fim, texto = _maior_janela(linhas, inicio, janela)
        if texto.strip():
            resultado.append((inicio + 1, fim, texto))
        if fim >= len(linhas):
            break
        # Janela encurtada pelo teto sobrepõe proporcionalmente menos.
        inicio = fim - min(janela.sobreposicao, (fim - inicio) // 4)
    return resultado


def _maior_janela(linhas: list[str], inicio: int, janela: Janela) -> tuple[int, str]:
    fim = inicio
    tamanho = 0
    limite = min(inicio + janela.linhas, len(linhas))
    while fim < limite:
        acrescimo = len(linhas[fim]) + (1 if fim > inicio else 0)
        if tamanho + acrescimo > janela.max_caracteres:
            break
        tamanho += acrescimo
        fim += 1
    if fim == inicio:  # uma linha sozinha passa do teto
        return inicio + 1, linhas[inicio][: janela.max_caracteres]
    return fim, "\n".join(linhas[inicio:fim])


def janelas_com_cabecalho(
    conteudo: str, janela: Janela, cabecalho: str
) -> list[tuple[int, int, str]]:
    """Janelas em que o cabeçalho do ativo se repete a partir do segundo chunk.

    Uma issue longa partida em chunks continua dizendo, em cada um, de que
    issue se trata. O teto desconta o cabeçalho, e o chunk fica no limite.
    """
    if not cabecalho:
        return janelas(conteudo, janela)
    menor = replace(janela, max_caracteres=janela.max_caracteres - len(cabecalho) - 1)
    return [
        (inicio, fim, texto if inicio == 1 else f"{cabecalho}\n{texto}")
        for inicio, fim, texto in janelas(conteudo, menor)
    ]


def chunks_do_ativo(repositorio: Repositorio, ativo: Ativo, janela: Janela) -> list[Chunk]:
    """Os chunks de um ativo, cada um com o hash do ativo inteiro."""
    hash_ativo = hashlib.sha256(ativo.texto.encode("utf-8")).hexdigest()
    return [
        Chunk(
            repositorio=repositorio,
            caminho=ativo.caminho,
            classe=ativo.classe,
            sha=ativo.sha,
            linha_inicial=inicio,
            linha_final=fim,
            texto=texto,
            hash_ativo=hash_ativo,
            tipo_fonte=ativo.tipo_fonte,
            blob=ativo.blob,
            ramos=ativo.ramos,
            ramo=ativo.ramo,
            em_andamento=ativo.em_andamento,
            autores=ativo.autores,
            data=ativo.data,
        )
        for inicio, fim, texto in janelas_com_cabecalho(ativo.texto, janela, ativo.cabecalho)
    ]
