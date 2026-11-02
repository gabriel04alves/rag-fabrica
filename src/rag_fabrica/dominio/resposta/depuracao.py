"""O rastro de uma pergunta no modo desenvolvedor, só para admin (SPEC-039).

Cada evento é um passo, na ordem em que acontece: uma chamada ao LLM, uma
busca, uma decisão do fluxo (plano, fallback, veredito) ou o fim. O rastro
mostra o que entrou e o que saiu de cada agente; não vai para o banco.
"""

from dataclasses import dataclass
from enum import StrEnum

from rag_fabrica.dominio.resposta.agentes import Etapa, PapelAgente
from rag_fabrica.dominio.resposta.trecho import Trecho


class TipoEvento(StrEnum):
    INICIO = "inicio"  # uma chamada ao LLM começou: o papel, o modelo e a entrada, ainda sem saída
    CHAMADA = "chamada"  # uma chamada ao LLM voltou, com entrada e saída; a etapa tem a ordem do início
    BUSCA = "busca"  # uma leitura do índice: busca por classe, mapa ou linha do tempo
    DECISAO = "decisao"  # o que o fluxo decidiu: plano, fallback, sem evidência, veredito
    FIM = "fim"  # o resumo da pergunta


@dataclass(frozen=True)
class EventoDepuracao:
    tipo: TipoEvento
    titulo: str
    papel: PapelAgente | None = None
    detalhe: str = ""  # uma linha sobre o passo, como o veredito ou a subpergunta
    instrucoes: str = ""
    entrada: str = ""  # com os segredos mascarados (RF18)
    saida: str = ""  # com os segredos mascarados (RF18)
    etapa: Etapa | None = None  # modelo, situação, tokens e latência da chamada
    trechos: tuple[Trecho, ...] = ()
