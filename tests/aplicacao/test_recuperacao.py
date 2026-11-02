"""Recuperação: dedup das versões e limite por repositório (SPEC-007)."""

from dataclasses import replace
from datetime import UTC, datetime

from rag_fabrica.aplicacao.resposta.responder import Responder, juntar_trechos
from rag_fabrica.dominio import Papel, Repositorio, RepositorioIndexado, Trecho, Usuario
from tests import fakes

BACK = Repositorio("fabrica-ifc", "back")
FRONT = Repositorio("fabrica-ifc", "front")
USUARIO = Usuario("ana@ifc.edu.br", Papel.USUARIO)


def _trecho(repo, caminho, distancia, linhas=(1, 9), blob="b"):
    chunk = replace(fakes.chunk(caminho, "x"), repositorio=repo, linha_inicial=linhas[0], linha_final=linhas[1], blob=blob)
    return Trecho(chunk, distancia)


def test_mantem_so_a_versao_mais_proxima_de_cada_caminho_e_linhas():
    trechos = [
        _trecho(BACK, "models.py", 0.3, blob="v2"),
        _trecho(BACK, "models.py", 0.1, blob="v1"),
        _trecho(BACK, "models.py", 0.2, linhas=(10, 20)),
        _trecho(BACK, "views.py", 0.4),
    ]
    juntos = juntar_trechos(trechos, k=8, repositorios=1)
    assert [(t.chunk.caminho, t.distancia) for t in juntos] == [
        ("models.py", 0.1), ("models.py", 0.2), ("views.py", 0.4)
    ]


def test_limita_cada_repositorio_a_metade_do_k_quando_ha_varios():
    trechos = [_trecho(BACK, f"b{i}.py", 0.1 + i / 100) for i in range(6)]
    trechos += [_trecho(FRONT, f"f{i}.py", 0.5 + i / 100) for i in range(6)]
    juntos = juntar_trechos(trechos, k=4, repositorios=2)
    assert [t.chunk.repositorio for t in juntos] == [BACK, BACK, FRONT, FRONT]


def test_com_um_repositorio_nao_ha_limite():
    trechos = [_trecho(BACK, f"b{i}.py", 0.1 + i / 100) for i in range(6)]
    assert len(juntar_trechos(trechos, k=4, repositorios=1)) == 4


def test_k_impar_arredonda_o_limite_para_cima():
    trechos = [_trecho(BACK, f"b{i}.py", 0.1 + i / 100) for i in range(6)]
    trechos += [_trecho(FRONT, "f.py", 0.9)]
    juntos = juntar_trechos(trechos, k=5, repositorios=2)
    assert [t.chunk.repositorio for t in juntos].count(BACK) == 3


def test_responder_busca_em_cada_collection_do_escopo():
    embedder, indice, catalogo = fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso()
    escopo = []
    for repo, texto in [(BACK, "login autentica usuario"), (FRONT, "tela de login do usuario")]:
        colecao = f"repo-{repo.nome}__falso-64__x"
        chunk = replace(fakes.chunk("a.py", texto), repositorio=repo)
        indice.substituir(colecao, [chunk], embedder.embeddar_documentos([texto]))
        escopo.append(RepositorioIndexado(repo, "sha", colecao, {}, datetime(2026, 10, 19, tzinfo=UTC)))
    gerador = fakes.GeradorFalso("ok [1]")
    caso = Responder(embedder, indice, gerador, catalogo, fakes.RelogioFalso(), fakes.PerfisFalso(), fakes.PseudonimizadorFalso())
    caso(USUARIO, "login do usuario", escopo)
    conteudo = gerador.chamadas[-1][1]
    assert "fabrica-ifc/back" in conteudo and "fabrica-ifc/front" in conteudo
