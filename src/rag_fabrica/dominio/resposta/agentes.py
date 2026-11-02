"""Modo multiagente: papéis, esforço, plano, veredito e etapas (SPEC-039, ADR-0025).

Nenhum nome de modelo ou de provedor aqui: o esforço é um nível, e a
composição o liga a `provedor:modelo` (ADR-0021).
"""

import json
import re
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from rag_fabrica.dominio.ingestao.fontes import TipoFonte


class PapelAgente(StrEnum):
    REESCRITA = "reescrita"
    RESPOSTA = "resposta"  # a chamada única do modo simples
    ORQUESTRADOR = "orquestrador"
    CODIGO = "codigo"  # A1, com o mapa
    DOCUMENTACAO = "documentacao"  # A2 e os documentos enviados (A2/A4)
    PORQUE = "porque"  # A3, com a linha do tempo
    AUTORIA = "autoria"  # A5
    COMPOSITOR = "compositor"
    VERIFICADOR = "verificador"
    REVALIDACAO = "revalidacao"  # o especialista que o verificador aciona, uma vez


ESPECIALISTAS = (PapelAgente.CODIGO, PapelAgente.DOCUMENTACAO, PapelAgente.PORQUE, PapelAgente.AUTORIA)

# Cada especialista busca só nestes tipos de fonte; juntos, cobrem todos.
ESPECIALIDADES: dict[PapelAgente, frozenset[TipoFonte]] = {
    PapelAgente.CODIGO: frozenset({TipoFonte.CODIGO, TipoFonte.MAPA}),
    PapelAgente.DOCUMENTACAO: frozenset({TipoFonte.DOC, TipoFonte.DOCUMENTO}),
    PapelAgente.PORQUE: frozenset({TipoFonte.ISSUE, TipoFonte.PR, TipoFonte.COMMIT, TipoFonte.LINHA_DO_TEMPO}),
    PapelAgente.AUTORIA: frozenset({TipoFonte.AUTORIA}),
}


class Esforco(StrEnum):
    LEVE = "leve"
    MEDIO = "medio"
    FORTE = "forte"


ESFORCO_POR_PAPEL: dict[PapelAgente, Esforco] = {
    PapelAgente.REESCRITA: Esforco.LEVE,
    PapelAgente.ORQUESTRADOR: Esforco.LEVE,
    PapelAgente.CODIGO: Esforco.MEDIO,
    PapelAgente.DOCUMENTACAO: Esforco.MEDIO,
    PapelAgente.PORQUE: Esforco.MEDIO,
    PapelAgente.AUTORIA: Esforco.MEDIO,
    PapelAgente.VERIFICADOR: Esforco.MEDIO,
    PapelAgente.REVALIDACAO: Esforco.MEDIO,
    PapelAgente.COMPOSITOR: Esforco.FORTE,
}


class ModoResposta(StrEnum):
    SIMPLES = "simples"
    MULTIAGENTE = "multiagente"
    # O orquestrador falhou ou devolveu plano inválido, e o modo simples respondeu.
    SIMPLES_POR_FALHA = "simples-por-falha"


class Estilo(StrEnum):
    """O tom do compositor. A SPEC-040 acrescenta o técnico, pela persona."""

    DIDATICO = "didatico"


class Risco(StrEnum):
    """O que o orquestrador acha que pode dar errado na resposta."""

    VERSAO = "versao"  # versões de ramos diferentes
    ESTRUTURA = "estrutura"  # estrutura ou diagrama sem apoio
    NENHUM = "nenhum"


# Afirmação que vem do conhecimento do modelo, não do material da Fábrica (ADR-0026).
MARCA_GERAL = "[geral]"
_MARCA_GERAL = re.compile(r"\[geral\]", re.IGNORECASE)


def contar_marcas_gerais(texto: str) -> int:
    return len(_MARCA_GERAL.findall(texto))


class PlanoInvalido(ValueError):
    pass


class VereditoInvalido(ValueError):
    pass


def _ler_json(texto: str) -> Any:
    """O JSON do modelo, mesmo dentro de um bloco ```json."""
    texto = texto.strip()
    if texto.startswith("```"):
        texto = texto.split("\n", 1)[-1].rsplit("```", 1)[0]
    return json.loads(texto)


def _especialista(nome: Any) -> PapelAgente | None:
    try:
        papel = PapelAgente(str(nome).strip().lower())
    except ValueError:
        return None
    return papel if papel in ESPECIALISTAS else None


@dataclass(frozen=True)
class TarefaAgente:
    papel: PapelAgente
    subpergunta: str


@dataclass(frozen=True)
class Plano:
    """O que o orquestrador decidiu. Não tem repositório: o escopo é do usuário (B2)."""

    tarefas: tuple[TarefaAgente, ...]
    mapa: bool = False  # o compositor recebe o mapa do repositório
    historico: bool = False  # o especialista do porquê recebe a linha do tempo inteira
    risco: Risco = Risco.NENHUM

    @classmethod
    def de_json(cls, texto: str) -> "Plano":
        """Leitura tolerante: agente desconhecido ou repetido sai; sem agente válido, inválido."""
        try:
            bruto = _ler_json(texto)
        except ValueError as erro:
            raise PlanoInvalido(f"O plano não é JSON: {erro}") from None
        if not isinstance(bruto, dict) or not isinstance(bruto.get("agentes"), list):
            raise PlanoInvalido("O plano precisa de um objeto com a lista 'agentes'")
        tarefas: dict[PapelAgente, TarefaAgente] = {}
        for item in bruto["agentes"]:
            if not isinstance(item, dict):
                continue
            papel = _especialista(item.get("agente"))
            subpergunta = " ".join(str(item.get("subpergunta") or "").split())
            if papel and subpergunta and papel not in tarefas:
                tarefas[papel] = TarefaAgente(papel, subpergunta)
        if not tarefas:
            raise PlanoInvalido("O plano não aciona nenhum agente conhecido")
        try:
            risco = Risco(str(bruto.get("risco", "")).strip().lower())
        except ValueError:
            risco = Risco.NENHUM
        return cls(
            tarefas=tuple(tarefas.values()),
            mapa=bruto.get("mapa") is True,
            historico=bruto.get("historico") is True,
            risco=risco,
        )

    def como_dict(self) -> dict[str, Any]:
        return {
            "agentes": [{"agente": t.papel.value, "subpergunta": t.subpergunta} for t in self.tarefas],
            "mapa": self.mapa,
            "historico": self.historico,
            "risco": self.risco.value,
        }


class SituacaoVeredito(StrEnum):
    APROVADA = "aprovada"
    CORRIGIDA = "corrigida"
    REVALIDADA = "revalidada"  # corrigida e ajustada pelo especialista da classe
    NAO_VERIFICADA = "nao-verificada"  # o verificador falhou ou o orçamento acabou
    SEM_VERIFICACAO = "sem-verificacao"  # sem afirmação do projeto para conferir


@dataclass(frozen=True)
class Veredito:
    situacao: SituacaoVeredito
    resposta: str
    problemas: tuple[str, ...] = ()
    revalidar: TarefaAgente | None = None

    @classmethod
    def de_json(cls, texto: str) -> "Veredito":
        try:
            bruto = _ler_json(texto)
        except ValueError as erro:
            raise VereditoInvalido(f"O veredito não é JSON: {erro}") from None
        if not isinstance(bruto, dict):
            raise VereditoInvalido("O veredito precisa ser um objeto")
        try:
            situacao = SituacaoVeredito(str(bruto.get("situacao", "")).strip().lower())
        except ValueError:
            raise VereditoInvalido(f"Situação desconhecida: {bruto.get('situacao')!r}") from None
        if situacao not in (SituacaoVeredito.APROVADA, SituacaoVeredito.CORRIGIDA):
            raise VereditoInvalido(f"O verificador só aprova ou corrige: {situacao}")
        resposta = str(bruto.get("resposta") or "").strip()
        if not resposta:
            raise VereditoInvalido("O veredito veio sem a resposta")
        problemas = bruto.get("problemas") or []
        # Uma revalidação por pergunta: de uma lista de pedidos, vale o primeiro válido.
        revalidar = None
        pedidos = bruto.get("revalidar")
        for pedido in pedidos if isinstance(pedidos, list) else [pedidos]:
            if not isinstance(pedido, dict):
                continue
            papel = _especialista(pedido.get("agente"))
            subpergunta = " ".join(str(pedido.get("subpergunta") or "").split())
            if papel and subpergunta:
                revalidar = TarefaAgente(papel, subpergunta)
                break
        return cls(
            situacao=situacao,
            resposta=resposta,
            problemas=tuple(str(p) for p in problemas) if isinstance(problemas, list) else (),
            revalidar=revalidar,
        )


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
