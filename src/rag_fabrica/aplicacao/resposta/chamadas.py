"""As chamadas ao LLM de uma pergunta: cada uma vira uma etapa do registro (SPEC-039).

Com teto, nenhuma chamada passa dele, nem com especialistas em paralelo: a
reserva da vaga é atômica (ADR-0025). Sem teto, o modo simples só registra.
Sem relógio, a etapa fica sem latência: o modo simples mede só a consulta
inteira, como antes da SPEC-039.

Com observador, o modo desenvolvedor, cada chamada é avisada ao fechar, com a
entrada e a saída; o observador não muda a resposta nem o registro.

Com uma cadeia de modelos, a sobrecarga do provedor passa ao próximo modelo;
cada tentativa é uma etapa e uma vaga do teto (SPEC-042, ADR-0028). Sem
fallback, o modo avaliação, só o primeiro modelo responde (RF19).
"""

import threading
from dataclasses import replace

from rag_fabrica.aplicacao.segredos import sem_segredos
from rag_fabrica.dominio import Geracao
from rag_fabrica.dominio.resposta.agentes import Esforco, Etapa, PapelAgente, SituacaoEtapa
from rag_fabrica.dominio.resposta.depuracao import EventoDepuracao, TipoEvento
from rag_fabrica.portas import CadeiaModelos, ModeloEscolhido, Observador, ProvedorIndisponivel, Relogio


class OrcamentoEsgotado(Exception):
    """O teto de chamadas da pergunta acabou; a etapa não foi chamada."""


class Chamadas:
    def __init__(
        self,
        relogio: Relogio | None = None,
        teto: int | None = None,
        observador: Observador | None = None,
        fallback: bool = True,
    ):
        self._relogio = relogio
        self._fallback = fallback
        self._teto = teto
        self._observador = observador
        self._trava = threading.Lock()
        self._etapas: list[Etapa] = []
        self._geracoes: dict[int, Geracao] = {}  # pela ordem da etapa
        self._usadas = 0

    @property
    def usadas(self) -> int:
        """Chamadas feitas ao LLM, com sucesso ou com erro."""
        return self._usadas

    @property
    def fallback(self) -> bool:
        return self._fallback

    def propagar_sobrecarga(self, erro: Exception) -> None:
        """Sem fallback, a sobrecarga derruba a pergunta em vez de degradar a resposta (RF19).

        Os papéis engolem a falha para seguir com o que têm; na avaliação, isso
        mudaria a resposta sem trocar de modelo, e a rodada precisa refazer a pergunta.
        """
        if not self._fallback and isinstance(erro, ProvedorIndisponivel):
            raise erro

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
        escolhido: ModeloEscolhido | CadeiaModelos,
        instrucoes: str,
        conteudo: str,
        temperatura: float,
        formato_json: bool = False,
        esforco: Esforco | None = None,
        trechos: int = 0,
    ) -> Geracao:
        modelos = escolhido.modelos if isinstance(escolhido, CadeiaModelos) else (escolhido,)
        if not self._fallback:
            modelos = modelos[:1]
        for i, modelo in enumerate(modelos):
            ha_proximo = i < len(modelos) - 1
            try:
                return self._gerar_um(
                    papel, modelo, instrucoes, conteudo, temperatura, formato_json, esforco, trechos, ha_proximo
                )
            except ProvedorIndisponivel:
                if not ha_proximo:
                    raise
        raise AssertionError("inalcançável")

    def _gerar_um(
        self,
        papel: PapelAgente,
        escolhido: ModeloEscolhido,
        instrucoes: str,
        conteudo: str,
        temperatura: float,
        formato_json: bool,
        esforco: Esforco | None,
        trechos: int,
        ha_proximo: bool,
    ) -> Geracao:
        with self._trava:
            ordem = len(self._etapas) + 1
            if self._teto is not None and self._usadas >= self._teto:
                etapa = Etapa(
                    ordem, papel, esforco, escolhido.identificador, SituacaoEtapa.ORCAMENTO, None, trechos=trechos
                )
                self._etapas.append(etapa)
                self._avisar_chamada(etapa, instrucoes, conteudo)
                raise OrcamentoEsgotado(f"Teto de {self._teto} chamadas ao LLM na pergunta")
            self._usadas += 1
            # A vaga na ordem fica reservada: a etapa entra quando a chamada voltar.
            reservada = Etapa(ordem, papel, esforco, escolhido.identificador, SituacaoEtapa.OK, None, trechos=trechos)
            self._etapas.append(reservada)
        if self._observador is not None:
            # O painel mostra o que está rodando antes da resposta, que pode demorar.
            self.avisar(
                EventoDepuracao(
                    TipoEvento.INICIO, papel.value, papel, instrucoes=instrucoes, entrada=conteudo, etapa=reservada
                )
            )
        inicio = self._relogio.segundos() if self._relogio else 0.0
        # O argumento só vai quando pedido: geradores anteriores à SPEC-039 não o têm.
        extra = {"formato_json": True} if formato_json else {}
        try:
            geracao = escolhido.gerador.gerar(instrucoes, conteudo, escolhido.modelo, temperatura, **extra)
        except Exception as erro:
            # A sobrecarga com outro modelo na cadeia não é falha da etapa: o próximo assume.
            caiu = isinstance(erro, ProvedorIndisponivel) and ha_proximo
            situacao = SituacaoEtapa.SOBRECARGA if caiu else SituacaoEtapa.FALHA
            etapa = self._fechar(ordem, inicio, situacao, trechos, erro=f"{type(erro).__name__}: {erro}")
            self._avisar_chamada(etapa, instrucoes, conteudo)
            raise
        etapa = self._fechar(ordem, inicio, SituacaoEtapa.OK, trechos, geracao)
        self._avisar_chamada(etapa, instrucoes, conteudo, geracao.texto)
        return geracao

    def avisar(self, evento: EventoDepuracao) -> None:
        """Passa o evento ao observador, com os segredos mascarados (RF18).

        O depurador não pode derrubar a resposta: a falha dele é engolida.
        """
        if self._observador is None:
            return
        evento = replace(
            evento,
            detalhe=sem_segredos(evento.detalhe),
            entrada=sem_segredos(evento.entrada),
            saida=sem_segredos(evento.saida),
            etapa=replace(evento.etapa, erro=sem_segredos(evento.etapa.erro))
            if evento.etapa and evento.etapa.erro
            else evento.etapa,
        )
        try:
            self._observador(evento)
        except Exception:
            pass

    def _avisar_chamada(self, etapa: Etapa, instrucoes: str, conteudo: str, saida: str = "") -> None:
        if self._observador is not None:
            self.avisar(
                EventoDepuracao(
                    TipoEvento.CHAMADA, etapa.papel.value, etapa.papel, instrucoes=instrucoes,
                    entrada=conteudo, saida=saida, etapa=etapa,
                )
            )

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
    ) -> Etapa:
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
            return self._etapas[i]
