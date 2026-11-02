"""Registro de uma chamada ao LLM e de sua situação (RNF03, RNF09)."""

from dataclasses import dataclass
from enum import StrEnum

from rag_fabrica.dominio.resposta.agentes.papeis import Esforco, PapelAgente


class SituacaoEtapa(StrEnum):
    OK = "ok"
    SOBRECARGA = "sobrecarga"  # o provedor não respondeu, e o próximo modelo da cadeia foi chamado
    SEM_EVIDENCIA = "sem-evidencia"  # o especialista não achou o que responder
    FALHA = "falha"
    INVALIDA = "invalida"  # a chamada voltou, mas o JSON não serviu
    ORCAMENTO = "orcamento"  # não chamada: o teto de chamadas acabou


@dataclass(frozen=True)
class Etapa:
    """Uma chamada ao LLM numa pergunta, para o registro (RNF03, RNF09)."""

    ordem: int
    papel: PapelAgente
    esforco: Esforco | None  # nulo no modo simples, que usa o modelo do perfil
    modelo: str  # `provedor:modelo`, ou o modelo do perfil
    situacao: SituacaoEtapa
    latencia_ms: int | None  # nula no modo simples, que mede só a consulta inteira
    tokens_entrada: int | None = None
    tokens_saida: int | None = None
    trechos: int = 0  # quantos trechos de evidência a etapa recebeu
    erro: str | None = None
