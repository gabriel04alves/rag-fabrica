"""`EstrategiaMultiagente`: o fluxo completo de uma pergunta no modo multiagente (SPEC-039, ADR-0025).

1. O orquestrador planeja; sem plano, a pergunta segue o modo simples.
2. O núcleo executa as ferramentas de leitura: busca por classe, mapa e linha do tempo.
3. Sem evidência abaixo do limiar, o compositor diz que não achou e pode ensinar o
   conceito geral com `[geral]`; a resposta continua sendo abstenção (RF14, ADR-0026).
4. Os especialistas analisam em paralelo; o compositor junta as partes; o verificador
   confere e pode pedir uma revalidação.
5. As citações são renumeradas contra o conjunto que os agentes recuperaram (RF12).

Nenhuma chamada passa do teto, e nenhum agente escolhe o repositório (B2).
"""

import json

from rag_fabrica.aplicacao.resposta.multiagente.compositor import compor, compor_sem_evidencia
from rag_fabrica.aplicacao.resposta.multiagente.especialistas import Encomenda, Parte, analisar
from rag_fabrica.aplicacao.resposta.multiagente.ferramentas import Ferramentas, Fontes
from rag_fabrica.aplicacao.resposta.multiagente.orquestrador import planejar
from rag_fabrica.aplicacao.resposta.multiagente.prompts import (
    INSTRUCOES_ESPECIALISTA,
    INSTRUCOES_REVALIDACAO,
    INSTRUCOES_VERIFICADOR,
    instrucoes_compositor,
    instrucoes_orquestrador,
    instrucoes_sem_evidencia,
)
from rag_fabrica.aplicacao.resposta.multiagente.verificador import Verificacao, verificar
from rag_fabrica.aplicacao.resposta.prompt import INSTRUCOES_REESCRITA, hash_instrucoes
from rag_fabrica.aplicacao.segredos import contem_segredo
from rag_fabrica.aplicacao.resposta.estrategia import Pedido, Registro
from rag_fabrica.aplicacao.resposta.recuperacao import abaixo_do_limiar
from rag_fabrica.aplicacao.resposta.saida import com_fontes, recusa_da_politica
from rag_fabrica.aplicacao.resposta.simples import EstrategiaSimples
from rag_fabrica.dominio import OrigemAbstencao, Resposta, Trecho
from rag_fabrica.dominio.resposta.agentes import (
    Estilo,
    ModoResposta,
    PapelAgente,
    Plano,
    SituacaoEtapa,
    SituacaoVeredito,
    TarefaAgente,
    Variante,
)
from rag_fabrica.dominio.ingestao.autoria import SEM_CONTA
from rag_fabrica.dominio.resposta.depuracao import TipoEvento

# Reescrita, orquestrador, quatro especialistas, compositor, verificador e uma revalidação.
TETO_CHAMADAS = 9


def hash_multiagente(estilo: Estilo, politica: str = "", variante: Variante = Variante.COMPLETA) -> str:
    """O hash de todas as instruções do modo, para o registro de cada consulta (RNF03).

    Sem política, é o de antes da SPEC-017; com ela, entra a moldura (ver `hash_instrucoes`).
    Na variante sem raciocínio, entram as instruções dela e só os especialistas que ela usa
    (SPEC-057); na completa, o hash é o de antes.
    """
    return hash_instrucoes(
        INSTRUCOES_REESCRITA,
        instrucoes_orquestrador(variante),
        *(texto for papel, texto in INSTRUCOES_ESPECIALISTA.items() if papel in variante.especialistas),
        instrucoes_compositor(estilo),
        instrucoes_sem_evidencia(estilo),
        INSTRUCOES_VERIFICADOR,
        INSTRUCOES_REVALIDACAO,
        politica=politica,
    )


class EstrategiaMultiagente:
    def __init__(self, ferramentas: Ferramentas, simples: EstrategiaSimples):
        self._ferramentas = ferramentas
        self._simples = simples

    def __call__(self, pedido: Pedido, registro: Registro) -> Resposta:
        registro.modo = ModoResposta.MULTIAGENTE
        politica = pedido.perfil.parametros.politica
        registro.instrucoes_hash = hash_multiagente(pedido.estilo, politica, pedido.variante)
        escolher = pedido.modelo  # o mapa da versão do perfil lida no início da pergunta (SPEC-026)
        plano = self._planejar(pedido, registro, escolher)
        if plano is None:
            return self._no_modo_simples(pedido, registro, "O plano veio inválido ou vazio, ou a chamada falhou.")
        fontes, evidencias = self._buscar(plano, pedido, registro)
        if not registro.trechos:
            registro.avisar(
                TipoEvento.DECISAO, "Sem evidência",
                detalhe="Nenhum trecho abaixo do limiar: o compositor diz que não achou e ensina o geral.",
            )
            return self._sem_evidencia(pedido, registro, escolher, OrigemAbstencao.LIMIAR, politica)
        mapa, linha = self._ler_contexto(plano, fontes, pedido, registro)
        contextos = {PapelAgente.CODIGO: mapa, PapelAgente.PORQUE: linha}
        partes = _analisar(plano, evidencias, contextos, pedido, registro, escolher)
        if not any(p.analise for p in partes):
            if all(p.situacao is SituacaoEtapa.FALHA for p in partes if p.numerados):
                # Todos os especialistas com evidência falharam: o modo simples ainda pode responder.
                return self._no_modo_simples(pedido, registro, "Todos os especialistas com evidência falharam.")
            registro.avisar(
                TipoEvento.DECISAO, "Sem evidência",
                detalhe="Nenhum especialista achou o que responder nos trechos.",
            )
            return self._sem_evidencia(pedido, registro, escolher, OrigemAbstencao.MODELO, politica)
        texto, composta = self._compor(plano, partes, mapa, fontes, pedido, registro, escolher)
        # A recusa da política dispensa o verificador: não há afirmação para conferir (SPEC-017).
        if composta and politica and (recusa := recusa_da_politica(texto)):
            registro.veredito = SituacaoVeredito.SEM_VERIFICACAO.value
            registro.avisar(TipoEvento.DECISAO, "Recusa pela política", PapelAgente.COMPOSITOR)
            return recusa
        if not composta:
            registro.veredito = SituacaoVeredito.NAO_VERIFICADA.value
            registro.avisar(TipoEvento.DECISAO, "Veredito", PapelAgente.VERIFICADOR, detalhe=registro.veredito)
            return com_fontes(texto, fontes.trechos, pedido.ramos_padrao)
        return self._verificar(texto, fontes, pedido, registro, escolher)

    def _planejar(self, pedido: Pedido, registro: Registro, escolher) -> Plano | None:
        """O orquestrador planeja; o histórico acrescenta o especialista do porquê (SPEC-025)."""
        variante = pedido.variante
        plano = planejar(
            registro.chamadas, escolher(PapelAgente.ORQUESTRADOR), pedido.busca, pedido.escopo, pedido.documentos,
            instrucoes_orquestrador(variante),
        )
        if plano is None:
            return None
        plano = _na_variante(_com_historico(plano, pedido.busca) if variante.linha_do_tempo else plano, variante)
        if plano is None:
            return None
        registro.plano = plano.como_dict()
        registro.avisar(TipoEvento.DECISAO, "Plano", PapelAgente.ORQUESTRADOR, saida=_json(registro.plano))
        return plano

    def _buscar(
        self, plano: Plano, pedido: Pedido, registro: Registro
    ) -> tuple[Fontes, dict[PapelAgente, list[tuple[int, Trecho]]]]:
        """A busca de cada tarefa; só a evidência entra no registro, na ordem dos agentes (SPEC-038)."""
        fontes = Fontes()
        evidencias: dict[PapelAgente, list[tuple[int, Trecho]]] = {}
        proximos: list[Trecho] = []
        for tarefa in plano.tarefas:
            evidencia, achados = self._ferramentas.buscar(
                tarefa.papel, tarefa.subpergunta, pedido.escopo, pedido.documentos, pedido.perfil, pedido.ramo
            )
            evidencias[tarefa.papel] = fontes.acrescentar(evidencia)
            proximos += achados
            registro.avisar(
                TipoEvento.BUSCA, f"Busca · {tarefa.papel.value}", tarefa.papel,
                detalhe=f"{tarefa.subpergunta} · {abaixo_do_limiar(evidencia, pedido.perfil)}",
                trechos=tuple(evidencia),
            )
        registro.trechos = fontes.trechos
        registro.proximos = sorted(proximos, key=lambda t: t.distancia)
        return fontes, evidencias

    def _ler_contexto(
        self, plano: Plano, fontes: Fontes, pedido: Pedido, registro: Registro
    ) -> tuple[list[tuple[int, Trecho]], list[tuple[int, Trecho]]]:
        """O mapa e a linha do tempo, quando o plano os pede: contexto, não evidência (SPEC-038)."""
        acionados = {t.papel for t in plano.tarefas}
        mapa = (
            fontes.acrescentar(self._ferramentas.mapa(pedido.escopo, pedido.ramo))
            if plano.mapa or PapelAgente.CODIGO in acionados
            else []
        )
        linha = fontes.acrescentar(self._ferramentas.linha_do_tempo(pedido.escopo)) if plano.historico else []
        # O contexto fixo vai para o registro numa lista própria, ao lado dos trechos (SPEC-057).
        registro.contexto = [t for _, t in mapa + linha]
        for titulo, lidos in (("Mapa do repositório", mapa), ("Linha do tempo", linha)):
            if lidos:
                registro.avisar(
                    TipoEvento.BUSCA, titulo, detalhe="contexto, não evidência", trechos=tuple(t for _, t in lidos)
                )
        return mapa, linha

    def _compor(
        self,
        plano: Plano,
        partes: list[Parte],
        mapa: list[tuple[int, Trecho]],
        fontes: Fontes,
        pedido: Pedido,
        registro: Registro,
        escolher,
    ) -> tuple[str, bool]:
        """O compositor junta as partes sobre as fontes numeradas, com `[n]` e `[geral]` (ADR-0026)."""
        return compor(
            registro.chamadas,
            escolher(PapelAgente.COMPOSITOR),
            pedido.busca,
            partes,
            list(enumerate(fontes.trechos, start=1)),
            pedido.ramos_padrao,
            pedido.estilo,
            pedido.perfil.parametros.temperatura,
            mapa=mapa if plano.mapa else (),
            segredo_na_pergunta=contem_segredo(pedido.pergunta),
            ramo=pedido.ramo,
            politica=pedido.perfil.parametros.politica,
        )

    def _verificar(self, texto: str, fontes: Fontes, pedido: Pedido, registro: Registro, escolher) -> Resposta:
        """O verificador confere a resposta e pode pedir uma revalidação, com busca dirigida."""

        def buscar(tarefa: TarefaAgente) -> list[tuple[int, Trecho]]:
            if tarefa.papel not in pedido.variante.especialistas:
                # A revalidação do porquê é ignorada na variante sem raciocínio (SPEC-057).
                registro.avisar(TipoEvento.DECISAO, "Revalidação ignorada", tarefa.papel, detalhe=tarefa.papel.value)
                return []
            evidencia, _ = self._ferramentas.buscar(
                tarefa.papel, tarefa.subpergunta, pedido.escopo, pedido.documentos, pedido.perfil, pedido.ramo
            )
            novos = [t for t in evidencia if t.chunk not in {r.chunk for r in registro.trechos}]
            registro.trechos = registro.trechos + novos
            registro.avisar(
                TipoEvento.BUSCA, f"Revalidação · {tarefa.papel.value}", tarefa.papel,
                detalhe=f"{tarefa.subpergunta} · {abaixo_do_limiar(evidencia, pedido.perfil)}",
                trechos=tuple(evidencia),
            )
            return fontes.acrescentar(evidencia)

        verificacao = verificar(
            registro.chamadas, escolher, texto, list(enumerate(fontes.trechos, start=1)), pedido.ramos_padrao, buscar
        )
        _registrar_veredito(registro, verificacao)
        return com_fontes(verificacao.texto, fontes.trechos, pedido.ramos_padrao)

    def _no_modo_simples(self, pedido: Pedido, registro: Registro, motivo: str) -> Resposta:
        registro.avisar(TipoEvento.DECISAO, "Modo simples por falha", detalhe=motivo)
        resposta = self._simples(pedido, registro)
        registro.modo = ModoResposta.SIMPLES_POR_FALHA
        return resposta

    def _sem_evidencia(
        self, pedido: Pedido, registro: Registro, escolher, origem: OrigemAbstencao, politica: str = ""
    ) -> Resposta:
        """Diz que não achou e ensina o geral; a abstenção fica no registro, sem fonte (RF14, ADR-0026).

        Com política, o compositor pode recusar em vez disso, e a origem passa a ser a política.
        """
        texto = compor_sem_evidencia(
            registro.chamadas,
            escolher(PapelAgente.COMPOSITOR),
            pedido.busca,
            pedido.estilo,
            pedido.perfil.parametros.temperatura,
            segredo_na_pergunta=contem_segredo(pedido.pergunta),
            politica=politica,
        )
        registro.veredito = SituacaoVeredito.SEM_VERIFICACAO.value
        if politica and (recusa := recusa_da_politica(texto)):
            registro.avisar(TipoEvento.DECISAO, "Recusa pela política", PapelAgente.COMPOSITOR)
            return recusa
        return Resposta(texto, fontes=[], fontes_citadas=False, abstencao=True, origem_abstencao=origem)


def _json(dados: dict) -> str:
    return json.dumps(dados, ensure_ascii=False, indent=2) if dados else ""


def _com_historico(plano: Plano, busca: str) -> Plano:
    """Pergunta de histórico sem o especialista do porquê: ele entra, com a pergunta como subpergunta."""
    if not plano.historico or any(t.papel is PapelAgente.PORQUE for t in plano.tarefas):
        return plano
    tarefas = plano.tarefas + (TarefaAgente(PapelAgente.PORQUE, busca),)
    return Plano(tarefas, plano.mapa, plano.historico, plano.risco)


def _na_variante(plano: Plano, variante: Variante) -> Plano | None:
    """O plano sem os especialistas que a variante tira; sem nenhum, `None` (modo simples)."""
    tarefas = tuple(t for t in plano.tarefas if t.papel in variante.especialistas)
    if not tarefas:
        return None
    historico = plano.historico and variante.linha_do_tempo
    if tarefas == plano.tarefas and historico == plano.historico:
        return plano
    return Plano(tarefas, plano.mapa, historico, plano.risco)


def _analisar(
    plano: Plano,
    evidencias: dict[PapelAgente, list[tuple[int, Trecho]]],
    contextos: dict[PapelAgente, list[tuple[int, Trecho]]],
    pedido: Pedido,
    registro: Registro,
    escolher,
) -> list[Parte]:
    """Os especialistas analisam em paralelo, cada um com a sua evidência e o seu contexto."""
    encomendas = [
        Encomenda(
            tarefa,
            tuple(evidencias[tarefa.papel]),
            tuple(par for par in contextos.get(tarefa.papel, []) if par not in evidencias[tarefa.papel]),
            _autores_de_outros(evidencias, tarefa.papel) if tarefa.papel is PapelAgente.AUTORIA else (),
            pedido.ramo,
        )
        for tarefa in plano.tarefas
    ]
    temperatura = pedido.perfil.parametros.temperatura
    return analisar(registro.chamadas, escolher, encomendas, pedido.ramos_padrao, temperatura, plano.risco)


def _autores_de_outros(
    evidencias: dict[PapelAgente, list[tuple[int, Trecho]]], papel: PapelAgente
) -> tuple[str, ...]:
    """Os handles dos trechos dos outros especialistas, para o de autoria (A5, RF13)."""
    autores: list[str] = []
    for outro, numerados in evidencias.items():
        if outro is papel:
            continue
        for _, trecho in numerados:
            for autor in trecho.chunk.autores:
                if autor != SEM_CONTA and autor not in autores:
                    autores.append(autor)
    return tuple(autores)


def _registrar_veredito(registro: Registro, verificacao: Verificacao) -> None:
    """A situação, a revalidação e os problemas do verificador vão para o registro e o depurador."""
    registro.veredito = verificacao.situacao.value
    if verificacao.revalidada is not None:
        registro.plano = registro.plano | {
            "revalidacao": {
                "agente": verificacao.revalidada.papel.value,
                "subpergunta": verificacao.revalidada.subpergunta,
            }
        }
    if verificacao.problemas:
        registro.plano = registro.plano | {"problemas": list(verificacao.problemas)}
    registro.avisar(
        TipoEvento.DECISAO, "Veredito", PapelAgente.VERIFICADOR, detalhe=registro.veredito,
        saida=_json({k: registro.plano[k] for k in ("problemas", "revalidacao") if k in registro.plano}),
    )
