"""O orquestrador: lê a pergunta como dado e devolve o plano em JSON (SPEC-039).

Sem plano, a pergunta segue o modo simples: falha da chamada, JSON inválido,
plano vazio ou orçamento esgotado dão `None`, e a etapa fica no registro.
"""

from collections.abc import Sequence

from rag_fabrica.aplicacao.resposta.chamadas import Chamadas
from rag_fabrica.aplicacao.resposta.multiagente.prompts import INSTRUCOES_ORQUESTRADOR, montar_plano
from rag_fabrica.dominio import Documento, RepositorioIndexado
from rag_fabrica.dominio.resposta.agentes import ESFORCO_POR_PAPEL, PapelAgente, Plano, PlanoInvalido, SituacaoEtapa
from rag_fabrica.portas import ModeloEscolhido

# O plano é escolha, não criação: temperatura fixa, fora do perfil.
TEMPERATURA_PLANO = 0.0


def planejar(
    chamadas: Chamadas,
    escolhido: ModeloEscolhido,
    pergunta: str,
    escopo: Sequence[RepositorioIndexado],
    documentos: Sequence[Documento],
    instrucoes: str = INSTRUCOES_ORQUESTRADOR,
) -> Plano | None:
    """`instrucoes` muda só na variante sem raciocínio da avaliação (SPEC-057)."""
    try:
        geracao = chamadas.gerar(
            PapelAgente.ORQUESTRADOR,
            escolhido,
            instrucoes,
            montar_plano(pergunta, escopo, documentos),
            TEMPERATURA_PLANO,
            formato_json=True,
            esforco=ESFORCO_POR_PAPEL[PapelAgente.ORQUESTRADOR],
        )
    except Exception as erro:
        # A falha e o orçamento esgotado já estão na etapa.
        chamadas.propagar_sobrecarga(erro)
        return None
    try:
        return Plano.de_json(geracao.texto)
    except PlanoInvalido as erro:
        chamadas.marcar(geracao, SituacaoEtapa.INVALIDA, str(erro))
        return None
