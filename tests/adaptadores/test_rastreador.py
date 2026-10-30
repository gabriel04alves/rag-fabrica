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


# Coleta incremental por `updatedAt` (SPEC-015, RF03).
def _com_marca(no, quando):
    return no | {"updatedAt": quando}


def _servidor_incremental(servidor, issues=(), prs_por_pagina=()):
    """Issues numa página só; PRs na ordem de `UPDATED_AT` decrescente, uma página por item."""

    def responder(corpo, _):
        if "pullRequests(" in corpo["query"]:
            indice = int(corpo["variables"]["cursor"] or 0)
            proxima = str(indice + 1) if indice + 1 < len(prs_por_pagina) else None
            return 200, {"data": {"repository": {"pullRequests": _pagina(list(prs_por_pagina[indice]), proxima)}}}
        return 200, {"data": {"repository": {"issues": _pagina(list(issues))}}}

    return servidor(responder)


def _bruto(tmp_path, issues, prs):
    arquivo = tmp_path / "fabrica-ifc" / "portal.discussoes.json"
    arquivo.parent.mkdir(parents=True)
    arquivo.write_text(json.dumps({"issues": issues, "pullRequests": prs}))
    return arquivo


def test_coleta_completa_grava_updated_at_e_a_segunda_vez_pede_so_o_que_mudou(servidor, tmp_path):
    velha = _com_marca(ISSUE, "2026-03-02T10:00:00Z")
    pr = _com_marca(PR, "2026-03-05T10:00:00Z")
    s = _servidor_incremental(servidor, issues=[velha], prs_por_pagina=[[pr]])
    rastreador = RastreadorGitHub(TOKEN, tmp_path, url=s.url)
    rastreador.discussoes(REPO)
    assert all("since" not in c["variables"] for _, c in s.pedidos)

    s.pedidos.clear()
    rastreador.discussoes(REPO)
    issues = [c for _, c in s.pedidos if "issues(" in c["query"]]
    assert issues[0]["variables"]["since"] == "2026-03-05T10:00:00Z"  # o maior updatedAt do bruto
    assert "filterBy: {since: $since}" in issues[0]["query"]
    prs = [c for _, c in s.pedidos if "pullRequests(" in c["query"]]
    assert "UPDATED_AT, direction: DESC" in prs[0]["query"]


def test_mescla_pelo_numero_e_para_na_pagina_mais_antiga_que_a_marca(servidor, tmp_path):
    issue_velha = _com_marca(ISSUE, "2026-03-02T10:00:00Z")
    pr_a = _com_marca(PR, "2026-03-05T10:00:00Z")
    pr_b = _com_marca(PR | {"number": 8, "title": "Antigo"}, "2026-03-01T10:00:00Z")
    _bruto(tmp_path, [issue_velha], [pr_a, pr_b])

    issue_editada = _com_marca(ISSUE | {"title": "Login trava (editada)"}, "2026-04-01T10:00:00Z")
    issue_nova = _com_marca(ISSUE | {"number": 13, "title": "Nova"}, "2026-04-02T10:00:00Z")
    pr_novo = _com_marca(PR | {"number": 9, "title": "PR novo"}, "2026-04-03T10:00:00Z")
    pr_editado = _com_marca(PR | {"title": "PR editado"}, "2026-04-01T10:00:00Z")
    # Três páginas: a segunda traz o PR editado e um mais velho que a marca; a terceira não deve ser pedida.
    s = _servidor_incremental(
        servidor,
        issues=[issue_editada, issue_nova],
        prs_por_pagina=[[pr_novo], [pr_editado, _com_marca(pr_b, "2026-03-01T10:00:00Z")], [pr_b]],
    )
    discussoes = RastreadorGitHub(TOKEN, tmp_path, url=s.url).discussoes(REPO)

    assert [(d.tipo, d.numero, d.titulo) for d in discussoes] == [
        (TipoFonte.ISSUE, 12, "Login trava (editada)"),
        (TipoFonte.ISSUE, 13, "Nova"),
        (TipoFonte.PR, 7, "PR editado"),
        (TipoFonte.PR, 8, "Antigo"),  # não veio de novo, ficou do bruto
        (TipoFonte.PR, 9, "PR novo"),
    ]
    paginas_de_pr = [c for _, c in s.pedidos if "pullRequests(" in c["query"]]
    assert len(paginas_de_pr) == 2  # parou na página com o PR mais velho que a marca
    salvo = json.loads((tmp_path / "fabrica-ifc" / "portal.discussoes.json").read_text())
    assert [n["number"] for n in salvo["issues"]] == [12, 13]
    assert [n["number"] for n in salvo["pullRequests"]] == [7, 8, 9]


def test_bruto_anterior_sem_updated_at_faz_a_coleta_completa_uma_vez(servidor, tmp_path):
    _bruto(tmp_path, [ISSUE], [PR])  # sem updatedAt
    s = _servidor_incremental(
        servidor, issues=[_com_marca(ISSUE, "2026-03-02T10:00:00Z")], prs_por_pagina=[[_com_marca(PR, "2026-03-05T10:00:00Z")]]
    )
    RastreadorGitHub(TOKEN, tmp_path, url=s.url).discussoes(REPO)
    assert all("since" not in c["variables"] for _, c in s.pedidos)
    assert all("CREATED_AT" in c["query"] for _, c in s.pedidos)
    bruto = json.loads((tmp_path / "fabrica-ifc" / "portal.discussoes.json").read_text())
    assert bruto["issues"][0]["updatedAt"] == "2026-03-02T10:00:00Z"


def test_bruto_ilegivel_faz_a_coleta_completa(servidor, tmp_path):
    arquivo = _bruto(tmp_path, [], [])
    arquivo.write_text("{não é json")
    s = _servidor_incremental(servidor, issues=[_com_marca(ISSUE, "2026-03-02T10:00:00Z")], prs_por_pagina=[[]])
    assert len(RastreadorGitHub(TOKEN, tmp_path, url=s.url).discussoes(REPO)) == 1


def test_sem_mudanca_no_remoto_o_bruto_fica_igual(servidor, tmp_path):
    issue = _com_marca(ISSUE, "2026-03-02T10:00:00Z")
    pr = _com_marca(PR, "2026-03-05T10:00:00Z")
    arquivo = _bruto(tmp_path, [issue], [pr])
    s = _servidor_incremental(servidor, issues=[], prs_por_pagina=[[pr]])
    discussoes = RastreadorGitHub(TOKEN, tmp_path, url=s.url).discussoes(REPO)
    assert len(discussoes) == 2
    assert json.loads(arquivo.read_text()) == {"issues": [issue], "pullRequests": [pr]}
