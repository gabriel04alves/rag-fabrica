"""`EstimarRodada`: as chamadas ao LLM que faltam, previstas e máximas, por modelo (SPEC-057).

Conta só as perguntas pendentes de cada configuração, sem chamar o LLM nem
carregar o embedder. A previsão vem da média esperada do fluxo (Base 1,
agêntico cerca de 5, sem A3 cerca de 4, Cruzado cerca de 2, sem reescrita,
porque o histórico é vazio); o máximo é o teto do fluxo sem a reescrita.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from rag_fabrica.aplicacao.avaliacao.golden import carregar_golden
from rag_fabrica.dominio import Perfil
from rag_fabrica.dominio.avaliacao import Configuracao, RegistroRodada, Saida, SituacaoSaida, ultimas
from rag_fabrica.dominio.resposta.agentes import PapelAgente
from rag_fabrica.portas import ArmazemAvaliacao, Perfis

P = PapelAgente

# Chamadas esperadas por pergunta, por papel: os especialistas dividem a média entre si.
PREVISTAS: Mapping[Configuracao, Mapping[PapelAgente, float]] = {
    Configuracao.BASE: {P.COMPOSITOR: 1},
    Configuracao.AGENTICO: {P.ORQUESTRADOR: 1, P.CODIGO: 0.5, P.DOCUMENTACAO: 0.5, P.PORQUE: 0.5,
                            P.AUTORIA: 0.5, P.COMPOSITOR: 1, P.VERIFICADOR: 1},
    Configuracao.SEM_A3: {P.ORQUESTRADOR: 1, P.CODIGO: 1 / 3, P.DOCUMENTACAO: 1 / 3, P.AUTORIA: 1 / 3,
                          P.COMPOSITOR: 1, P.VERIFICADOR: 1},
    Configuracao.CRUZADO: {P.ORQUESTRADOR: 1, P.COMPOSITOR: 1},
}

# O teto por pergunta, sem a reescrita; a revalidação usa o modelo do especialista que ela aciona.
_COMPLETO = {P.ORQUESTRADOR: 1, P.CODIGO: 1, P.DOCUMENTACAO: 1, P.PORQUE: 1, P.AUTORIA: 1,
             P.COMPOSITOR: 1, P.VERIFICADOR: 1}
MAXIMAS: Mapping[Configuracao, Mapping[PapelAgente, int]] = {
    Configuracao.BASE: {P.COMPOSITOR: 1},
    Configuracao.AGENTICO: _COMPLETO,
    Configuracao.SEM_A3: {p: n for p, n in _COMPLETO.items() if p is not P.PORQUE},
    Configuracao.CRUZADO: _COMPLETO,
}
REVALIDACAO = 1  # no máximo uma por pergunta, nas configurações com o verificador


@dataclass(frozen=True)
class Estimativa:
    perfil_versao: int
    pendentes: Mapping[Configuracao, int]
    previstas: Mapping[str, float]  # modelo → chamadas
    maximas: Mapping[str, int]  # modelo → chamadas, cada modelo no pior caso dele
    total_previsto: float
    total_maximo: int


class EstimarRodada:
    def __init__(self, armazem: ArmazemAvaliacao, perfis: Perfis):
        self._armazem = armazem
        self._perfis = perfis

    def __call__(
        self,
        rodada: str | None = None,
        configuracoes: Sequence[Configuracao] = tuple(Configuracao),
        versao_perfil: int | None = None,
    ) -> Estimativa:
        perguntas = carregar_golden(self._armazem)
        dados = self._armazem.ler_registro(rodada) if rodada else None
        if dados is not None:
            versao_perfil = RegistroRodada.de_dict(dados).perfil_versao
        perfil = self._perfis.obter(versao_perfil) if versao_perfil is not None else self._perfis.ativo()
        if perfil is None:
            raise ValueError("Não há a versão do perfil para estimar")
        feitas = ultimas(Saida.de_dict(d) for d in self._armazem.saidas(rodada)) if dados is not None else {}
        pendentes = {
            c: sum(
                1 for p in perguntas
                if (s := feitas.get((p.id, c))) is None or s.situacao is SituacaoSaida.PENDENTE
            )
            for c in configuracoes
        }
        return _estimar(perfil, pendentes)


def _estimar(perfil: Perfil, pendentes: Mapping[Configuracao, int]) -> Estimativa:
    previstas: dict[str, float] = {}
    maximas: dict[str, int] = {}
    total_maximo = 0
    for configuracao, n in pendentes.items():
        for papel, chamadas in PREVISTAS[configuracao].items():
            modelo = _modelo(perfil, papel)
            previstas[modelo] = previstas.get(modelo, 0) + chamadas * n
        maximo = MAXIMAS[configuracao]
        for papel, chamadas in maximo.items():
            modelo = _modelo(perfil, papel)
            maximas[modelo] = maximas.get(modelo, 0) + chamadas * n
        com_verificador = P.VERIFICADOR in maximo
        if com_verificador:
            # A revalidação pode cair em qualquer especialista: cada modelo deles conta no seu pior caso.
            for modelo in {_modelo(perfil, p) for p in maximo if p in _ESPECIALISTAS}:
                maximas[modelo] += REVALIDACAO * n
        total_maximo += (sum(maximo.values()) + (REVALIDACAO if com_verificador else 0)) * n
    return Estimativa(
        perfil.versao, dict(pendentes), previstas, maximas, round(sum(previstas.values()), 1), total_maximo
    )


_ESPECIALISTAS = {P.CODIGO, P.DOCUMENTACAO, P.PORQUE, P.AUTORIA}


def _modelo(perfil: Perfil, papel: PapelAgente) -> str:
    """O primário do papel no mapa; sem ele, o modelo do perfil, como o `Responder` faz."""
    mapa = perfil.parametros.modelos
    cadeia = mapa.para(papel) if mapa else None
    return cadeia[0] if cadeia else perfil.parametros.modelo
