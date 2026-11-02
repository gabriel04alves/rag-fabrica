"""Diagramas mermaid nas respostas (RF07).

A resposta é guardada como o modelo escreveu; a separação em texto e
diagramas serve para desenhar no chat e para não ler um nó `A[1]` como
citação (RF12). Sem parser de mermaid em Python, a conferência é
conservadora: pega o erro comum do modelo e recusa o que pode virar link
ou mudar a configuração, porque o contexto é dado, não instrução.
"""

import re
from dataclasses import dataclass

LINHAS_MAXIMAS = 60

_BLOCO = re.compile(
    r"^ {0,3}```[ \t]*mermaid[ \t]*\n(?P<codigo>.*?)(?:^ {0,3}```[ \t]*(?:\n|\Z)|(?P<aberto>\Z))",
    re.MULTILINE | re.DOTALL,
)
_CABECALHO = re.compile(
    r"(?:flowchart|graph)[ \t]+(?:TB|TD|BT|RL|LR)\b.*"
    r"|(?:sequenceDiagram|classDiagram|stateDiagram-v2|erDiagram)[ \t]*"
)
_PROIBIDO = re.compile(r"^\s*click\b|%%\{", re.MULTILINE)
# Cardinalidade do erDiagram, como `||--o{` e `}|..|{`: chaves que não abrem bloco.
_CARDINALIDADE = re.compile(r"[|}o]{1,2}(?:--|\.\.)[|{o]{1,2}")
_PARES = {"]": "[", ")": "(", "}": "{"}


@dataclass(frozen=True)
class Segmento:
    texto: str  # o texto, ou o código do diagrama sem as cercas
    bruto: str  # como veio na resposta, com as cercas
    diagrama: bool = False
    valido: bool = False  # só faz sentido no diagrama


def separar_diagramas(texto: str) -> list[Segmento]:
    """Texto e blocos ```mermaid, na ordem; um bloco sem fechamento vai até o fim."""
    segmentos = []
    inicio = 0
    for bloco in _BLOCO.finditer(texto):
        if bloco.start() > inicio:
            antes = texto[inicio : bloco.start()]
            segmentos.append(Segmento(antes, antes))
        codigo = bloco.group("codigo")
        valido = bloco.group("aberto") is None and diagrama_valido(codigo)
        segmentos.append(Segmento(codigo, bloco.group(0), diagrama=True, valido=valido))
        inicio = bloco.end()
    if inicio < len(texto) or not segmentos:
        resto = texto[inicio:]
        segmentos.append(Segmento(resto, resto))
    return segmentos


def diagrama_valido(codigo: str) -> bool:
    linhas = [linha.strip() for linha in codigo.strip().splitlines()]
    if not linhas or len(linhas) > LINHAS_MAXIMAS or _PROIBIDO.search(codigo):
        return False
    conteudo = [linha for linha in linhas if linha and not linha.startswith("%%")]
    if not conteudo or not _CABECALHO.fullmatch(conteudo[0]):
        return False
    corpo = "\n".join(conteudo[1:])
    if conteudo[0].startswith("erDiagram"):
        corpo = _CARDINALIDADE.sub(" ", corpo)
    fluxograma = conteudo[0].startswith(("flowchart", "graph"))
    return _balanceado(corpo, fluxograma)


def _balanceado(corpo: str, fluxograma: bool) -> bool:
    """Colchetes, parênteses, chaves e aspas fecham, fora das aspas.

    No fluxograma, um parêntese ou colchete dentro de um rótulo sem aspas,
    como `A[Login (OAuth)]`, quebra o mermaid; formas como `A[(Banco)]`
    abrem um par logo depois do outro e são aceitas.
    """
    pilha: list[str] = []
    aspas = False
    anterior = ""
    for caractere in corpo:
        if caractere == '"':
            aspas = not aspas
        elif aspas:
            pass
        elif caractere in "[({":
            if fluxograma and pilha and anterior not in "[({":
                return False
            pilha.append(caractere)
        elif caractere in _PARES:
            if not pilha or pilha.pop() != _PARES[caractere]:
                return False
        anterior = caractere
    return not pilha and not aspas
