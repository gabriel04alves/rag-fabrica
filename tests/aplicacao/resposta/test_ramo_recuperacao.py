"""Recuperação restrita ao ramo pedido, nos dois modos (SPEC-044)."""

from dataclasses import replace

import pytest

from rag_fabrica.aplicacao.resposta.multiagente.ferramentas import Ferramentas
from rag_fabrica.aplicacao.resposta.saida import com_fontes
from rag_fabrica.aplicacao.resposta.simples import EstrategiaSimples
from rag_fabrica.dominio import ClasseAtivo
from rag_fabrica.dominio.resposta.agentes import PapelAgente
from tests import fakes
from tests.aplicacao.resposta.multiagente import mundo

PERGUNTA = "login token jwt"
RAMOS_PADRAO = {"fabrica-ifc/portal": "main"}

# O mesmo arquivo em versões diferentes: uma só no main, outra no main e no dev.
SO_MAIN = replace(mundo.CODIGO, caminho="src/antigo.py", ramos=("main",), ramo="main", blob="b1")
NOS_DOIS = replace(mundo.CODIGO, ramos=("main", "dev"), ramo="main", blob="b2")
DOC_DEV = replace(mundo.DOC, ramos=("dev",), ramo="dev", sha="ponta-dev", blob="b3")
CHUNKS = [SO_MAIN, NOS_DOIS, DOC_DEV, mundo.ISSUE, mundo.MAPA]


@pytest.fixture
def ambiente():
    embedder, indice = fakes.EmbedderFalso(), fakes.IndiceFalso()
    repositorio = mundo.indexar(indice, embedder, CHUNKS)
    return embedder, indice, [repositorio]


def _perfil():
    return fakes.PerfisFalso(replace(fakes.PARAMETROS, limiar=2.0)).ativo()


def test_simples_busca_so_os_arquivos_do_ramo(ambiente):
    embedder, indice, escopo = ambiente
    evidencia, proximos = EstrategiaSimples(embedder, indice).recuperar(PERGUNTA, escopo, [], _perfil(), ramo="dev")
    caminhos = {t.chunk.caminho for t in evidencia}
    assert "src/antigo.py" not in caminhos
    assert {"src/login.py", "README.md", "issues/7"} <= caminhos
    assert "src/antigo.py" not in {t.chunk.caminho for t in proximos}


def test_arquivo_achado_no_filtro_cita_o_ramo_pedido_e_a_ponta_dele(ambiente):
    embedder, indice, escopo = ambiente
    evidencia, _ = EstrategiaSimples(embedder, indice).recuperar(PERGUNTA, escopo, [], _perfil(), ramo="dev")
    login = next(t.chunk for t in evidencia if t.chunk.caminho == "src/login.py")
    assert (login.ramo, login.sha) == ("dev", "ponta-dev")
    issue = next(t.chunk for t in evidencia if t.chunk.caminho == "issues/7")
    assert (issue.ramo, issue.sha) == ("", "sha1")  # issue não tem ramo

    resposta = com_fontes("O login usa jwt [1].", [next(t for t in evidencia if t.chunk is login)], RAMOS_PADRAO)
    assert resposta.fontes[0].rotulo().endswith("(ramo dev)")
    assert "/blob/ponta-dev/src/login.py" in resposta.fontes[0].permalink()


def test_ramo_padrao_pedido_nao_ganha_rotulo(ambiente):
    embedder, indice, escopo = ambiente
    evidencia, _ = EstrategiaSimples(embedder, indice).recuperar(PERGUNTA, escopo, [], _perfil(), ramo="main")
    login = next(t for t in evidencia if t.chunk.caminho == "src/login.py")
    assert login.chunk.sha == "ponta-main"
    assert "ramo" not in com_fontes("x [1]", [login], RAMOS_PADRAO).fontes[0].rotulo()


def test_sem_ramo_a_busca_nao_muda(ambiente):
    embedder, indice, escopo = ambiente
    evidencia, _ = EstrategiaSimples(embedder, indice).recuperar(PERGUNTA, escopo, [], _perfil())
    assert "src/antigo.py" in {t.chunk.caminho for t in evidencia}
    assert next(t.chunk for t in evidencia if t.chunk.caminho == "src/login.py") == NOS_DOIS


def test_mapa_fica_fora_com_ramo_que_nao_e_o_padrao(ambiente):
    embedder, indice, escopo = ambiente
    simples = EstrategiaSimples(embedder, indice)
    assert simples.mapas(escopo, [], ramo="dev") == []
    assert [t.chunk for t in simples.mapas(escopo, [], ramo="main")] == [mundo.MAPA]
    assert [t.chunk for t in simples.mapas(escopo, [])] == [mundo.MAPA]
    ferramentas = Ferramentas(embedder, indice)
    assert ferramentas.mapa(escopo, ramo="dev") == []
    assert [t.chunk for t in ferramentas.mapa(escopo, ramo="main")] == [mundo.MAPA]


def test_multiagente_busca_so_os_arquivos_do_ramo(ambiente):
    embedder, indice, escopo = ambiente
    ferramentas = Ferramentas(embedder, indice)
    evidencia, proximos = ferramentas.buscar(PapelAgente.CODIGO, PERGUNTA, escopo, [], _perfil(), ramo="dev")
    assert {t.chunk.caminho for t in evidencia} == {"src/login.py"}  # o mapa é do main
    login = next(t.chunk for t in evidencia if t.chunk.caminho == "src/login.py")
    assert (login.ramo, login.sha) == ("dev", "ponta-dev")
    assert "src/antigo.py" not in {t.chunk.caminho for t in proximos}
    documentacao, _ = ferramentas.buscar(PapelAgente.DOCUMENTACAO, PERGUNTA, escopo, [], _perfil(), ramo="dev")
    assert [t.chunk.classe for t in documentacao] == [ClasseAtivo.DOCUMENTACAO]


# A palavra do ramo puxava o `.devcontainer` para o topo (consultas 3 e 5 do passo manual).
DEVCONTAINER = replace(
    fakes.chunk(".devcontainer/devcontainer.json", "dev container docker python"),
    ramos=("dev",), ramo="dev", blob="d1",
)
HOME = replace(fakes.chunk("home.py", "pagina inicial desenvolvido streamlit"), ramos=("dev",), ramo="dev", blob="h1")


@pytest.mark.parametrize("modo", ["simples", "multiagente"])
def test_nome_do_ramo_nao_vai_ao_embedding(modo):
    embedder, indice = fakes.EmbedderFalso(), fakes.IndiceFalso()
    escopo = [mundo.indexar(indice, embedder, [DEVCONTAINER, HOME])]
    pergunta = "o que foi desenvolvido na dev"
    if modo == "simples":
        evidencia, _ = EstrategiaSimples(embedder, indice).recuperar(pergunta, escopo, [], _perfil(), ramo="dev")
    else:
        ferramentas = Ferramentas(embedder, indice)
        evidencia, _ = ferramentas.buscar(PapelAgente.CODIGO, pergunta, escopo, [], _perfil(), ramo="dev")
    assert evidencia[0].chunk.caminho == "home.py"
