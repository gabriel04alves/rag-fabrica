"""A variante sem raciocínio: sem o porquê, sem a classe A3 e sem a linha do tempo (SPEC-057)."""

import json

from rag_fabrica.aplicacao.resposta.multiagente.fluxo import hash_multiagente
from rag_fabrica.aplicacao.resposta.multiagente.prompts import INSTRUCOES_ORQUESTRADOR, instrucoes_orquestrador
from rag_fabrica.dominio import OrigemConsulta, TipoFonte
from rag_fabrica.dominio.resposta.agentes import ESPECIALIDADES, Estilo, ModoResposta, PapelAgente, Variante
from tests.aplicacao.resposta.multiagente.test_fluxo import USUARIO, _responder, mundo_indexado, plano  # noqa: F401

A3 = ESPECIALIDADES[PapelAgente.PORQUE]
SEM = Variante.SEM_RACIOCINIO


def _rastrear(caso, escopo, pergunta="Por que o login usa JWT?"):
    return caso.rastrear(USUARIO, pergunta, escopo, origem=OrigemConsulta.AVALIACAO, variante=SEM)


def test_orquestrador_recebe_tres_agentes_sem_a_marca_de_historico(mundo_indexado):
    caso, gerador, _, escopo = _responder(mundo_indexado)
    _rastrear(caso, escopo)
    instrucoes = gerador.chamadas[0][0]
    assert instrucoes == instrucoes_orquestrador(SEM) != INSTRUCOES_ORQUESTRADOR
    assert "- porque:" not in instrucoes and '"historico"' not in instrucoes
    for agente in ("codigo", "documentacao", "autoria"):
        assert f"- {agente}:" in instrucoes


def test_plano_com_o_porque_perde_a_tarefa_e_a_linha_do_tempo(mundo_indexado):
    caso, gerador, _, escopo = _responder(mundo_indexado, {"orquestrador": plano("codigo", "porque", historico=True)})
    resposta, consulta = _rastrear(caso, escopo)
    assert "porque" not in gerador.papeis and "codigo" in gerador.papeis
    assert [a["agente"] for a in consulta.plano["agentes"]] == ["codigo"] and not consulta.plano["historico"]
    assert not any(t.chunk.tipo_fonte in A3 for t in consulta.trechos + consulta.contexto)
    assert not any(f.tipo_fonte in A3 for f in resposta.fontes)
    assert consulta.instrucoes_hash == hash_multiagente(Estilo.DIDATICO, "", SEM) != hash_multiagente(Estilo.DIDATICO)


def test_plano_so_com_o_porque_cai_no_simples_sem_os_tipos_a3(mundo_indexado):
    caso, gerador, _, escopo = _responder(mundo_indexado, {"orquestrador": plano("porque")})
    _, consulta = _rastrear(caso, escopo)
    assert consulta.modo == ModoResposta.SIMPLES_POR_FALHA.value
    assert consulta.trechos and not any(t.chunk.tipo_fonte in A3 for t in consulta.trechos)
    assert "issues/7" not in gerador.conteudo("simples") and "commit/abc1234" not in gerador.conteudo("simples")


def test_revalidacao_do_porque_e_ignorada(mundo_indexado):
    veredito = json.dumps({
        "situacao": "corrigida", "resposta": "c [1]", "problemas": ["sem motivo"],
        "revalidar": {"agente": "porque", "subpergunta": "por que jwt"},
    })
    caso, gerador, _, escopo = _responder(mundo_indexado, {"verificador": veredito, "revalidacao": "nunca"})
    resposta, consulta = _rastrear(caso, escopo)
    assert "revalidacao" not in gerador.papeis and "revalidacao" not in consulta.plano
    assert not any(t.chunk.tipo_fonte in A3 for t in consulta.trechos)


def test_a_completa_continua_com_o_porque(mundo_indexado):
    caso, gerador, _, escopo = _responder(mundo_indexado)
    _, consulta = caso.rastrear(USUARIO, "Por que o login usa JWT?", escopo)
    assert "porque" in gerador.papeis and any(t.chunk.tipo_fonte is TipoFonte.ISSUE for t in consulta.trechos)
