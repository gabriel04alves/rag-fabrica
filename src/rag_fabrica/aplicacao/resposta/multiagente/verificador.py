"""O verificador confere a resposta contra os trechos citados antes da entrega (SPEC-039).

Afirmação sobre o projeto sem `[n]` ou com `[geral]` é erro (ADR-0026). Na
dúvida de uma classe, o verificador aciona o especialista dela uma única vez,
com uma busca dirigida. Se o verificador falhar, a resposta sai sem verificação,
e o registro diz isso.
"""

import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass

from rag_fabrica.aplicacao.resposta.chamadas import Chamadas
from rag_fabrica.aplicacao.resposta.multiagente.prompts import (
    INSTRUCOES_REVALIDACAO,
    INSTRUCOES_VERIFICADOR,
    montar_revalidacao,
    montar_verificacao,
)
from rag_fabrica.dominio import Trecho, separar_diagramas
from rag_fabrica.dominio.resposta.agentes import (
    ESFORCO_POR_PAPEL,
    PapelAgente,
    SituacaoEtapa,
    SituacaoVeredito,
    TarefaAgente,
    Veredito,
    VereditoInvalido,
)
from rag_fabrica.portas import ModeloEscolhido

# Conferir é escolha, não criação: temperatura fixa, fora do perfil.
TEMPERATURA_VERIFICACAO = 0.0

_CITACAO = re.compile(r"\[(\d+)\]")


@dataclass(frozen=True)
class Verificacao:
    texto: str
    situacao: SituacaoVeredito
    problemas: tuple[str, ...] = ()
    revalidada: TarefaAgente | None = None  # o pedido atendido, se houve


def citados(texto: str, numerados: Sequence[tuple[int, Trecho]]) -> list[tuple[int, Trecho]]:
    """Os trechos que o texto cita fora dos diagramas, na ordem dos números."""
    numeros = {
        int(n)
        for segmento in separar_diagramas(texto)
        if not segmento.diagrama
        for n in _CITACAO.findall(segmento.bruto)
    }
    return [(n, t) for n, t in numerados if n in numeros]


def verificar(
    chamadas: Chamadas,
    escolher: Callable[[PapelAgente], ModeloEscolhido],
    resposta: str,
    numerados: Sequence[tuple[int, Trecho]],
    ramos_padrao: Mapping[str, str],
    buscar: Callable[[TarefaAgente], Sequence[tuple[int, Trecho]]],
) -> Verificacao:
    """Confere a resposta; `buscar` faz a busca dirigida da revalidação e numera o que achar."""
    try:
        geracao = chamadas.gerar(
            PapelAgente.VERIFICADOR,
            escolher(PapelAgente.VERIFICADOR),
            INSTRUCOES_VERIFICADOR,
            montar_verificacao(resposta, citados(resposta, numerados), ramos_padrao),
            TEMPERATURA_VERIFICACAO,
            formato_json=True,
            esforco=ESFORCO_POR_PAPEL[PapelAgente.VERIFICADOR],
            trechos=len(numerados),
        )
    except Exception as erro:
        # Falha ou orçamento esgotado, já na etapa: a resposta sai como veio.
        chamadas.propagar_sobrecarga(erro)
        return Verificacao(resposta, SituacaoVeredito.NAO_VERIFICADA)
    try:
        veredito = Veredito.de_json(geracao.texto)
    except VereditoInvalido as erro:
        chamadas.marcar(geracao, SituacaoEtapa.INVALIDA, str(erro))
        return Verificacao(resposta, SituacaoVeredito.NAO_VERIFICADA)
    verificacao = Verificacao(veredito.resposta, veredito.situacao, veredito.problemas)
    # Uma revalidação por pergunta: o verificador roda uma vez e pede no máximo uma.
    if veredito.revalidar is None:
        return verificacao
    return _revalidar(chamadas, escolher, verificacao, veredito.revalidar, numerados, ramos_padrao, buscar)


def _revalidar(
    chamadas: Chamadas,
    escolher: Callable[[PapelAgente], ModeloEscolhido],
    verificacao: Verificacao,
    tarefa: TarefaAgente,
    numerados: Sequence[tuple[int, Trecho]],
    ramos_padrao: Mapping[str, str],
    buscar: Callable[[TarefaAgente], Sequence[tuple[int, Trecho]]],
) -> Verificacao:
    if chamadas.restantes == 0:
        return verificacao
    novos = list(buscar(tarefa))
    if not novos:
        return verificacao
    ja = {n for n, _ in novos}
    contexto = novos + [par for par in citados(verificacao.texto, numerados) if par[0] not in ja]
    duvida = "; ".join(verificacao.problemas) or tarefa.subpergunta
    try:
        geracao = chamadas.gerar(
            PapelAgente.REVALIDACAO,
            escolher(tarefa.papel),
            INSTRUCOES_REVALIDACAO,
            montar_revalidacao(verificacao.texto, f"{duvida}\nSubpergunta: {tarefa.subpergunta}", contexto, ramos_padrao),
            TEMPERATURA_VERIFICACAO,
            esforco=ESFORCO_POR_PAPEL[PapelAgente.REVALIDACAO],
            trechos=len(novos),
        )
    except Exception as erro:
        chamadas.propagar_sobrecarga(erro)
        return verificacao
    texto = geracao.texto.strip()
    if not texto:
        return verificacao
    return Verificacao(texto, SituacaoVeredito.REVALIDADA, verificacao.problemas, tarefa)
