"""O rótulo "em andamento" na fonte, no contexto e na resposta (SPEC-043, RF12)."""

import json
from dataclasses import replace

import pytest

from rag_fabrica.aplicacao.resposta.prompt import bloco_trecho
from rag_fabrica.aplicacao.resposta.responder import Responder
from rag_fabrica.dominio import Trecho
from rag_fabrica.dominio.resposta.agentes import ModoResposta
from tests import fakes
from tests.aplicacao.resposta.multiagente import mundo
from tests.aplicacao.resposta.multiagente.test_fluxo import RESPOSTAS, USUARIO, GeradorDosPapeis, numero, numero_da_fonte

RAMOS_PADRAO = {"fabrica-ifc/portal": "main"}
COMPOSE = replace(
    fakes.chunk("docker-compose.yml", "docker compose servicos banco"),
    ramos=("feature/new-version",), ramo="feature/new-version", sha="ponta-feature", blob="c1", em_andamento=True,
)
LOGIN = replace(fakes.chunk("src/login.py", "login token jwt"), ramos=("main",), ramo="main", blob="l1")
NOTA = "Parte desta resposta vem de ramos em andamento (feature/new-version)"


def test_fonte_em_andamento_traz_o_ramo_e_o_rotulo():
    fonte = COMPOSE.fonte("main")
    assert fonte.em_andamento and fonte.ramo == "feature/new-version"
    assert fonte.rotulo().endswith("(ramo feature/new-version, em andamento)")
    assert LOGIN.fonte("main").rotulo() == "src/login.py, L1–L1"


def test_contexto_diz_ao_modelo_que_o_trecho_esta_em_andamento():
    bloco = bloco_trecho(1, Trecho(COMPOSE, 0.1), RAMOS_PADRAO)
    assert "em andamento" in bloco and 'ramo="feature/new-version"' in bloco


def test_mensagem_gravada_guarda_o_em_andamento(tmp_path):
    from rag_fabrica.adaptadores.sqlite.mappers import resposta as _resposta, resposta_json as _resposta_json
    from rag_fabrica.dominio import Resposta

    resposta = Resposta("Sobe com docker [1].", [COMPOSE.fonte("main")], [1], False)
    assert _resposta(_resposta_json(resposta)).fontes[0].em_andamento


def _responder(modo, respostas):
    embedder, indice, catalogo = fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso()
    escopo = [mundo.indexar(indice, embedder, [LOGIN, COMPOSE])]
    caso = Responder(
        embedder, indice, GeradorDosPapeis(RESPOSTAS | respostas), catalogo, fakes.RelogioFalso(),
        fakes.PerfisFalso(replace(fakes.PARAMETROS, limiar=0.5)), fakes.PseudonimizadorFalso(), modo=modo,
    )
    return caso, escopo


PLANO = json.dumps({
    "agentes": [{"agente": "codigo", "subpergunta": "docker compose servicos banco"}],
    "mapa": False, "historico": False, "risco": "nenhum",
})


@pytest.mark.parametrize(
    ("modo", "respostas"),
    [
        (ModoResposta.SIMPLES, {"simples": "Sobe com docker compose [1]."}),
        (
            ModoResposta.MULTIAGENTE,
            {
                "orquestrador": PLANO,
                "codigo": lambda c: f"O compose sobe o banco [{numero(c, 'docker-compose.yml')}].",
                "compositor": lambda c: f"Sobe com docker compose [{numero_da_fonte(c, 'docker-compose.yml')}].",
            },
        ),
    ],
)
def test_resposta_com_fonte_em_andamento_ganha_a_nota_fixa(modo, respostas):
    caso, escopo = _responder(modo, respostas)

    resposta = caso(USUARIO, "Como subir com docker compose servicos banco?", escopo)

    assert not resposta.abstencao
    assert resposta.fontes[0].em_andamento
    assert resposta.texto.rstrip().endswith(
        f"{NOTA}, que ainda não estão no principal nem na integração."
    )


def test_resposta_sem_fonte_em_andamento_nao_ganha_a_nota():
    caso, escopo = _responder(ModoResposta.SIMPLES, {"simples": "O login usa jwt [1]."})
    resposta = caso(USUARIO, "login token jwt", escopo)
    assert "em andamento" not in resposta.texto
