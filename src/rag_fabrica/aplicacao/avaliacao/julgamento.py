"""`JulgarRodada`: o juiz do RAGAS sobre as saídas guardadas, com cache e retomada (SPEC-057, ADR-0035).

O juiz fica fora do mapa de papéis da versão do perfil da rodada e do modelo do
perfil: a rodada não se julga a si mesma. Cada julgamento vira uma linha de
`julgamentos.jsonl`, pela entrada (pergunta, resposta e contexto ou referência)
e pela versão do juiz; o que já está no cache não é julgado de novo. A cota ou
a sobrecarga param o julgamento, que a execução seguinte retoma.
"""

import json
from collections.abc import Callable
from dataclasses import dataclass

from rag_fabrica.aplicacao.avaliacao.golden import carregar_golden
from rag_fabrica.dominio import Perfil
from rag_fabrica.dominio.avaliacao import (
    ItemJulgamento,
    Julgamento,
    Metrica,
    RegistroRodada,
    Saida,
    itens_a_julgar,
    ultimas,
)
from rag_fabrica.portas import ArmazemAvaliacao, Juiz, Perfis, ProvedorIndisponivel, Relogio

# Tokens por caractere, para a estimativa: o texto em português e o código ficam perto de 4 caracteres por token.
CARACTERES_POR_TOKEN = 4


class JuizRecusado(Exception):
    """O juiz é um dos modelos da rodada."""


def exigir_juiz_fora_do_mapa(juiz: Juiz, perfil: Perfil) -> None:
    mapa = perfil.parametros.modelos
    usados = {m for _, cadeia in mapa.cadeias for m in cadeia} if mapa else set()
    _, _, modelo = juiz.identificador.partition(":")
    if juiz.identificador in usados or perfil.parametros.modelo in (modelo, juiz.identificador):
        raise JuizRecusado(
            f"O juiz {juiz.identificador} é um modelo da versão {perfil.versao} do perfil: escolha outro em RAG_MODELO_JUIZ"
        )


@dataclass(frozen=True)
class ResumoJulgamento:
    juiz: str
    julgados: int  # chamaram o juiz nesta execução
    sem_juiz: int  # decididos sem chamar o juiz (abstenção, resposta vazia)
    do_cache: int
    erros: int
    pendente: str | None


@dataclass(frozen=True)
class EstimativaJulgamento:
    juiz: str
    itens: dict[str, int]  # métrica → itens que faltam julgar com o juiz
    chamadas: int
    tokens_entrada: int  # aproximado, pelos caracteres


class JulgarRodada:
    def __init__(self, armazem: ArmazemAvaliacao, juiz: Juiz, perfis: Perfis, relogio: Relogio):
        self._armazem = armazem
        self._juiz = juiz
        self._perfis = perfis
        self._relogio = relogio

    def __call__(self, rodada: str, ao_julgar: Callable[[Julgamento], None] | None = None) -> ResumoJulgamento:
        faltam, do_cache = self._faltam(rodada)
        julgados = sem_juiz = erros = 0
        for item in faltam:
            try:
                julgamento = self._julgar(item)
            except ProvedorIndisponivel:
                pendente = f"{item.pergunta} · {item.configuracao.value} · {item.metrica.value}"
                return ResumoJulgamento(self._juiz.identificador, julgados, sem_juiz, do_cache, erros, pendente)
            except Exception:
                erros += 1  # fica fora do cache e é tentado de novo na execução seguinte
                continue
            self._armazem.acrescentar_julgamento(rodada, julgamento.como_dict())
            if ao_julgar:
                ao_julgar(julgamento)
            sem_juiz += julgamento.sem_juiz
            julgados += not julgamento.sem_juiz
        return ResumoJulgamento(self._juiz.identificador, julgados, sem_juiz, do_cache, erros, None)

    def estimar(self, rodada: str) -> EstimativaJulgamento:
        faltam, _ = self._faltam(rodada)
        com_juiz = [i for i in faltam if i.chamadas_previstas]
        itens = {m.value: sum(1 for i in com_juiz if i.metrica is m) for m in Metrica}
        chamadas = sum(i.chamadas_previstas for i in com_juiz)
        # Cada texto da entrada vai a cerca de metade das chamadas da métrica.
        tokens = sum(i.caracteres * i.chamadas_previstas // 2 for i in com_juiz) // CARACTERES_POR_TOKEN
        return EstimativaJulgamento(self._juiz.identificador, itens, chamadas, tokens)

    def _faltam(self, rodada: str) -> tuple[list[ItemJulgamento], int]:
        dados = self._armazem.ler_registro(rodada)
        if dados is None:
            raise ValueError(f"A rodada {rodada} não existe")
        registro = RegistroRodada.de_dict(dados)
        perfil = self._perfis.obter(registro.perfil_versao)
        if perfil is None:
            raise ValueError(f"A versão {registro.perfil_versao} do perfil não existe")
        exigir_juiz_fora_do_mapa(self._juiz, perfil)
        perguntas = carregar_golden(self._armazem)
        saidas = ultimas(Saida.de_dict(d) for d in self._armazem.saidas(rodada))
        cache = {Julgamento.de_dict(d).chave_cache for d in self._armazem.julgamentos(rodada)}
        versao = json.dumps(self._juiz.versao, sort_keys=True)
        itens = itens_a_julgar(perguntas, saidas)
        faltam = [i for i in itens if (i.chave, self._juiz.identificador, versao) not in cache]
        return faltam, len(itens) - len(faltam)

    def _julgar(self, item: ItemJulgamento) -> Julgamento:
        sem_juiz = item.sem_juiz is not None or item.dispensado
        if sem_juiz:
            valor = item.sem_juiz
        elif item.metrica is Metrica.FIDELIDADE:
            valor = self._juiz.fidelidade(item.pergunta_texto, item.resposta, item.contextos)
        else:
            valor = self._juiz.correcao_factual(item.resposta, item.referencia)
        tratada = item.tratada
        removido = (
            {"frases_gerais": tratada.frases_gerais, "diagramas": tratada.diagramas, "notas": tratada.notas,
             "caracteres": tratada.removidos, "fracao": tratada.fracao_removida}
            if tratada
            else None
        )
        return Julgamento(
            item.chave, item.pergunta, item.configuracao, item.metrica, valor, self._juiz.identificador,
            dict(self._juiz.versao), self._relogio.agora().isoformat(), sem_juiz, removido,
        )
