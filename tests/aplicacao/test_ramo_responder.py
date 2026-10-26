"""O `responder` com um ramo nomeado na pergunta, nos dois modos (SPEC-044)."""

from dataclasses import replace
from datetime import UTC, datetime

import pytest

from rag_fabrica.aplicacao.prompt import INSTRUCOES_REESCRITA
from rag_fabrica.aplicacao.responder import Responder
from rag_fabrica.dominio import Mensagem, PapelMensagem
from rag_fabrica.dominio.agentes import ModoResposta
from tests import fakes
from tests.aplicacao.multiagente import mundo
from tests.aplicacao.multiagente.test_fluxo import RESPOSTAS, USUARIO, GeradorDosPapeis, numero, plano
from tests.aplicacao.test_ramo_recuperacao import CHUNKS

NOTA = "a pergunta é sobre o ramo dev"
QUANDO = datetime(2026, 10, 26, tzinfo=UTC)


@pytest.fixture
def mundo_dos_ramos():
    embedder, indice, catalogo = fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso()
    repositorio = mundo.indexar(indice, embedder, CHUNKS)
    return embedder, indice, catalogo, [repositorio]


def _responder(mundo_dos_ramos, modo=ModoResposta.SIMPLES, respostas=None, **perfil):
    embedder, indice, catalogo, escopo = mundo_dos_ramos
    simples = {"simples": lambda c: f"O login usa jwt [{numero(c, 'src/login.py')}]."}
    gerador = GeradorDosPapeis(RESPOSTAS | simples | (respostas or {}))
    caso = Responder(
        embedder, indice, gerador, catalogo, fakes.RelogioFalso(),
        fakes.PerfisFalso(replace(fakes.PARAMETROS, **({"limiar": 2.0} | perfil))), fakes.PseudonimizadorFalso(),
        modo=modo,
    )
    return caso, gerador, catalogo, escopo


def test_simples_busca_no_ramo_da_pergunta_e_avisa_o_modelo(mundo_dos_ramos):
    caso, gerador, _, escopo = _responder(mundo_dos_ramos)

    resposta = caso(USUARIO, "O que já tem de login jwt na dev?", escopo)

    conteudo = gerador.conteudo("simples")
    assert "src/antigo.py" not in conteudo and "src/login.py" in conteudo
    assert NOTA in conteudo
    assert "mapa do repositório" not in conteudo  # o mapa é do main
    assert resposta.fontes[0].ramo == "dev" and resposta.fontes[0].sha == "ponta-dev"


def test_sem_ramo_na_pergunta_nada_muda(mundo_dos_ramos):
    caso, gerador, _, escopo = _responder(mundo_dos_ramos)

    caso(USUARIO, "O que já tem de login jwt?", escopo)

    conteudo = gerador.conteudo("simples")
    assert "src/antigo.py" in conteudo and "a pergunta é sobre o ramo" not in conteudo


def test_reescrita_com_historico_tambem_reconhece_o_ramo(mundo_dos_ramos):
    caso, gerador, _, escopo = _responder(
        mundo_dos_ramos, respostas={"reescrita": "O que tem de login jwt no ramo dev?"}
    )
    historico = [
        Mensagem(PapelMensagem.USUARIO, "O que tem na dev?", QUANDO),
        Mensagem(PapelMensagem.ASSISTENTE, "O dev tem o login.", QUANDO),
    ]

    caso(USUARIO, "e de login jwt?", escopo, historico=historico)

    conteudo = gerador.conteudo("simples")
    assert "src/antigo.py" not in conteudo and NOTA in conteudo


def test_reescrita_manda_manter_o_nome_do_ramo():
    assert "ramo" in INSTRUCOES_REESCRITA


def test_multiagente_busca_no_ramo_e_avisa_especialistas_e_compositor(mundo_dos_ramos):
    caso, gerador, _, escopo = _responder(
        mundo_dos_ramos, ModoResposta.MULTIAGENTE, respostas={"orquestrador": plano("codigo", "porque")}
    )

    caso(USUARIO, "O que já tem de login jwt na dev?", escopo)

    especialista = gerador.conteudo("codigo")
    assert "src/antigo.py" not in especialista and "src/login.py" in especialista
    assert NOTA in especialista
    assert NOTA in gerador.conteudo("compositor")
    assert "(ramo dev)" in gerador.conteudo("compositor")
