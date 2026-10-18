"""Adaptador GraphQL do GitHub contra um servidor HTTP local, sem rede."""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from rag_fabrica.adaptadores.github import ErroGitHub, OrganizacaoGitHub
from rag_fabrica.dominio import Discussoes, MetadadosRepositorio, Repositorio

TOKEN = "ghp_tokenDeTesteQueNaoPodeVazar"
REPO = Repositorio("fabrica-ifc", "portal")


def _pagina(nos, proxima=None):
    return {"pageInfo": {"hasNextPage": proxima is not None, "endCursor": proxima}, "nodes": nos}


def _comentarios(n):
    return {"totalCount": n}


class Servidor:
    """Responde à GraphQL pelo nome da operação e registra os pedidos."""

    def __init__(self, respostas):
        self.respostas = respostas
        self.pedidos = []
        servidor = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                corpo = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                servidor.pedidos.append((dict(self.headers), corpo))
                status, resposta = servidor.respostas(corpo, self.headers)
                dados = json.dumps(resposta).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(dados)))
                self.end_headers()
                self.wfile.write(dados)

            def log_message(self, *args):
                pass

        self.http = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.http.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.http.server_port}/graphql"

    def fechar(self):
        self.http.shutdown()


@pytest.fixture
def servidor():
    criados = []

    def criar(respostas):
        s = Servidor(respostas)
        criados.append(s)
        return s

    yield criar
    for s in criados:
        s.fechar()


def test_lista_repositorios_com_paginacao(servidor):
    def respostas(corpo, _):
        cursor = corpo["variables"].get("cursor")
        if cursor is None:
            nos = [{"name": "portal", "visibility": "PRIVATE", "primaryLanguage": {"name": "Python"}}]
            return 200, {"data": {"organization": {"repositories": _pagina(nos, "c1")}}}
        nos = [{"name": "site", "visibility": "PUBLIC", "primaryLanguage": None}]
        return 200, {"data": {"organization": {"repositories": _pagina(nos)}}}

    s = servidor(respostas)
    repos = OrganizacaoGitHub(TOKEN, url=s.url).listar_repositorios("fabrica-ifc")
    assert repos == [
        MetadadosRepositorio(REPO, "privado", "Python"),
        MetadadosRepositorio(Repositorio("fabrica-ifc", "site"), "publico", None),
    ]
    cabecalhos, corpo = s.pedidos[0]
    assert cabecalhos["Authorization"] == f"bearer {TOKEN}"
    assert corpo["variables"]["org"] == "fabrica-ifc"


def test_conta_issues_e_prs_com_comentarios_de_revisao(servidor):
    def respostas(corpo, _):
        if "issues" in corpo["query"]:
            nos = [{"comments": _comentarios(n)} for n in (0, 2, 3, 8)]
            return 200, {"data": {"repository": {"issues": _pagina(nos)}}}
        nos = [
            # 1 comentário na conversa + 2 em threads de revisão = 3
            {"comments": _comentarios(1), "reviewThreads": {"nodes": [{"comments": _comentarios(1)}, {"comments": _comentarios(1)}]}},
            {"comments": _comentarios(2), "reviewThreads": {"nodes": []}},
            {"comments": _comentarios(0), "reviewThreads": {"nodes": [{"comments": _comentarios(5)}]}},
        ]
        return 200, {"data": {"repository": {"pullRequests": _pagina(nos)}}}

    s = servidor(respostas)
    assert OrganizacaoGitHub(TOKEN, url=s.url).contar_discussoes(REPO, 3) == Discussoes(issues=2, prs=2)


def test_erro_http_nao_expoe_o_token(servidor):
    # o servidor devolve o cabeçalho no corpo, como um proxy mal configurado faria
    s = servidor(lambda corpo, cabecalhos: (401, {"message": f"Bad credentials {cabecalhos['Authorization']}"}))
    with pytest.raises(ErroGitHub) as erro:
        OrganizacaoGitHub(TOKEN, url=s.url).listar_repositorios("fabrica-ifc")
    assert "401" in str(erro.value)
    assert TOKEN not in str(erro.value) and TOKEN not in repr(erro.value)


def test_erro_graphql_vira_mensagem_sem_token(servidor):
    def respostas(corpo, cabecalhos):
        return 200, {"data": None, "errors": [{"type": "NOT_FOUND", "message": f"Não achei com {TOKEN}"}]}

    s = servidor(respostas)
    with pytest.raises(ErroGitHub, match="NOT_FOUND") as erro:
        OrganizacaoGitHub(TOKEN, url=s.url).listar_repositorios("inexistente")
    assert TOKEN not in str(erro.value)


def test_sem_conexao_falha_com_mensagem():
    with pytest.raises(ErroGitHub, match="conexão"):
        OrganizacaoGitHub(TOKEN, url="http://127.0.0.1:9/graphql", timeout=1).listar_repositorios("x")


def test_token_nao_aparece_no_repr():
    assert TOKEN not in repr(OrganizacaoGitHub(TOKEN))
