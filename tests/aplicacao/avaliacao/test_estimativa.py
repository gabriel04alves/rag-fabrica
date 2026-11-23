"""`rodar --estimar`: chamadas previstas e máximas por modelo, só das pendentes (SPEC-057)."""

import json
from dataclasses import replace

import pytest

from rag_fabrica.aplicacao.avaliacao.estimativa import EstimarRodada
from rag_fabrica.dominio import MapaModelos
from rag_fabrica.dominio.avaliacao import Configuracao, Saida, SituacaoSaida
from rag_fabrica.dominio.resposta.agentes import PapelAgente as P
from tests import fakes

MAPA = MapaModelos.de({
    P.ORQUESTRADOR: ["groq:leve"], P.CODIGO: ["groq:medio"], P.DOCUMENTACAO: ["groq:medio"],
    P.PORQUE: ["groq:medio"], P.AUTORIA: ["groq:medio"], P.COMPOSITOR: ["gemini:forte", "groq:reserva"],
    P.VERIFICADOR: ["groq:medio"],
})


def _golden(n=2):
    return [json.dumps({
        "id": f"p-{i}", "projeto": "Painel" if i % 2 else "Fabroku", "repositorios": ["o/r"], "categoria": "A1",
        "pergunta": "?", "resposta_referencia": "r", "ativos_referencia": [{"tipo": "mapa", "repositorio": "o/r"}],
    }) for i in range(n)]


def _caso(armazem=None):
    perfis = fakes.PerfisFalso(replace(fakes.PARAMETROS, modelos=MAPA))
    return EstimarRodada(armazem or fakes.ArmazemAvaliacaoFalso(_golden()), perfis)


def test_rodada_nova_conta_todas_as_perguntas_por_modelo():
    estimativa = _caso()()
    assert estimativa.pendentes == {c: 2 for c in Configuracao}
    # Base 1 + agêntico 5 + sem A3 4 + Cruzado 2, por pergunta.
    assert estimativa.total_previsto == pytest.approx(24)
    assert estimativa.previstas["gemini:forte"] == pytest.approx(8)  # o compositor em todas, só o primário
    assert estimativa.previstas["groq:leve"] == pytest.approx(6)
    assert "groq:reserva" not in estimativa.previstas  # sem fallback
    # Máximo por pergunta: Base 1, agêntico 8, sem A3 7, Cruzado 8.
    assert estimativa.total_maximo == 2 * (1 + 8 + 7 + 8)


def test_so_as_pendentes_de_uma_rodada_retomada():
    armazem = fakes.ArmazemAvaliacaoFalso(_golden())
    armazem.gravar_registro("r1", {"perfil_versao": 1, "rodada": "r1", "iniciada_em": "x", "codigo_sha": "c",
                                   "limiar": 1, "top_k": 1, "temperatura": 0, "modelos": {}, "instrucoes": {},
                                   "bibliotecas": {}, "hnsw": {}, "embedder": {}, "coleta_discussoes": {},
                                   "escopos": {}, "congelamento": {"repositorios": [], "documentos": [],
                                                                   "perfil_versao": 1}})
    ok = Saida("p-0", Configuracao.BASE, 1, SituacaoSaida.OK, "t", ("o/r",), "Fabroku")
    pendente = replace(ok, pergunta="p-1", situacao=SituacaoSaida.PENDENTE)
    for saida in (ok, pendente):
        armazem.acrescentar_saida("r1", saida.como_dict())
    estimativa = _caso(armazem)("r1", [Configuracao.BASE])
    assert estimativa.pendentes == {Configuracao.BASE: 1} and estimativa.previstas == {"gemini:forte": 1}


def test_papel_fora_do_mapa_usa_o_modelo_do_perfil():
    perfis = fakes.PerfisFalso()
    estimativa = EstimarRodada(fakes.ArmazemAvaliacaoFalso(_golden(1)), perfis)(configuracoes=[Configuracao.BASE])
    assert estimativa.previstas == {"gerador-falso": 1}
