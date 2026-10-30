"""Modo desenvolvedor: o rastro de cada pergunta no painel à direita do chat, só para admin (SPEC-039).

O interruptor fica em Configurações e vale para a sessão. Com ele ligado, a
pergunta roda numa thread: os especialistas rodam em paralelo, em threads sem
o contexto do Streamlit, e por isso o observador só põe os eventos numa fila, que
o script desenha conforme chegam. O rastro fica na sessão, nunca no banco.
O núcleo confere o papel de quem passa o observador (RF11).
"""

import queue
import threading
from collections.abc import Callable
from dataclasses import dataclass, field

import streamlit as st

from rag_fabrica.dominio.agentes import Etapa, SituacaoEtapa
from rag_fabrica.dominio.depuracao import EventoDepuracao, TipoEvento

CHAVE = "modo-desenvolvedor"
RASTROS = "rastros"
# As perguntas mais recentes de cada conversa que o painel guarda.
MAXIMO_RASTROS = 10

ICONE = {
    TipoEvento.INICIO: ":material/smart_toy:",
    TipoEvento.CHAMADA: ":material/smart_toy:",
    TipoEvento.BUSCA: ":material/manage_search:",
    TipoEvento.DECISAO: ":material/alt_route:",
    TipoEvento.FIM: ":material/flag:",
}
COM_ERRO = {SituacaoEtapa.FALHA, SituacaoEtapa.ORCAMENTO, SituacaoEtapa.INVALIDA}


@dataclass
class Rastro:
    pergunta: str
    eventos: list[EventoDepuracao] = field(default_factory=list)
    falhou: bool = False


class ObservadorDaFila:
    """O observador da interface: só enfileira, porque é chamado de várias threads."""

    def __init__(self) -> None:
        self.fila: queue.Queue[EventoDepuracao] = queue.Queue()

    def __call__(self, evento: EventoDepuracao) -> None:
        self.fila.put(evento)


def interruptor() -> None:
    """Sob Configurações, só para admin; o valor segue entre as páginas, até o fim da sessão."""
    st.toggle(
        ":material/bug_report: Modo desenvolvedor",
        key=CHAVE,
        persist_state="session",
        help="Mostra à direita do chat cada passo da pergunta: buscas, agentes, entradas e saídas.",
    )


def ligado() -> bool:
    return bool(st.session_state.get(CHAVE))


def rastros(conversa_id: int) -> list[Rastro]:
    return st.session_state.setdefault(RASTROS, {}).get(conversa_id, [])


def guardar(conversa_id: int, rastro: Rastro) -> None:
    todos = st.session_state.setdefault(RASTROS, {})
    todos[conversa_id] = ([rastro] + todos.get(conversa_id, []))[:MAXIMO_RASTROS]


def ao_vivo(perguntar: Callable, pergunta: str, painel, conversa_id: int) -> None:
    """Roda `perguntar(observador)` numa thread e desenha cada passo no painel conforme chega.

    O rastro vai para a sessão mesmo na falha; a exceção segue para quem chamou.
    """
    observador, rastro, resultado = ObservadorDaFila(), Rastro(pergunta), {}

    def rodar() -> None:
        try:
            perguntar(observador)
        except Exception as erro:  # volta à thread do script, que decide o que mostrar
            resultado["erro"] = erro

    thread = threading.Thread(target=rodar, daemon=True)
    # As chamadas em andamento, pela ordem da etapa: o passo abre no início e fecha na volta.
    abertas: dict[int, tuple] = {}
    with painel:
        st.caption(f":material/help: {pergunta}")
        with st.status(":shimmer[Respondendo]", type="compact", expanded=True) as andamento:
            thread.start()
            while thread.is_alive() or not observador.fila.empty():
                try:
                    evento = observador.fila.get(timeout=0.1)
                except queue.Empty:
                    continue
                rastro.eventos.append(evento)
                if evento.tipo is TipoEvento.INICIO:
                    andamento.update(label=f":shimmer[Respondendo · {evento.titulo}]")
                    abertas[evento.etapa.ordem] = _em_andamento(evento)
                elif evento.tipo is TipoEvento.CHAMADA and evento.etapa.ordem in abertas:
                    status, espaco = abertas.pop(evento.etapa.ordem)
                    status.update(label=_rotulo(evento), state=_estado(evento))
                    with espaco.container():
                        _conteudo(evento)
                else:
                    passo(evento)
            rastro.falhou = "erro" in resultado
            andamento.update(label=_resumo(rastro), state="error" if rastro.falhou else "complete")
    guardar(conversa_id, rastro)
    if "erro" in resultado:
        raise resultado["erro"]


def painel(conversa_id: int | None) -> None:
    """O rastro das perguntas desta conversa feitas nesta sessão, da mais recente."""
    guardados = rastros(conversa_id) if conversa_id is not None else []
    if not guardados:
        st.caption("Faça uma pergunta: cada passo aparece aqui, na ordem em que acontece.")
        return
    escolhido = st.selectbox(
        ":material/history: Pergunta",
        range(len(guardados)),
        format_func=lambda i: guardados[i].pergunta,
        key=f"rastro-{conversa_id}",
    )
    rastro = guardados[escolhido]
    with st.status(
        _resumo(rastro), type="compact", expanded=True, state="error" if rastro.falhou else "complete"
    ):
        for evento in rastro.eventos:
            if evento.tipo is not TipoEvento.INICIO:  # o fim da chamada já traz tudo do início
                passo(evento)


def passo(evento: EventoDepuracao) -> None:
    """Um passo da linha do tempo; o conteúdo bruto fica em abas, sem expander dentro de expander."""
    with st.status(_rotulo(evento), type="step", state=_estado(evento)):
        _conteudo(evento)


def _em_andamento(evento: EventoDepuracao) -> tuple:
    """O passo da chamada que começou, com um espaço que o conteúdo ocupa quando ela voltar."""
    status = st.status(f"{ICONE[evento.tipo]} {evento.titulo} · em andamento", type="step", state="running")
    with status:
        espaco = st.empty()
        espaco.caption(f"Esperando a resposta de `{evento.etapa.modelo}`.")
    return status, espaco


def _estado(evento: EventoDepuracao) -> str:
    etapa = evento.etapa
    return "error" if etapa is not None and etapa.situacao in COM_ERRO else "complete"


def _conteudo(evento: EventoDepuracao) -> None:
    etapa = evento.etapa
    if evento.detalhe:
        st.caption(evento.detalhe)
    if etapa is not None:
        st.caption(_metadados(etapa))
        if etapa.erro and etapa.situacao is SituacaoEtapa.SOBRECARGA:
            st.warning(etapa.erro, icon=":material/hourglass_top:")  # o próximo modelo da cadeia assume
        elif etapa.erro:
            st.error(etapa.erro, icon=":material/error:")
    if evento.trechos:
        st.markdown(
            "\n".join(
                f"- `{t.chunk.origem}` · `{t.chunk.caminho}` · {t.chunk.tipo_fonte.value}"
                + ("" if t.distancia != t.distancia else f" · distância {t.distancia:.3f}")  # NaN: contexto
                for t in evento.trechos
            )
        )
    brutos = {"Saída": evento.saida, "Entrada": evento.entrada, "Instruções": evento.instrucoes}
    brutos = {nome: texto for nome, texto in brutos.items() if texto}
    if brutos:
        for aba, texto in zip(st.tabs(list(brutos)), brutos.values(), strict=True):
            aba.code(texto, language="text", wrap_lines=True, height=320 if len(texto) > 2000 else "content")


def _rotulo(evento: EventoDepuracao) -> str:
    rotulo = f"{ICONE[evento.tipo]} {evento.titulo}"
    if evento.etapa is not None and evento.etapa.latencia_ms is not None:
        rotulo += f" · {evento.etapa.latencia_ms / 1000:.1f} s"
    if evento.etapa is not None and evento.etapa.situacao is SituacaoEtapa.SOBRECARGA:
        rotulo += " · sobrecarga"
    return rotulo


def _metadados(etapa: Etapa) -> str:
    situacao = etapa.situacao.value
    if etapa.situacao is SituacaoEtapa.SOBRECARGA:
        situacao += " · tentou o próximo modelo da cadeia"
    partes = [f"modelo `{etapa.modelo}`", f"situação {situacao}"]
    if etapa.esforco is not None:
        partes.append(f"esforço {etapa.esforco.value}")
    if etapa.tokens_entrada is not None or etapa.tokens_saida is not None:
        partes.append(f"tokens {etapa.tokens_entrada or 0} → {etapa.tokens_saida or 0}")
    if etapa.trechos:
        partes.append(f"{etapa.trechos} trechos")
    return " · ".join(partes)


def _resumo(rastro: Rastro) -> str:
    fim = next((e for e in reversed(rastro.eventos) if e.tipo is TipoEvento.FIM), None)
    passos = f"{sum(e.tipo is not TipoEvento.INICIO for e in rastro.eventos)} passos"
    if rastro.falhou:
        return f"{passos} · falha ao responder"
    return f"{passos} · {fim.detalhe}" if fim else passos
