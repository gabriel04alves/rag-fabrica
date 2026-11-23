"""A saída guardada: da consulta ao JSON e de volta (SPEC-057)."""

import json
import math
from dataclasses import replace
from datetime import UTC, datetime

from rag_fabrica.dominio import ClasseAtivo, Consulta, Resposta, TipoFonte, Trecho
from rag_fabrica.dominio.avaliacao import Configuracao, Saida, SituacaoSaida, ultimas
from rag_fabrica.dominio.resposta.agentes import Esforco, Etapa, PapelAgente, SituacaoEtapa
from tests import fakes


def test_da_consulta_ao_json_com_trechos_contexto_e_em_andamento():
    codigo = replace(fakes.chunk("src/a.py", "x = 1"), em_andamento=True, ramo="feat")
    mapa = fakes.chunk("mapa", "m", ClasseAtivo.CODIGO, TipoFonte.MAPA)
    consulta = Consulta(
        "?", ["fabrica-ifc/portal"], [Trecho(codigo, 0.2, agente="codigo")], "m", 1200,
        datetime(2026, 12, 1, tzinfo=UTC), resposta=Resposta("Em a.py [1].\n\nnota", [codigo.fonte("main")]),
        contexto=[Trecho(mapa, math.nan)], notas=["nota"], plano={"agentes": []}, chamadas=3,
        etapas=[Etapa(1, PapelAgente.COMPOSITOR, Esforco.FORTE, "groq:x", SituacaoEtapa.OK, 300, 10, 5)],
    )
    base = Saida("p", Configuracao.AGENTICO, 1, SituacaoSaida.PENDENTE, "t", ("fabrica-ifc/portal",), "P")
    saida = Saida.de_consulta(base, consulta, 42, ["https://x"])
    assert saida.situacao is SituacaoSaida.OK and saida.consulta_id == 42 and saida.fontes_em_andamento == 1
    assert saida.trechos[0].agente == "codigo" and saida.trechos[0].texto == "x = 1"
    assert saida.contexto[0].distancia is None and saida.notas == ("nota",)
    assert saida.etapas[0].papel == "compositor" and saida.latencia_ms == 1200
    volta = Saida.de_dict(json.loads(json.dumps(saida.como_dict(), allow_nan=False)))
    assert volta == saida


def test_ultima_tentativa_de_cada_par():
    s1 = Saida("p", Configuracao.BASE, 1, SituacaoSaida.PENDENTE, "t", (), "P")
    s2 = replace(s1, tentativa=2, situacao=SituacaoSaida.OK)
    outra = replace(s1, configuracao=Configuracao.CRUZADO)
    assert ultimas([s2, s1, outra]) == {("p", Configuracao.BASE): s2, ("p", Configuracao.CRUZADO): outra}
