"""A saída do modelo: citações, abstenção do modelo e recusa da política (RF12, RF14, RF10)."""

import re
from collections.abc import Mapping, Sequence

from rag_fabrica.aplicacao.resposta.prompt import MARCADOR_ABSTENCAO, MARCADOR_POLITICA
from rag_fabrica.dominio import Fonte, OrigemAbstencao, Resposta, Trecho, separar_diagramas

RECUSA_DA_POLITICA = "Essa pergunta está fora da política de resposta definida para o sistema."

RESPOSTA_SEM_TRECHOS = (
    "Não encontrei nos repositórios do escopo evidência suficiente para responder a essa pergunta."
)

_CITACAO = re.compile(r"\[(\d+)\]")
# O modelo às vezes junta citações, como "[5, 7, 8]"; vira "[5][7][8]" antes de renumerar.
_CITACAO_EM_LISTA = re.compile(r"\[(\d+(?:\s*,\s*\d+)+)\]")


def abstencao_do_modelo(texto: str) -> Resposta | None:
    """Abstenção quando o modelo abre com o marcador; o que falta vem depois (RF14).

    Sem fontes: os trechos não sustentam nada, e mostrá-los faria a abstenção
    parecer resposta (RF12). Eles continuam no registro da consulta.
    """
    texto = texto.lstrip()
    if not texto.startswith(MARCADOR_ABSTENCAO):
        return None
    falta = texto.removeprefix(MARCADOR_ABSTENCAO).strip()
    mensagem = f"{RESPOSTA_SEM_TRECHOS}\n\n{falta}" if falta else RESPOSTA_SEM_TRECHOS
    return Resposta(
        mensagem, fontes=[], fontes_citadas=False, abstencao=True, origem_abstencao=OrigemAbstencao.MODELO
    )


def recusa_da_politica(texto: str) -> Resposta | None:
    """Abstenção pela política quando o modelo abre com o marcador de recusa (RF10, RF14).

    Sem fontes, como a abstenção do modelo (RF12): o que foi recuperado não sustenta
    uma recusa. A origem própria separa a recusa da falta de evidência nas métricas.
    Vem antes da conferência de `SEM_EVIDENCIA`.
    """
    texto = texto.lstrip()
    if not texto.startswith(MARCADOR_POLITICA):
        return None
    frase = texto.removeprefix(MARCADOR_POLITICA).strip()
    mensagem = f"{RECUSA_DA_POLITICA}\n\n{frase}" if frase else RECUSA_DA_POLITICA
    return Resposta(
        mensagem, fontes=[], fontes_citadas=False, abstencao=True, origem_abstencao=OrigemAbstencao.POLITICA
    )


def com_fontes(texto: str, trechos: Sequence[Trecho], ramos_padrao: Mapping[str, str]) -> Resposta:
    """Fontes citadas, na ordem em que aparecem, com o texto renumerado (RF12).

    Fontes com o mesmo link viram uma só: dois chunks da mesma issue são uma
    citação da issue. Um número fora dos trechos não vira link.
    """
    fontes: dict[str, Fonte] = {}
    novo_numero: dict[int, int] = {}

    def renumerar(citacao: re.Match) -> str:
        n = int(citacao.group(1))
        if not 1 <= n <= len(trechos):
            return citacao.group(0)
        if n not in novo_numero:
            chunk = trechos[n - 1].chunk
            fonte = chunk.fonte(ramos_padrao.get(chunk.origem, ""))
            fontes.setdefault(fonte.permalink(), fonte)
            novo_numero[n] = list(fontes).index(fonte.permalink()) + 1
        return f"[{novo_numero[n]}]"

    def citar(trecho: str) -> str:
        trecho = _CITACAO_EM_LISTA.sub(
            lambda lista: "".join(f"[{n.strip()}]" for n in lista.group(1).split(",")), trecho
        )
        return _CITACAO.sub(renumerar, trecho)

    # Dentro do diagrama, um nó `A[1]` não é citação: o bloco fica como veio (RF07).
    texto = "".join(
        segmento.bruto if segmento.diagrama else citar(segmento.bruto)
        for segmento in separar_diagramas(texto)
    )
    if fontes:
        return Resposta(texto, list(fontes.values()))
    # O modelo não citou: mostra o que foi consultado, para manter a fonte (RF12).
    consultadas: dict[str, Fonte] = {}
    for trecho in trechos:
        chunk = trecho.chunk
        fonte = chunk.fonte(ramos_padrao.get(chunk.origem, ""))
        consultadas.setdefault(fonte.permalink(), fonte)
    return Resposta(texto, list(consultadas.values()), fontes_citadas=False)
