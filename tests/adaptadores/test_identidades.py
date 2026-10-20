"""Logins do GitHub pelo SHA do commit: GraphQL por oid e camada bruta, sem e-mail."""

import json

import pytest

from rag_fabrica import portas
from rag_fabrica.adaptadores.github import ErroGitHub, IdentidadesGitHub
from rag_fabrica.dominio import Repositorio
from tests.adaptadores.test_github import TOKEN, servidor  # noqa: F401

REPO = Repositorio("fabrica-ifc", "portal")


def _respostas(logins):
    """Responde cada alias `cN: object(oid: "...")` com o login do mapa."""

    def responder(corpo, _):
        import re

        dados = {}
        for alias, oid in re.findall(r'(c\d+): object\(oid: "([0-9a-f]+)"\)', corpo["query"]):
            login = logins.get(oid)
            dados[alias] = {"author": {"user": {"login": login} if login else None}}
        return 200, {"data": {"repository": dados}}

    return responder


def test_cumpre_a_porta(tmp_path):
    assert isinstance(IdentidadesGitHub(TOKEN, tmp_path), portas.Identidades)


def test_login_de_cada_sha_com_nulo_para_quem_nao_tem_conta(servidor, tmp_path):
    s = servidor(_respostas({"aaa1": "ana"}))
    logins = IdentidadesGitHub(TOKEN, tmp_path, url=s.url).logins(REPO, ["aaa1", "bbb2"])
    assert logins == {"aaa1": "ana", "bbb2": None}


def test_lotes_de_50_por_consulta(servidor, tmp_path):
    shas = [f"{i:040x}" for i in range(120)]
    s = servidor(_respostas({}))
    IdentidadesGitHub(TOKEN, tmp_path, url=s.url).logins(REPO, shas)
    assert len(s.pedidos) == 3


def test_grava_o_bruto_sem_email_e_rele_sem_api(servidor, tmp_path):
    s = servidor(_respostas({"aaa1": "ana"}))
    identidades = IdentidadesGitHub(TOKEN, tmp_path, url=s.url)
    identidades.logins(REPO, ["aaa1"])
    pedidos = len(s.pedidos)
    bruto = json.loads((tmp_path / "fabrica-ifc" / "portal.autores.json").read_text())
    assert bruto == {"aaa1": "ana"}
    assert identidades.logins(REPO, ["aaa1"], atualizar=False) == {"aaa1": "ana"}
    assert len(s.pedidos) == pedidos


def test_sem_atualizar_sha_fora_do_bruto_fica_sem_login(tmp_path):
    assert IdentidadesGitHub("", tmp_path).logins(REPO, ["zzz"], atualizar=False) == {"zzz": None}


def test_sem_token_falha_antes_de_chamar(tmp_path):
    with pytest.raises(ErroGitHub, match="GITHUB_TOKEN"):
        IdentidadesGitHub("", tmp_path, url="http://127.0.0.1:9/graphql").logins(REPO, ["a"])


def test_sha_invalido_nao_entra_na_consulta(servidor, tmp_path):
    s = servidor(_respostas({}))
    with pytest.raises(ValueError):
        IdentidadesGitHub(TOKEN, tmp_path, url=s.url).logins(REPO, ['a") { x } #'])
