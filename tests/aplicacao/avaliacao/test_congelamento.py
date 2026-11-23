"""Fila parada, fotografia do índice e registro da rodada (SPEC-057, RF19, RNF03)."""

import json
from dataclasses import replace
from datetime import UTC, datetime

import pytest

from rag_fabrica.aplicacao.avaliacao.congelamento import (
    RodadaRecusada,
    exigir_fila_parada,
    exigir_perfil,
    fotografar,
    instrucoes_por_configuracao,
    registrar_rodada,
)
from rag_fabrica.dominio import MapaModelos, Repositorio, RepositorioIndexado, StatusJob, TipoJob
from rag_fabrica.dominio.avaliacao import ler_golden
from rag_fabrica.dominio.resposta.agentes import PapelAgente
from tests import fakes

PAINEL, FABROKU = Repositorio("o", "painel"), Repositorio("o", "fabroku")
PARAMETROS = replace(
    fakes.PARAMETROS, modelos=MapaModelos.de({PapelAgente.COMPOSITOR: ["groq:forte"]}), politica="Sem salários."
)


class AmbienteFalso:
    def commit(self):
        return "c0ffee"

    def bibliotecas(self):
        return {"chromadb": "1.5.9"}

    def coleta_discussoes(self, repositorio):
        return "2026-11-30T12:00:00+00:00" if repositorio == "o/painel" else None


def _catalogo():
    catalogo = fakes.CatalogoFalso()
    for repo, sha in ((PAINEL, "s1"), (FABROKU, "s2")):
        catalogo.registrar_repositorio(
            RepositorioIndexado(repo, sha, f"col-{repo.nome}", {}, datetime(2026, 11, 1, tzinfo=UTC), fakes.RAMOS)
        )
    return catalogo


def _golden():
    linhas = [
        {"id": f"{p}-1", "projeto": p, "repositorios": [r], "categoria": "A5", "pergunta": "?",
         "resposta_referencia": "r", "ativos_referencia": [{"tipo": "autoria", "repositorio": r}]}
        for p, r in (("Painel", "o/painel"), ("Fabroku", "o/fabroku"))
    ]
    return ler_golden([json.dumps(l) for l in linhas])


def test_recusa_com_job_pendente_ou_em_execucao():
    fila = fakes.FilaFalsa()
    exigir_fila_parada(fila)
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": "o/painel"}, "admin", datetime(2026, 11, 1, tzinfo=UTC))
    with pytest.raises(RodadaRecusada, match="1 job"):
        exigir_fila_parada(fila)


def test_recusa_perfil_sem_o_compositor():
    perfil = fakes.PerfisFalso().ativo()
    with pytest.raises(RodadaRecusada, match="compositor"):
        exigir_perfil(perfil)
    exigir_perfil(fakes.PerfisFalso(PARAMETROS).ativo())


def test_fotografia_com_shas_ramos_documentos_e_perfil():
    from rag_fabrica.dominio import ClasseAtivo, Documento, FormatoDocumento

    feito = datetime(2026, 11, 1, tzinfo=UTC)
    indexado = Documento(7, "Ata.pdf", FormatoDocumento.PDF, ClasseAtivo.REUNIOES, "h7", 10, feito, versao=2, colecao="docs")
    pendente = replace(indexado, id=8, colecao=None)
    perfil = fakes.PerfisFalso(PARAMETROS).ativo()
    foto = fotografar(["o/painel", "o/fabroku"], _catalogo(), [pendente, indexado], perfil)
    assert [(d.id, d.versao, d.hash) for d in foto.documentos] == [(7, 2, "h7")]
    assert [(r.nome, r.sha) for r in foto.repositorios] == [("o/fabroku", "s2"), ("o/painel", "s1")]
    assert foto.repositorios[0].ramos[0].nome == "main" and foto.perfil_versao == 1
    with pytest.raises(RodadaRecusada, match="o/outro"):
        fotografar(["o/outro"], _catalogo(), [], perfil)


def test_registro_tem_o_que_reproduz_a_rodada():
    perfil = fakes.PerfisFalso(PARAMETROS).ativo()
    perguntas = _golden()
    foto = fotografar(["o/painel", "o/fabroku"], _catalogo(), [], perfil)
    registro = registrar_rodada(
        "r1", "2026-12-01T10:00:00+00:00", perguntas, perfil, foto, fakes.IndiceFalso(), fakes.EmbedderFalso(),
        AmbienteFalso(),
    )
    assert registro.codigo_sha == "c0ffee" and registro.bibliotecas == {"chromadb": "1.5.9"}
    assert registro.modelos == {"compositor": ["groq:forte"]} and registro.politica == "Sem salários."
    assert registro.limiar == PARAMETROS.limiar and registro.top_k == PARAMETROS.top_k
    assert set(registro.instrucoes) == {"base", "agentico", "sem-a3", "cruzado"}
    assert registro.instrucoes["agentico"] == registro.instrucoes["cruzado"] != registro.instrucoes["sem-a3"]
    assert registro.instrucoes == instrucoes_por_configuracao(perfil)
    assert registro.hnsw == {"col-fabroku": {"hnsw": {"space": "cosine"}}, "col-painel": {"hnsw": {"space": "cosine"}}}
    assert registro.coleta_discussoes == {"o/fabroku": None, "o/painel": "2026-11-30T12:00:00+00:00"}
    assert registro.escopos["Painel-1"] == {"base": ["o/painel"], "agentico": ["o/painel"],
                                           "sem-a3": ["o/painel"], "cruzado": ["o/fabroku"]}
    assert registro.embedder == {"nome": "falso-64", "revisao": "falso", "dimensao": 64}
    json.dumps(registro.como_dict())  # vai para o registro.json
