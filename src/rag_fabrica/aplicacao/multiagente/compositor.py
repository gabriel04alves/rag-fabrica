"""O compositor: junta as partes numa resposta didática, com a origem de cada afirmação (SPEC-039, ADR-0026).

`[n]` marca o material da Fábrica e vira link; `[geral]` marca o conhecimento do
modelo e nunca vira fonte. Sem evidência no escopo, a resposta diz que não achou
e pode ensinar o conceito geral. Quando o orçamento acaba ou a chamada falha, a
resposta sai com as partes já prontas.
"""

import re
from collections.abc import Mapping, Sequence

from rag_fabrica.aplicacao.chamadas import Chamadas
from rag_fabrica.aplicacao.multiagente.especialistas import Parte
from rag_fabrica.aplicacao.multiagente.prompts import (
    ROTULOS_PARTES,
    instrucoes_compositor,
    instrucoes_sem_evidencia,
    montar_composicao,
    montar_sem_evidencia,
)
from rag_fabrica.dominio import Trecho
from rag_fabrica.dominio.agentes import ESFORCO_POR_PAPEL, Estilo, PapelAgente
from rag_fabrica.portas import ModeloEscolhido

ABERTURA_SEM_EVIDENCIA = "Não encontrei isso nos repositórios do escopo."

# Sem trecho, um número entre colchetes não aponta para nada (RF12).
_NUMERO = re.compile(r"\s?\[\d+\]")


def compor(
    chamadas: Chamadas,
    escolhido: ModeloEscolhido,
    pergunta: str,
    partes: Sequence[Parte],
    fontes: Sequence[tuple[int, Trecho]],
    ramos_padrao: Mapping[str, str],
    estilo: Estilo,
    temperatura: float,
    mapa: Sequence[tuple[int, Trecho]] = (),
    segredo_na_pergunta: bool = False,
    ramo: str | None = None,
) -> tuple[str, bool]:
    """O texto da resposta e se o compositor o escreveu; falso quando são as partes prontas."""
    prontas = [(p.papel, p.analise) for p in partes if p.analise]
    assert prontas, "O compositor só roda com alguma parte pronta"
    try:
        geracao = chamadas.gerar(
            PapelAgente.COMPOSITOR,
            escolhido,
            instrucoes_compositor(estilo),
            montar_composicao(pergunta, prontas, fontes, ramos_padrao, mapa, segredo_na_pergunta, ramo),
            temperatura,
            esforco=ESFORCO_POR_PAPEL[PapelAgente.COMPOSITOR],
            trechos=len(fontes),
        )
    except Exception as erro:
        # Falha ou orçamento esgotado, já na etapa: as partes saem como estão.
        chamadas.propagar_sobrecarga(erro)
        return partes_prontas(prontas), False
    return geracao.texto.strip(), True


def partes_prontas(prontas: Sequence[tuple[PapelAgente, str]]) -> str:
    return "\n\n".join(f"**{ROTULOS_PARTES[papel]}**\n\n{analise}" for papel, analise in prontas)


def compor_sem_evidencia(
    chamadas: Chamadas,
    escolhido: ModeloEscolhido,
    pergunta: str,
    estilo: Estilo,
    temperatura: float,
    segredo_na_pergunta: bool = False,
) -> str:
    """Abre dizendo que não achou e, se der, ensina o conceito geral só com `[geral]` (RF14)."""
    try:
        geracao = chamadas.gerar(
            PapelAgente.COMPOSITOR,
            escolhido,
            instrucoes_sem_evidencia(estilo),
            montar_sem_evidencia(pergunta, segredo_na_pergunta),
            temperatura,
            esforco=ESFORCO_POR_PAPEL[PapelAgente.COMPOSITOR],
        )
    except Exception as erro:
        chamadas.propagar_sobrecarga(erro)
        return ABERTURA_SEM_EVIDENCIA
    texto = _NUMERO.sub("", geracao.texto).strip()
    return f"{ABERTURA_SEM_EVIDENCIA}\n\n{texto}" if texto else ABERTURA_SEM_EVIDENCIA
