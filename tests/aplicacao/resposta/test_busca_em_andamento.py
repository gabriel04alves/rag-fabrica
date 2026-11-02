"""Principal e integração primeiro; o ramo em andamento só sem arquivo deles (SPEC-043, ADR-0027)."""

from dataclasses import replace

import pytest

from rag_fabrica.aplicacao.resposta.multiagente.ferramentas import Ferramentas
from rag_fabrica.aplicacao.resposta.simples import EstrategiaSimples
from rag_fabrica.dominio import ClasseAtivo, TipoFonte
from rag_fabrica.dominio.resposta.agentes import PapelAgente
from tests import fakes
from tests.aplicacao.resposta.multiagente import mundo

LOGIN = replace(fakes.chunk("src/login.py", "login token jwt"), ramos=("main", "dev"), ramo="main", blob="l1")
# O mesmo assunto num ramo em andamento: perde para o login do principal.
LOGIN_NOVO = replace(
    fakes.chunk("src/login_novo.py", "login token jwt oauth"),
    ramos=("feature/new-version",), ramo="feature/new-version", blob="l2", em_andamento=True,
)
COMPOSE = replace(
    fakes.chunk("docker-compose.yml", "docker compose servicos banco"),
    ramos=("feature/new-version",), ramo="feature/new-version", blob="c1", em_andamento=True,
)
PR_DOCKER = replace(
    fakes.chunk("pull/9", "docker compose servicos", ClasseAtivo.RACIOCINIO, TipoFonte.PR), ramos=("feature/new-version", "dev")
)
CHUNKS = [LOGIN, LOGIN_NOVO, COMPOSE, PR_DOCKER]


@pytest.fixture
def ambiente():
    embedder, indice = fakes.EmbedderFalso(), fakes.IndiceFalso()
    return embedder, indice, [mundo.indexar(indice, embedder, CHUNKS)]


def _perfil(limiar=0.5):
    return fakes.PerfisFalso(replace(fakes.PARAMETROS, limiar=limiar)).ativo()


def _simples(ambiente, pergunta):
    embedder, indice, escopo = ambiente
    return EstrategiaSimples(embedder, indice).recuperar(pergunta, escopo, [], _perfil())


def _multiagente(ambiente, pergunta, papel=PapelAgente.CODIGO):
    embedder, indice, escopo = ambiente
    return Ferramentas(embedder, indice).buscar(papel, pergunta, escopo, [], _perfil())


@pytest.mark.parametrize("buscar", [_simples, _multiagente])
def test_com_arquivo_do_principal_o_em_andamento_fica_fora(ambiente, buscar):
    evidencia, proximos = buscar(ambiente, "login token jwt")
    caminhos = {t.chunk.caminho for t in evidencia}
    assert "src/login.py" in caminhos
    assert "src/login_novo.py" not in caminhos
    assert "src/login_novo.py" not in {t.chunk.caminho for t in proximos}


@pytest.mark.parametrize("buscar", [_simples, _multiagente])
def test_sem_arquivo_do_principal_o_em_andamento_entra(ambiente, buscar):
    evidencia, _ = buscar(ambiente, "docker compose servicos banco")
    compose = next(t.chunk for t in evidencia if t.chunk.caminho == "docker-compose.yml")
    assert compose.em_andamento and compose.ramo == "feature/new-version"


def test_pr_sozinho_nao_basta_para_deixar_o_em_andamento_de_fora(ambiente):
    # O PR do docker está abaixo do limiar na primeira busca, mas não é arquivo.
    evidencia, _ = _simples(ambiente, "docker compose servicos banco")
    assert {"pull/9", "docker-compose.yml"} <= {t.chunk.caminho for t in evidencia}


def test_especialista_sem_arquivo_nao_faz_a_segunda_busca(ambiente):
    embedder, indice, escopo = ambiente
    chamadas = []
    buscar = indice.buscar
    indice.buscar = lambda *a, **k: chamadas.append(k.get("em_andamento")) or buscar(*a, **k)
    Ferramentas(embedder, indice).buscar(PapelAgente.PORQUE, "docker compose", escopo, [], _perfil())
    assert chamadas == [False]


def test_ramo_nomeado_nao_usa_as_duas_etapas(ambiente):
    embedder, indice, escopo = ambiente
    evidencia, _ = EstrategiaSimples(embedder, indice).recuperar(
        "login token jwt oauth", escopo, [], _perfil(), ramo="feature/new-version"
    )
    assert "src/login_novo.py" in {t.chunk.caminho for t in evidencia}
