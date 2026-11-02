"""Veredito e pedido de revalidação da resposta (ADR-0025)."""

from dataclasses import dataclass
from enum import StrEnum

from rag_fabrica.dominio.resposta.agentes.leitura import especialista, ler_json
from rag_fabrica.dominio.resposta.agentes.plano import TarefaAgente


class VereditoInvalido(ValueError):
    pass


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
            bruto = ler_json(texto)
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
            papel = especialista(pedido.get("agente"))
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
