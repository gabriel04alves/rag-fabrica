"""Configurações, escopos e congelamento da rodada (SPEC-057, RF19, RNF03)."""

import json

import pytest

from rag_fabrica.dominio.avaliacao import (
    Configuracao,
    Congelamento,
    DocumentoCongelado,
    RamoCongelado,
    RegistroRodada,
    RepositorioCongelado,
    SituacaoRodada,
    escopos,
    ler_golden,
    projeto_do_escopo,
)
from rag_fabrica.dominio.resposta.agentes import Variante


def _pergunta(id_, projeto, repositorios):
    return json.dumps({
        "id": id_, "projeto": projeto, "repositorios": repositorios, "categoria": "A1", "pergunta": "?",
        "resposta_referencia": "r",
        "ativos_referencia": [{"tipo": "mapa", "repositorio": repositorios[0]}],
    })


PERGUNTAS = ler_golden([
    _pergunta("p1", "Painel", ["o/painel-back", "o/painel-front"]),
    _pergunta("f1", "Fabroku", ["o/fabroku-back"]),
])


def test_variante_de_cada_configuracao():
    assert Configuracao.BASE.variante is Variante.SEM_INDICE and not Configuracao.BASE.com_contexto
    assert Configuracao.SEM_A3.variante is Variante.SEM_RACIOCINIO
    assert Configuracao.AGENTICO.variante is Configuracao.CRUZADO.variante is Variante.COMPLETA


def test_cruzado_troca_o_escopo_pelo_do_outro_projeto():
    e = escopos(PERGUNTAS)
    assert e["p1"][Configuracao.AGENTICO] == ("o/painel-back", "o/painel-front")
    assert e["p1"][Configuracao.CRUZADO] == ("o/fabroku-back",)
    assert e["f1"][Configuracao.CRUZADO] == ("o/painel-back", "o/painel-front")
    assert projeto_do_escopo(PERGUNTAS[0], Configuracao.CRUZADO, ["Painel", "Fabroku"]) == "Fabroku"
    assert projeto_do_escopo(PERGUNTAS[0], Configuracao.SEM_A3, ["Painel", "Fabroku"]) == "Painel"


def test_cruzado_exige_dois_projetos():
    with pytest.raises(ValueError, match="dois projetos"):
        escopos(PERGUNTAS[:1])


def _foto(sha="aaa", versao=1, hash_doc="h1", ramos=()):
    return Congelamento(
        (RepositorioCongelado("o/painel-back", sha, "col", ramos),),
        (DocumentoCongelado(1, 1, hash_doc),),
        versao,
    )


def test_divergencias_de_sha_documento_e_perfil():
    assert _foto().divergencias(_foto()) == []
    assert "SHA" in _foto().divergencias(_foto(sha="bbb"))[0]
    assert "perfil" in _foto().divergencias(_foto(versao=2))[0]
    assert "documentos" in _foto().divergencias(_foto(hash_doc="h2"))[0]
    ramo = (RamoCongelado("dev", "x", "integracao", True),)
    assert "ramos" in _foto().divergencias(_foto(ramos=ramo))[0]


def _registro():
    return RegistroRodada(
        rodada="r1", iniciada_em="2026-12-01T10:00:00+00:00", codigo_sha="abc", perfil_versao=1, limiar=0.5,
        top_k=8, temperatura=0.2, modelos={"compositor": ["groq:x"]}, instrucoes={"base": "h"},
        bibliotecas={"chromadb": "1.5.9"}, hnsw={"col": {"hnsw": {"space": "cosine"}}},
        embedder={"nome": "e"}, coleta_discussoes={"o/painel-back": None}, escopos={"p1": {"base": ["o/x"]}},
        congelamento=_foto(), politica="Não fale de salários.",
    )


def test_conferir_no_fim_conclui_ou_invalida():
    assert _registro().conferir(_foto(), "fim").situacao is SituacaoRodada.CONCLUIDA
    invalida = _registro().conferir(_foto(sha="bbb"), "fim")
    assert invalida.situacao is SituacaoRodada.INVALIDA and invalida.divergencias


def test_registro_vai_e_volta_em_json():
    registro = _registro().conferir(_foto(sha="bbb"), "fim")
    dados = json.loads(json.dumps(registro.como_dict()))
    assert dados["politica"] == "Não fale de salários." and dados["situacao"] == "invalida"
    assert RegistroRodada.de_dict(dados) == registro
