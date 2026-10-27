"""Rastreador de issues e PRs: GraphQL, camada bruta em disco e releitura sem API."""

import json
from datetime import UTC, datetime

import pytest

from rag_fabrica.adaptadores.github import ErroGitHub, RastreadorGitHub
from rag_fabrica.dominio import Comentario, Discussao, Repositorio, TipoFonte
from tests.adaptadores.test_github import TOKEN, _pagina, servidor  # noqa: F401

REPO = Repositorio("fabrica-ifc", "portal")


def _lista(nos, total=None):
    return {"totalCount": len(nos) if total is None else total, "nodes": nos}


ISSUE = {
    "number": 12,
    "title": "Login trava",
    "body": "O login trava com dois workers.",
    "state": "CLOSED",
    "createdAt": "2026-03-01T10:00:00Z",
    "author": {"login": "ana"},
    "comments": _lista([
        {"body": "Era o SQLite.", "createdAt": "2026-03-02T10:00:00Z", "author": {"login": "beto"}},
    ]),
}

PR = {
    "number": 7,
    "title": "Troca o SQLite pelo Postgres",
    "body": "Fecha #12.",
    "state": "MERGED",
    "merged": True,
    "createdAt": "2026-03-03T10:00:00Z",
    "comments": _lista([{"body": "Aprovado na reunião.", "createdAt": "2026-03-05T10:00:00Z"}]),
    "reviews": _lista([
        {"body": "Faltou a migração.", "createdAt": "2026-03-04T10:00:00Z"},
        {"body": "", "createdAt": "2026-03-04T11:00:00Z"},  # aprovação sem texto
    ]),
    "reviewThreads": _lista([
        {"path": "src/banco.py", "comments": _lista([
            {"body": "Por que não usar pool?", "createdAt": "2026-03-03T12:00:00Z"},
        ])},
    ]),
}


def _respostas(issues=(ISSUE,), prs=(PR,)):
    def responder(corpo, _):
        if "pullRequests(" in corpo["query"]:
            return 200, {"data": {"repository": {"pullRequests": _pagina(list(prs))}}}
        return 200, {"data": {"repository": {"issues": _pagina(list(issues))}}}

    return responder


def _data(texto: str) -> datetime:
    return datetime.fromisoformat(texto).astimezone(UTC)


def test_coleta_issues_e_prs_com_comentarios_de_revisao(servidor, tmp_path):
    s = servidor(_respostas())
    discussoes = RastreadorGitHub(TOKEN, tmp_path, url=s.url).discussoes(REPO)

    assert discussoes == [
        Discussao(
            TipoFonte.ISSUE, 12, "Login trava", "O login trava com dois workers.", "closed",
            _data("2026-03-01T10:00:00Z"),
            [Comentario("Era o SQLite.", _data("2026-03-02T10:00:00Z"), autor="beto")],
            autor="ana",
        ),
        Discussao(
            TipoFonte.PR, 7, "Troca o SQLite pelo Postgres", "Fecha #12.", "merged",
            _data("2026-03-03T10:00:00Z"),
            # em ordem de data; a revisão sem texto fica de fora
            [
                Comentario("Por que não usar pool?", _data("2026-03-03T12:00:00Z"), "src/banco.py"),
                Comentario("Faltou a migração.", _data("2026-03-04T10:00:00Z")),
                Comentario("Aprovado na reunião.", _data("2026-03-05T10:00:00Z")),
            ],
        ),
    ]
    assert s.pedidos[0][0]["Authorization"] == f"bearer {TOKEN}"


def test_grava_o_json_bruto_e_relê_sem_chamar_a_api(servidor, tmp_path):
    s = servidor(_respostas())
    rastreador = RastreadorGitHub(TOKEN, tmp_path, url=s.url)
    primeira = rastreador.discussoes(REPO)
    pedidos = len(s.pedidos)

    bruto = json.loads((tmp_path / "fabrica-ifc" / "portal.discussoes.json").read_text())
    assert bruto["issues"][0]["title"] == "Login trava"
    assert bruto["pullRequests"][0]["reviewThreads"]["nodes"][0]["path"] == "src/banco.py"

    assert rastreador.discussoes(REPO, atualizar=False) == primeira
    assert len(s.pedidos) == pedidos  # ADR-0009: reprocessar não gasta API


def test_sem_atualizar_exige_a_camada_bruta(tmp_path):
    with pytest.raises(ErroGitHub, match="camada bruta"):
        RastreadorGitHub(TOKEN, tmp_path, url="http://127.0.0.1:9/graphql").discussoes(REPO, atualizar=False)


def test_marca_discussao_truncada(servidor, tmp_path):
    truncada = ISSUE | {"comments": _lista(ISSUE["comments"]["nodes"], total=150)}
    s = servidor(_respostas(issues=[truncada], prs=[]))
    [issue] = RastreadorGitHub(TOKEN, tmp_path, url=s.url).discussoes(REPO)
    assert issue.completa is False


def test_erro_nao_expoe_o_token(servidor, tmp_path):
    s = servidor(lambda corpo, cabecalhos: (401, {"message": cabecalhos["Authorization"]}))
    with pytest.raises(ErroGitHub) as erro:
        RastreadorGitHub(TOKEN, tmp_path, url=s.url).discussoes(REPO)
    assert TOKEN not in str(erro.value)
    assert TOKEN not in repr(RastreadorGitHub(TOKEN, tmp_path))


def test_sem_token_falha_antes_de_chamar_a_api(tmp_path):
    with pytest.raises(ErroGitHub, match="GITHUB_TOKEN"):
        RastreadorGitHub("", tmp_path, url="http://127.0.0.1:9/graphql").discussoes(REPO)


def test_sem_token_ainda_rele_a_camada_bruta(servidor, tmp_path):
    s = servidor(_respostas())
    RastreadorGitHub(TOKEN, tmp_path, url=s.url).discussoes(REPO)
    assert len(RastreadorGitHub("", tmp_path).discussoes(REPO, atualizar=False)) == 2



def test_autor_vem_pelo_login_e_conta_apagada_fica_nula(servidor, tmp_path):
    sem_autor = PR | {"author": None}
    s = servidor(_respostas(prs=[sem_autor]))
    issue, pr = RastreadorGitHub(TOKEN, tmp_path, url=s.url).discussoes(REPO)
    assert issue.autor == "ana" and issue.comentarios[0].autor == "beto"
    assert pr.autor is None
    assert "author { login }" in s.pedidos[0][1]["query"]


def test_bruto_antigo_sem_autor_continua_legivel(tmp_path):
    antigo = {k: v for k, v in ISSUE.items() if k != "author"}
    antigo["comments"] = _lista([{"body": "x", "createdAt": "2026-03-02T10:00:00Z"}])
    arquivo = tmp_path / "fabrica-ifc" / "portal.discussoes.json"
    arquivo.parent.mkdir(parents=True)
    arquivo.write_text(json.dumps({"issues": [antigo], "pullRequests": []}))
    [issue] = RastreadorGitHub("", tmp_path).discussoes(REPO, atualizar=False)
    assert issue.autor is None and issue.comentarios[0].autor is None


def test_le_as_datas_de_fechamento_e_de_integracao(servidor, tmp_path):
    issue = ISSUE | {"closedAt": "2026-03-04T09:00:00Z"}
    pr = PR | {"closedAt": "2026-03-06T10:00:00Z", "mergedAt": "2026-03-06T10:00:00Z"}
    aberta = ISSUE | {"number": 13, "state": "OPEN", "closedAt": None}
    s = servidor(_respostas(issues=(issue, aberta), prs=(pr,)))
    fechada, ainda_aberta, integrado = RastreadorGitHub(TOKEN, tmp_path, url=s.url).discussoes(REPO)

    assert fechada.fechada_em == _data("2026-03-04T09:00:00Z") and fechada.integrada_em is None
    assert ainda_aberta.fechada_em is None
    assert integrado.integrada_em == _data("2026-03-06T10:00:00Z")
    assert integrado.fechada_em == _data("2026-03-06T10:00:00Z")
    consultas = [corpo["query"] for _, corpo in s.pedidos]
    assert all("closedAt" in q for q in consultas)
    assert any("mergedAt" in q for q in consultas)


def test_bruto_antigo_sem_datas_de_fechamento_continua_legivel(tmp_path):
    arquivo = tmp_path / "fabrica-ifc" / "portal.discussoes.json"
    arquivo.parent.mkdir(parents=True)
    arquivo.write_text(json.dumps({"issues": [ISSUE], "pullRequests": [PR]}))
    issue, pr = RastreadorGitHub("", tmp_path).discussoes(REPO, atualizar=False)
    assert issue.fechada_em is None and pr.integrada_em is None and pr.fechada_em is None


def test_pr_traz_o_ramo_de_origem_e_o_de_destino(servidor, tmp_path):
    """SPEC-043: o PR guarda os ramos, para o filtro do ramo nomeado; a issue não tem ramo."""
    pr = PR | {"headRefName": "feature/postgres", "baseRefName": "dev"}
    s = servidor(_respostas(prs=(pr,)))
    issue, integrado = RastreadorGitHub(TOKEN, tmp_path, url=s.url).discussoes(REPO)
    assert integrado.ramos == ("feature/postgres", "dev")
    assert issue.ramos == ()
    assert any("headRefName baseRefName" in corpo["query"] for _, corpo in s.pedidos)


def test_bruto_antigo_sem_ramo_do_pr_continua_legivel(tmp_path):
    arquivo = tmp_path / "fabrica-ifc" / "portal.discussoes.json"
    arquivo.parent.mkdir(parents=True)
    arquivo.write_text(json.dumps({"issues": [], "pullRequests": [PR]}))
    [pr] = RastreadorGitHub("", tmp_path).discussoes(REPO, atualizar=False)
    assert pr.ramos == ()
