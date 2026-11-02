"""Domínio do modo multiagente: plano, veredito, etapas e marcas (SPEC-039)."""

import json

import pytest

from rag_fabrica.dominio import TipoFonte
from rag_fabrica.dominio.resposta.agentes import (
    ESFORCO_POR_PAPEL,
    ESPECIALIDADES,
    ESPECIALISTAS,
    Esforco,
    Estilo,
    Etapa,
    ModoResposta,
    PapelAgente,
    Plano,
    PlanoInvalido,
    Risco,
    SituacaoEtapa,
    SituacaoVeredito,
    Veredito,
    VereditoInvalido,
    contar_marcas_gerais,
)


def test_cada_especialista_le_so_a_sua_classe():
    assert ESPECIALIDADES[PapelAgente.CODIGO] == {TipoFonte.CODIGO, TipoFonte.MAPA}
    assert ESPECIALIDADES[PapelAgente.DOCUMENTACAO] == {TipoFonte.DOC, TipoFonte.DOCUMENTO}
    assert ESPECIALIDADES[PapelAgente.PORQUE] == {
        TipoFonte.ISSUE, TipoFonte.PR, TipoFonte.COMMIT, TipoFonte.LINHA_DO_TEMPO
    }
    assert ESPECIALIDADES[PapelAgente.AUTORIA] == {TipoFonte.AUTORIA}
    # Nenhum tipo de fonte fica sem dono, e nenhum tem dois.
    tipos = [t for p in ESPECIALISTAS for t in ESPECIALIDADES[p]]
    assert sorted(tipos) == sorted(TipoFonte)


def test_esforco_de_cada_papel():
    assert ESFORCO_POR_PAPEL[PapelAgente.ORQUESTRADOR] is Esforco.LEVE
    assert ESFORCO_POR_PAPEL[PapelAgente.REESCRITA] is Esforco.LEVE
    assert ESFORCO_POR_PAPEL[PapelAgente.COMPOSITOR] is Esforco.FORTE
    assert ESFORCO_POR_PAPEL[PapelAgente.VERIFICADOR] is Esforco.MEDIO
    assert all(ESFORCO_POR_PAPEL[p] is Esforco.MEDIO for p in ESPECIALISTAS)


def _plano(**campos) -> str:
    base = {
        "agentes": [{"agente": "codigo", "subpergunta": "Onde está o login?"}],
        "mapa": False,
        "historico": False,
        "risco": "nenhum",
    }
    return json.dumps(base | campos)


def test_plano_le_o_json_do_orquestrador():
    plano = Plano.de_json(_plano(
        agentes=[
            {"agente": "codigo", "subpergunta": "Onde está o login?"},
            {"agente": "porque", "subpergunta": "Por que JWT?"},
        ],
        mapa=True,
        risco="versao",
    ))

    assert [t.papel for t in plano.tarefas] == [PapelAgente.CODIGO, PapelAgente.PORQUE]
    assert plano.tarefas[1].subpergunta == "Por que JWT?"
    assert plano.mapa and not plano.historico
    assert plano.risco is Risco.VERSAO


def test_plano_aceita_json_em_bloco_de_codigo():
    plano = Plano.de_json("```json\n" + _plano() + "\n```")

    assert plano.tarefas[0].papel is PapelAgente.CODIGO


def test_plano_ignora_campo_de_repositorio():
    """Os agentes não escolhem o repositório: o escopo é do usuário (B2)."""
    bruto = json.loads(_plano())
    bruto["repositorio"] = "outra-org/outro"
    bruto["agentes"][0]["repositorio"] = "outra-org/outro"

    plano = Plano.de_json(json.dumps(bruto))

    assert "repositorio" not in json.dumps(plano.como_dict())


def test_plano_junta_agente_repetido_e_ignora_desconhecido():
    plano = Plano.de_json(_plano(agentes=[
        {"agente": "codigo", "subpergunta": "a"},
        {"agente": "codigo", "subpergunta": "b"},
        {"agente": "compositor", "subpergunta": "c"},
        {"agente": "internet", "subpergunta": "d"},
    ]))

    assert [(t.papel, t.subpergunta) for t in plano.tarefas] == [(PapelAgente.CODIGO, "a")]


@pytest.mark.parametrize(
    "texto",
    [
        "não é json",
        "[]",
        _plano(agentes=[]),
        _plano(agentes=[{"agente": "internet", "subpergunta": "x"}]),
        _plano(agentes=[{"agente": "codigo", "subpergunta": "  "}]),
        _plano(agentes="codigo"),
    ],
)
def test_plano_invalido_ou_vazio(texto):
    with pytest.raises(PlanoInvalido):
        Plano.de_json(texto)


def test_plano_com_risco_desconhecido_fica_sem_risco():
    assert Plano.de_json(_plano(risco="outro")).risco is Risco.NENHUM


def test_plano_vai_e_volta_pelo_dict():
    plano = Plano.de_json(_plano(mapa=True, historico=True))

    assert Plano.de_json(json.dumps(plano.como_dict())) == plano


def test_veredito_aprovado():
    veredito = Veredito.de_json(json.dumps({"situacao": "aprovada", "resposta": "ok [1]", "problemas": []}))

    assert veredito.situacao is SituacaoVeredito.APROVADA
    assert veredito.revalidar is None


def test_veredito_corrigido_com_pedido_de_revalidacao():
    veredito = Veredito.de_json(json.dumps({
        "situacao": "corrigida",
        "resposta": "texto corrigido [1]",
        "problemas": ["afirmação sobre o projeto com [geral]"],
        "revalidar": {"agente": "codigo", "subpergunta": "Qual a versão do Django no ramo main?"},
    }))

    assert veredito.situacao is SituacaoVeredito.CORRIGIDA
    assert veredito.resposta == "texto corrigido [1]"
    assert veredito.problemas == ("afirmação sobre o projeto com [geral]",)
    assert veredito.revalidar is not None
    assert veredito.revalidar.papel is PapelAgente.CODIGO


def test_veredito_ignora_revalidacao_de_papel_que_nao_e_especialista():
    veredito = Veredito.de_json(json.dumps({
        "situacao": "aprovada", "resposta": "ok", "revalidar": {"agente": "compositor", "subpergunta": "x"}
    }))

    assert veredito.revalidar is None


@pytest.mark.parametrize(
    "texto",
    ["{", json.dumps({"situacao": "talvez", "resposta": "x"}), json.dumps({"situacao": "corrigida", "resposta": " "})],
)
def test_veredito_invalido(texto):
    with pytest.raises(VereditoInvalido):
        Veredito.de_json(texto)


def test_conta_marcas_gerais():
    texto = "Um serializer converte objetos [geral]. O projeto usa DRF [1]. JWT assina tokens [Geral]."

    assert contar_marcas_gerais(texto) == 2
    assert contar_marcas_gerais("sem marca [1]") == 0


def test_etapa_e_estilo_e_modo():
    etapa = Etapa(
        ordem=1, papel=PapelAgente.ORQUESTRADOR, esforco=Esforco.LEVE, modelo="p:m",
        situacao=SituacaoEtapa.OK, latencia_ms=10,
    )

    assert etapa.tokens_entrada is None and etapa.erro is None
    assert Estilo.DIDATICO.value == "didatico"
    assert {m.value for m in ModoResposta} >= {"simples", "multiagente"}
