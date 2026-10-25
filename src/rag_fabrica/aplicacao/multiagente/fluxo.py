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

from rag_fabrica.aplicacao.multiagente.compositor import compor, compor_sem_evidencia
from rag_fabrica.aplicacao.multiagente.especialistas import Encomenda, analisar
from rag_fabrica.aplicacao.multiagente.ferramentas import Ferramentas, Fontes
from rag_fabrica.aplicacao.multiagente.orquestrador import planejar
from rag_fabrica.aplicacao.multiagente.prompts import (
    INSTRUCOES_ESPECIALISTA,
    INSTRUCOES_ORQUESTRADOR,
    INSTRUCOES_REVALIDACAO,
    INSTRUCOES_VERIFICADOR,
    instrucoes_compositor,
    instrucoes_sem_evidencia,
)
from rag_fabrica.aplicacao.multiagente.verificador import verificar
from rag_fabrica.aplicacao.prompt import INSTRUCOES_REESCRITA, hash_instrucoes
from rag_fabrica.aplicacao.segredos import contem_segredo
from rag_fabrica.aplicacao.simples import EstrategiaSimples, Pedido, Registro, com_fontes
from rag_fabrica.dominio import OrigemAbstencao, Resposta, Trecho
from rag_fabrica.dominio.agentes import (
    ESFORCO_POR_PAPEL,
    Estilo,
    ModoResposta,
    PapelAgente,
    Plano,
    SituacaoEtapa,
    SituacaoVeredito,
    TarefaAgente,
)
from rag_fabrica.dominio.autoria import SEM_CONTA
from rag_fabrica.portas import ModeloEscolhido, SeletorModelos

# Reescrita, orquestrador, quatro especialistas, compositor, verificador e uma revalidação.
TETO_CHAMADAS = 9


def hash_multiagente(estilo: Estilo) -> str:
    """O hash de todas as instruções do modo, para o registro de cada consulta (RNF03)."""
    return hash_instrucoes(
        INSTRUCOES_REESCRITA,
        INSTRUCOES_ORQUESTRADOR,
        *INSTRUCOES_ESPECIALISTA.values(),
        instrucoes_compositor(estilo),
        instrucoes_sem_evidencia(estilo),
        INSTRUCOES_VERIFICADOR,
        INSTRUCOES_REVALIDACAO,
    )


class EstrategiaMultiagente:
    def __init__(self, ferramentas: Ferramentas, simples: EstrategiaSimples, seletor: SeletorModelos | None):
        self._ferramentas = ferramentas
        self._simples = simples
        self._seletor = seletor

    def __call__(self, pedido: Pedido, registro: Registro) -> Resposta:
        registro.modo = ModoResposta.MULTIAGENTE
        registro.instrucoes_hash = hash_multiagente(pedido.estilo)
        chamadas = registro.chamadas
        escolher = self._escolhedor(pedido)
        plano = planejar(
            chamadas, escolher(PapelAgente.ORQUESTRADOR), pedido.busca, pedido.escopo, pedido.documentos
        )
        if plano is None:
            return self._no_modo_simples(pedido, registro)
        plano = _com_historico(plano, pedido.busca)
        registro.plano = plano.como_dict()

        fontes = Fontes()
        evidencias: dict[PapelAgente, list[tuple[int, Trecho]]] = {}
        proximos: list[Trecho] = []
        for tarefa in plano.tarefas:
            evidencia, achados = self._ferramentas.buscar(
                tarefa.papel, tarefa.subpergunta, pedido.escopo, pedido.documentos, pedido.perfil
            )
            evidencias[tarefa.papel] = fontes.acrescentar(evidencia)
            proximos += achados
        # Só a evidência entra no registro, na ordem dos agentes; o resto é contexto (SPEC-038).
        registro.trechos = fontes.trechos
        registro.proximos = sorted(proximos, key=lambda t: t.distancia)
        temperatura = pedido.perfil.parametros.temperatura
        segredo = contem_segredo(pedido.pergunta)
        if not registro.trechos:
            return self._sem_evidencia(pedido, registro, escolher, OrigemAbstencao.LIMIAR)

        acionados = {t.papel for t in plano.tarefas}
        mapa = (
            fontes.acrescentar(self._ferramentas.mapa(pedido.escopo))
            if plano.mapa or PapelAgente.CODIGO in acionados
            else []
        )
        linha = fontes.acrescentar(self._ferramentas.linha_do_tempo(pedido.escopo)) if plano.historico else []
        contextos = {PapelAgente.CODIGO: mapa, PapelAgente.PORQUE: linha}
        encomendas = [
            Encomenda(
                tarefa,
                tuple(evidencias[tarefa.papel]),
                tuple(par for par in contextos.get(tarefa.papel, []) if par not in evidencias[tarefa.papel]),
                _autores_de_outros(evidencias, tarefa.papel) if tarefa.papel is PapelAgente.AUTORIA else (),
            )
            for tarefa in plano.tarefas
        ]
        partes = analisar(chamadas, escolher, encomendas, pedido.ramos_padrao, temperatura, plano.risco)
        if not any(p.analise for p in partes):
            if all(p.situacao is SituacaoEtapa.FALHA for p in partes if p.numerados):
                # Todos os especialistas com evidência falharam: o modo simples ainda pode responder.
                return self._no_modo_simples(pedido, registro)
            return self._sem_evidencia(pedido, registro, escolher, OrigemAbstencao.MODELO)

        numerados = list(enumerate(fontes.trechos, start=1))
        texto, composta = compor(
            chamadas,
            escolher(PapelAgente.COMPOSITOR),
            pedido.busca,
            partes,
            numerados,
            pedido.ramos_padrao,
            pedido.estilo,
            temperatura,
            mapa=mapa if plano.mapa else (),
            segredo_na_pergunta=segredo,
        )
        if not composta:
            registro.veredito = SituacaoVeredito.NAO_VERIFICADA.value
            return com_fontes(texto, fontes.trechos, pedido.ramos_padrao)

        def buscar(tarefa: TarefaAgente) -> list[tuple[int, Trecho]]:
            evidencia, _ = self._ferramentas.buscar(
                tarefa.papel, tarefa.subpergunta, pedido.escopo, pedido.documentos, pedido.perfil
            )
            novos = [t for t in evidencia if t.chunk not in {r.chunk for r in registro.trechos}]
            registro.trechos = registro.trechos + novos
            return fontes.acrescentar(evidencia)

        verificacao = verificar(
            chamadas, escolher, texto, list(enumerate(fontes.trechos, start=1)), pedido.ramos_padrao, buscar
        )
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
        return com_fontes(verificacao.texto, fontes.trechos, pedido.ramos_padrao)

    def _escolhedor(self, pedido: Pedido):
        def escolher(papel: PapelAgente) -> ModeloEscolhido:
            escolhido = self._seletor.para(ESFORCO_POR_PAPEL[papel]) if self._seletor else None
            assert pedido.padrao is not None
            return escolhido or pedido.padrao

        return escolher

    def _no_modo_simples(self, pedido: Pedido, registro: Registro) -> Resposta:
        resposta = self._simples(pedido, registro)
        registro.modo = ModoResposta.SIMPLES_POR_FALHA
        return resposta

    def _sem_evidencia(self, pedido: Pedido, registro: Registro, escolher, origem: OrigemAbstencao) -> Resposta:
        """Diz que não achou e ensina o geral; a abstenção fica no registro, sem fonte (RF14, ADR-0026)."""
        texto = compor_sem_evidencia(
            registro.chamadas,
            escolher(PapelAgente.COMPOSITOR),
            pedido.busca,
            pedido.estilo,
            pedido.perfil.parametros.temperatura,
            segredo_na_pergunta=contem_segredo(pedido.pergunta),
        )
        registro.veredito = SituacaoVeredito.SEM_VERIFICACAO.value
        return Resposta(texto, fontes=[], fontes_citadas=False, abstencao=True, origem_abstencao=origem)


def _com_historico(plano: Plano, busca: str) -> Plano:
    """Pergunta de histórico sem o especialista do porquê: ele entra, com a pergunta como subpergunta."""
    if not plano.historico or any(t.papel is PapelAgente.PORQUE for t in plano.tarefas):
        return plano
    tarefas = plano.tarefas + (TarefaAgente(PapelAgente.PORQUE, busca),)
    return Plano(tarefas, plano.mapa, plano.historico, plano.risco)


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

