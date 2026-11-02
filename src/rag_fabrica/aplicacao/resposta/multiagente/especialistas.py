"""Os especialistas: cada um analisa só a sua classe e devolve a sua parte, com citação (SPEC-039).

Rodam em paralelo, só os acionados que têm evidência. A falha de um não derruba
os outros: a parte dele sai da resposta, e a etapa fica no registro.
"""

from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

from rag_fabrica.aplicacao.resposta.chamadas import Chamadas, OrcamentoEsgotado
from rag_fabrica.aplicacao.resposta.multiagente.prompts import INSTRUCOES_ESPECIALISTA, montar_especialista
from rag_fabrica.aplicacao.resposta.prompt import MARCADOR_ABSTENCAO
from rag_fabrica.dominio import Trecho
from rag_fabrica.dominio.resposta.agentes import ESFORCO_POR_PAPEL, PapelAgente, Risco, SituacaoEtapa, TarefaAgente
from rag_fabrica.portas import ModeloEscolhido


@dataclass(frozen=True)
class Parte:
    """O que um especialista devolveu. Sem análise, a parte não entra na resposta."""

    tarefa: TarefaAgente
    situacao: SituacaoEtapa
    numerados: tuple[tuple[int, Trecho], ...] = ()
    analise: str | None = None

    @property
    def papel(self) -> PapelAgente:
        return self.tarefa.papel


@dataclass(frozen=True)
class Encomenda:
    """O que um especialista recebe: a tarefa, a evidência e o contexto das ferramentas."""

    tarefa: TarefaAgente
    evidencia: tuple[tuple[int, Trecho], ...]
    contexto: tuple[tuple[int, Trecho], ...] = ()  # mapa ou linha do tempo, que não são evidência
    autores_de_outros: tuple[str, ...] = ()
    ramo: str | None = None  # o ramo que a pergunta nomeia (SPEC-044)


def analisar(
    chamadas: Chamadas,
    escolher: Callable[[PapelAgente], ModeloEscolhido],
    encomendas: Sequence[Encomenda],
    ramos_padrao: Mapping[str, str],
    temperatura: float,
    risco: Risco = Risco.NENHUM,
) -> list[Parte]:
    """As partes na ordem das encomendas; quem não tem evidência não chama o LLM."""
    com_evidencia = [e for e in encomendas if e.evidencia]
    if not com_evidencia:
        return [Parte(e.tarefa, SituacaoEtapa.SEM_EVIDENCIA) for e in encomendas]
    with ThreadPoolExecutor(max_workers=len(com_evidencia)) as executor:
        futuros = {
            id(e): executor.submit(_analisar, chamadas, escolher(e.tarefa.papel), e, ramos_padrao, temperatura, risco)
            for e in com_evidencia
        }
        return [
            futuros[id(e)].result() if id(e) in futuros else Parte(e.tarefa, SituacaoEtapa.SEM_EVIDENCIA)
            for e in encomendas
        ]


def _analisar(
    chamadas: Chamadas,
    escolhido: ModeloEscolhido,
    encomenda: Encomenda,
    ramos_padrao: Mapping[str, str],
    temperatura: float,
    risco: Risco,
) -> Parte:
    tarefa = encomenda.tarefa
    numerados = encomenda.evidencia + encomenda.contexto
    try:
        geracao = chamadas.gerar(
            tarefa.papel,
            escolhido,
            INSTRUCOES_ESPECIALISTA[tarefa.papel],
            montar_especialista(
                tarefa.subpergunta, numerados, ramos_padrao, risco, encomenda.autores_de_outros, encomenda.ramo
            ),
            temperatura,
            esforco=ESFORCO_POR_PAPEL[tarefa.papel],
            trechos=len(encomenda.evidencia),
        )
    except OrcamentoEsgotado:
        return Parte(tarefa, SituacaoEtapa.ORCAMENTO, numerados)
    except Exception as erro:
        # A falha já está na etapa; os outros especialistas seguem.
        chamadas.propagar_sobrecarga(erro)
        return Parte(tarefa, SituacaoEtapa.FALHA, numerados)
    texto = geracao.texto.strip()
    if texto.startswith(MARCADOR_ABSTENCAO):
        chamadas.marcar(geracao, SituacaoEtapa.SEM_EVIDENCIA)
        return Parte(tarefa, SituacaoEtapa.SEM_EVIDENCIA, numerados)
    return Parte(tarefa, SituacaoEtapa.OK, numerados, texto)
