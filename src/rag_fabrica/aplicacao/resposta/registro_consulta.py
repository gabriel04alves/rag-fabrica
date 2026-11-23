"""Monta e registra a `Consulta` do `Responder`, com sucesso ou com erro (RF16, RF18, RNF03)."""

from collections.abc import Iterable, Sequence
from dataclasses import replace
from datetime import datetime

from rag_fabrica.aplicacao.resposta.estrategia import Registro
from rag_fabrica.aplicacao.segredos import sem_segredos
from rag_fabrica.dominio import Consulta, Perfil, RepositorioIndexado, Resposta, Usuario
from rag_fabrica.dominio.resposta.agentes import contar_marcas_gerais
from rag_fabrica.dominio.resposta.depuracao import TipoEvento
from rag_fabrica.portas import Embedder, Observador, Pseudonimizador, RegistroConsultas, Relogio


class Registrador:
    """Fecha a pergunta: grava a consulta e, com observador, avisa o fim (KM B4, RF16)."""

    def __init__(
        self, catalogo: RegistroConsultas, relogio: Relogio, pseudonimizador: Pseudonimizador, embedder: Embedder
    ):
        self._catalogo = catalogo
        self._relogio = relogio
        self._pseudonimizador = pseudonimizador
        self._embedder = embedder

    def sucesso(
        self,
        usuario: Usuario,
        escopo: Sequence[RepositorioIndexado],
        perfil: Perfil,
        inicio: float,
        registro: Registro,
        resposta: Resposta,
        observador: Observador | None,
    ) -> tuple[Resposta, Consulta]:
        """Registra a consulta e devolve a resposta com o id que liga o feedback do chat a ela (RF17).

        Devolve também a `Consulta` gravada, que a rodada de avaliação guarda (SPEC-057).
        """
        consulta_id, consulta = self._registrar(usuario, escopo, perfil, inicio, registro, resposta)
        if observador:
            desfecho = "abstenção" if resposta.abstencao else f"{len(resposta.fontes)} fontes"
            registro.avisar(TipoEvento.FIM, "Fim", detalhe=f"{self._resumo(registro, inicio)} · {desfecho}")
        return replace(resposta, consulta_id=consulta_id), consulta

    def falha(
        self,
        usuario: Usuario,
        escopo: Sequence[RepositorioIndexado],
        perfil: Perfil,
        inicio: float,
        registro: Registro,
        observador: Observador | None,
        erro: Exception,
    ) -> None:
        """A falha também é dado de uso: registra e deixa quem chama relançar a exceção."""
        self._registrar(usuario, escopo, perfil, inicio, registro, erro=erro)
        if observador:
            falhou = f"{type(erro).__name__}: {erro}"
            registro.avisar(TipoEvento.FIM, "Fim", detalhe=f"{self._resumo(registro, inicio)} · {falhou}")

    def _registrar(
        self,
        usuario: Usuario,
        escopo: Sequence[RepositorioIndexado],
        perfil: Perfil,
        inicio: float,
        registro: Registro,
        resposta: Resposta | None = None,
        erro: Exception | None = None,
    ) -> tuple[int, Consulta]:
        latencia_ms = round((self._relogio.segundos() - inicio) * 1000)
        criada_em = self._relogio.agora()
        pseudonimo = self._pseudonimizador.pseudonimo(usuario.id)
        consulta = montar_consulta(
            registro, perfil, escopo, self._embedder, pseudonimo, latencia_ms, criada_em, resposta, erro
        )
        return self._catalogo.registrar_consulta(consulta), consulta

    def _resumo(self, registro: Registro, inicio: float) -> str:
        """O fim da pergunta no modo desenvolvedor; lê o relógio depois do registro, que não muda."""
        latencia = round((self._relogio.segundos() - inicio) * 1000)
        veredito = f" · veredito {registro.veredito}" if registro.veredito else ""
        return f"{registro.modo.value} · {registro.chamadas.usadas} chamadas{veredito} · {latencia} ms"


def montar_consulta(
    registro: Registro,
    perfil: Perfil,
    escopo: Sequence[RepositorioIndexado],
    embedder: Embedder,
    usuario: str,
    latencia_ms: int,
    criada_em: datetime,
    resposta: Resposta | None = None,
    erro: Exception | None = None,
) -> Consulta:
    """O que vai para o banco sai com os segredos mascarados (RF18); `usuario` é o pseudônimo (RNF04)."""
    if resposta is not None:
        resposta = replace(resposta, texto=sem_segredos(resposta.texto))
    geracoes = registro.chamadas.geracoes
    return Consulta(
        pergunta=sem_segredos(registro.pergunta),
        repositorios=[r.repositorio.nome_completo for r in escopo],
        trechos=registro.trechos,
        modelo=perfil.parametros.modelo,
        latencia_ms=latencia_ms,
        criada_em=criada_em,
        usuario=usuario,
        perfil_versao=perfil.versao,
        embedder=embedder.nome,
        embedder_revisao=embedder.revisao,
        embedder_dimensao=embedder.dimensao,
        resposta=resposta,
        tokens_entrada=_soma(g.tokens_entrada for g in geracoes),
        tokens_saida=_soma(g.tokens_saida for g in geracoes),
        erro=sem_segredos(f"{type(erro).__name__}: {erro}") if erro else None,
        projeto_id=registro.projeto.id if registro.projeto else None,
        projeto=registro.projeto.nome if registro.projeto else None,
        conversa_id=registro.conversa_id,
        pergunta_reescrita=sem_segredos(registro.reescrita) if registro.reescrita else None,
        modo=registro.modo.value,
        plano=registro.plano,
        veredito=registro.veredito,
        chamadas=registro.chamadas.usadas,
        instrucoes_hash=registro.instrucoes_hash,
        marcas_gerais=contar_marcas_gerais(resposta.texto) if resposta else None,
        ramo=registro.ramo,
        ramo_situacao=registro.ramo_situacao,
        etapas=[replace(e, erro=sem_segredos(e.erro)) if e.erro else e for e in registro.chamadas.etapas],
        origem=registro.origem,
        contexto=registro.contexto,
        notas=list(registro.notas),
    )


def _soma(valores: Iterable[int | None]) -> int | None:
    """Tokens das chamadas; nulo quando nenhuma informou."""
    informados = [v for v in valores if v is not None]
    return sum(informados) if informados else None
