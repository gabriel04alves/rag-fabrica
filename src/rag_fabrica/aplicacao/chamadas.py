"""As chamadas ao LLM de uma pergunta: cada uma vira uma etapa do registro (SPEC-039).

Com teto, nenhuma chamada passa dele, nem com especialistas em paralelo: a
reserva da vaga é atômica (ADR-0025). Sem teto, o modo simples só registra.
Sem relógio, a etapa fica sem latência: o modo simples mede só a consulta
inteira, como antes da SPEC-039.
"""

import threading

from rag_fabrica.dominio import Geracao
from rag_fabrica.dominio.agentes import Esforco, Etapa, PapelAgente, SituacaoEtapa
from rag_fabrica.portas import ModeloEscolhido, Relogio


class OrcamentoEsgotado(Exception):
    """O teto de chamadas da pergunta acabou; a etapa não foi chamada."""


class Chamadas:
    def __init__(self, relogio: Relogio | None = None, teto: int | None = None):
        self._relogio = relogio
        self._teto = teto
        self._trava = threading.Lock()
        self._etapas: list[Etapa] = []
        self._geracoes: dict[int, Geracao] = {}  # pela ordem da etapa
        self._usadas = 0

    @property
    def usadas(self) -> int:
        """Chamadas feitas ao LLM, com sucesso ou com erro."""
        return self._usadas

    @property
    def restantes(self) -> int | None:
        return None if self._teto is None else self._teto - self._usadas

    @property
    def etapas(self) -> list[Etapa]:
        with self._trava:
            return sorted(self._etapas, key=lambda e: e.ordem)

    @property
    def geracoes(self) -> list[Geracao]:
        with self._trava:
            return [self._geracoes[o] for o in sorted(self._geracoes)]

    def gerar(
        self,
        papel: PapelAgente,
        escolhido: ModeloEscolhido,
        instrucoes: str,
        conteudo: str,
        temperatura: float,
        formato_json: bool = False,
        esforco: Esforco | None = None,
        trechos: int = 0,
    ) -> Geracao:
        with self._trava:
            ordem = len(self._etapas) + 1
            if self._teto is not None and self._usadas >= self._teto:
                self._etapas.append(
                    Etapa(ordem, papel, esforco, escolhido.identificador, SituacaoEtapa.ORCAMENTO, None, trechos=trechos)
                )
                raise OrcamentoEsgotado(f"Teto de {self._teto} chamadas ao LLM na pergunta")
            self._usadas += 1
            # A vaga na ordem fica reservada: a etapa entra quando a chamada voltar.
            self._etapas.append(Etapa(ordem, papel, esforco, escolhido.identificador, SituacaoEtapa.OK, None))
        inicio = self._relogio.segundos() if self._relogio else 0.0
        # O argumento só vai quando pedido: geradores anteriores à SPEC-039 não o têm.
        extra = {"formato_json": True} if formato_json else {}
        try:
            geracao = escolhido.gerador.gerar(instrucoes, conteudo, escolhido.modelo, temperatura, **extra)
        except Exception as erro:
            self._fechar(ordem, inicio, SituacaoEtapa.FALHA, trechos, erro=f"{type(erro).__name__}: {erro}")
            raise
        self._fechar(ordem, inicio, SituacaoEtapa.OK, trechos, geracao)
        return geracao

    def marcar(self, geracao: Geracao, situacao: SituacaoEtapa, erro: str | None = None) -> None:
        """Muda a situação da etapa que gerou `geracao`, como o JSON inválido."""
        with self._trava:
            ordem = next(o for o, g in self._geracoes.items() if g is geracao)
            i = next(i for i, e in enumerate(self._etapas) if e.ordem == ordem)
            etapa = self._etapas[i]
            self._etapas[i] = Etapa(
                etapa.ordem, etapa.papel, etapa.esforco, etapa.modelo, situacao, etapa.latencia_ms,
                etapa.tokens_entrada, etapa.tokens_saida, etapa.trechos, erro,
            )

    def _fechar(
        self,
        ordem: int,
        inicio: float,
        situacao: SituacaoEtapa,
        trechos: int,
        geracao: Geracao | None = None,
        erro: str | None = None,
    ) -> None:
        latencia = round((self._relogio.segundos() - inicio) * 1000) if self._relogio else None
        with self._trava:
            i = next(i for i, e in enumerate(self._etapas) if e.ordem == ordem)
            etapa = self._etapas[i]
            self._etapas[i] = Etapa(
                ordem, etapa.papel, etapa.esforco, etapa.modelo, situacao, latencia,
                geracao.tokens_entrada if geracao else None,
                geracao.tokens_saida if geracao else None,
                trechos, erro,
            )
            if geracao is not None:
                self._geracoes[ordem] = geracao
