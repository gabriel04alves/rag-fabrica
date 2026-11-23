"""Recall@k, MRR e tamanho efetivo com saídas falsas, uma regra por teste (SPEC-057)."""

import json

import pytest

from rag_fabrica.dominio import TipoFonte
from rag_fabrica.dominio.avaliacao import (
    TOTAL,
    Configuracao,
    Saida,
    SituacaoSaida,
    TrechoGuardado,
    ler_golden,
    metricas_de_recuperacao,
    recuperacao,
)

R = "o/back"


def trecho(caminho, tipo=TipoFonte.CODIGO, repo=R, ramo="main", **campos):
    return TrechoGuardado(repo, caminho, tipo, "codigo", 1, 2, "texto", 0.1, ramo=ramo, **campos)


def pergunta(*ativos, categoria="A1", **campos):
    base = {
        "id": "p", "projeto": "P", "repositorios": [R], "categoria": categoria, "pergunta": "?",
        "resposta_referencia": "r", "ativos_referencia": [{"repositorio": R, **a} for a in ativos],
    }
    return ler_golden([json.dumps(base | campos)])[0]


def saida(trechos=(), contexto=(), configuracao=Configuracao.AGENTICO, situacao=SituacaoSaida.OK):
    return Saida("p", configuracao, 1, situacao, "t", (R,), "P", trechos=tuple(trechos), contexto=tuple(contexto))


def test_qualquer_versao_ou_ramo_do_caminho_acerta():
    p = pergunta({"tipo": "arquivo", "caminho": "src/a.py", "linhas": [1, 9]})
    r = recuperacao(p, saida([trecho("src/b.py"), trecho("src/a.py", ramo="dev")]))
    assert r.recall == 1 and r.rr == 0.5 and r.tamanho == 2


def test_chunks_do_mesmo_arquivo_sao_um_ativo_na_posicao():
    p = pergunta({"tipo": "arquivo", "caminho": "src/a.py"})
    r = recuperacao(p, saida([trecho("src/b.py"), trecho("src/b.py", ramo="dev"), trecho("src/a.py")]))
    assert r.rr == 0.5 and r.tamanho == 2


def test_issue_pr_e_commit_por_prefixo():
    p = pergunta({"tipo": "issue", "numero": 7}, {"tipo": "pr", "numero": 9}, {"tipo": "commit", "sha": "0e192b6"},
                 categoria="A3")
    trechos = [trecho("issues/7", TipoFonte.ISSUE), trecho("pull/8", TipoFonte.PR),
               trecho("commit/0e192b6aa", TipoFonte.COMMIT)]
    r = recuperacao(p, saida(trechos))
    assert (r.acertos, r.referencias, r.rr) == (2, 3, 1.0)


def test_linha_do_tempo_conta_pela_presenca_no_contexto_e_fica_fora_do_mrr():
    p = pergunta({"tipo": "linha-do-tempo", "inicio": "2024-05", "fim": "2024-06"}, categoria="A3")
    contexto = [trecho("linha-do-tempo/2024-01/2024-05", TipoFonte.LINHA_DO_TEMPO)]
    r = recuperacao(p, saida([trecho("src/x.py")], contexto))
    assert r.recall == 1 and r.rr is None and r.tamanho == 1
    fora = [trecho("linha-do-tempo/2023-01/2023-12", TipoFonte.LINHA_DO_TEMPO)]
    assert recuperacao(p, saida([], fora)).recall == 0


def test_autoria_do_repositorio_ou_do_diretorio():
    repo = pergunta({"tipo": "autoria"}, categoria="A5")
    diretorio = pergunta({"tipo": "autoria", "diretorio": "src/core"}, categoria="A5")
    da_raiz = [trecho("autoria", TipoFonte.AUTORIA)]
    do_sub = [trecho("autoria/src/core/user", TipoFonte.AUTORIA)]
    assert recuperacao(repo, saida(do_sub)).recall == 1
    assert recuperacao(diretorio, saida(do_sub)).recall == 1
    assert recuperacao(diretorio, saida(da_raiz)).recall == 0
    assert recuperacao(diretorio, saida([trecho("autoria/src/corenovo", TipoFonte.AUTORIA)])).recall == 0


def test_outro_repositorio_nao_acerta():
    p = pergunta({"tipo": "arquivo", "caminho": "src/a.py"})
    r = recuperacao(p, saida([trecho("src/a.py", repo="o/front")]))
    assert r.recall == 0 and r.rr == 0.0


def test_fora_da_recuperacao():
    p = pergunta({"tipo": "arquivo", "caminho": "a"})
    assert recuperacao(p, saida(configuracao=Configuracao.BASE)) is None
    assert recuperacao(p, saida(situacao=SituacaoSaida.ERRO)) is None
    com_esperado = pergunta({"tipo": "issue", "numero": 1}, categoria="A3", ramo="x", esperado="fora_do_indice")
    assert recuperacao(com_esperado, saida()) is None
    abstencao = ler_golden([json.dumps({"id": "a", "projeto": "P", "repositorios": [R], "categoria": "abstencao",
                                        "pergunta": "?", "resposta_referencia": "", "ativos_referencia": []})])[0]
    assert recuperacao(abstencao, saida()) is None


def test_medias_por_configuracao_e_categoria():
    a1 = pergunta({"tipo": "arquivo", "caminho": "a"})
    a3 = pergunta({"tipo": "issue", "numero": 7}, categoria="A3", id="q")
    saidas = {
        ("p", Configuracao.AGENTICO): saida([trecho("a")]),
        ("q", Configuracao.AGENTICO): saida([trecho("x"), trecho("issues/7", TipoFonte.ISSUE)]),
        ("q", Configuracao.SEM_A3): saida([trecho("x")], configuracao=Configuracao.SEM_A3),
        ("p", Configuracao.BASE): saida(configuracao=Configuracao.BASE),
    }
    m = metricas_de_recuperacao([a1, a3], saidas)
    assert m["recall"]["agentico"][TOTAL].valor == 1 and m["recall"]["agentico"][TOTAL].n == 2
    assert m["mrr"]["agentico"]["A3"].valor == 0.5 and m["mrr"]["agentico"]["A1"].valor == 1
    assert m["recall"]["sem-a3"]["A3"].valor == 0 and "base" not in m["recall"]
    assert m["tamanho"]["agentico"][TOTAL].valor == pytest.approx(1.5)
