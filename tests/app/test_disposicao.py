"""Convenções que valem para todas as telas: rótulo em todo widget e largura por página (SPEC-030)."""

from datetime import UTC, datetime
from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from rag_fabrica import composicao
from rag_fabrica.aplicacao.documentos import EnviarDocumento
from rag_fabrica.aplicacao.ingerir import Ingerir
from rag_fabrica.app import sessao
from rag_fabrica.dominio import ClasseAtivo, Consentimento, Papel, Parte, Usuario, UsuarioCadastrado
from tests import fakes
from tests.app.servicos import servicos_falsos
from tests.app.test_admin import _linha

APP = str(Path(__file__).resolve().parents[2] / "src" / "rag_fabrica" / "app" / "main.py")
QUANDO = datetime(2026, 10, 21, tzinfo=UTC)
ADMIN = Usuario(composicao.ID_LOCAL, Papel.ADMIN)

# O tipo do elemento no AppTest; o `st.feedback` e a caixa do chat ficam de fora: o polegar
# traz o nome acessível do próprio Streamlit, e a caixa, o placeholder.
WIDGETS = (
    "button", "checkbox", "selectbox", "multiselect", "text_input", "text_area",
    "download_button", "file_uploader", "button_group", "page_link", "menu_button", "number_input",
)
LARGAS = {"app_pages/repositorios.py", "app_pages/documentos.py", "app_pages/painel.py"}
CENTRADAS = {
    "app_pages/chat.py", "app_pages/conta.py", "app_pages/projetos.py", "app_pages/usuarios.py", "app_pages/modelos.py",
    "app_pages/resposta.py",
}


def _servicos():
    """Um acervo pequeno com tudo que as telas mostram: inventário, índice, projeto e documento."""
    embedder, indice, catalogo = fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso()
    fila, documentos, armazem = fakes.FilaFalsa(), fakes.DocumentosFalsos(), fakes.ArmazemFalso()
    Ingerir(
        fakes.ColetorFalso({"src/login.py": "def login(): pass"}, sha="abc123"),
        embedder, indice, catalogo, fakes.RelogioFalso(), **fakes.sem_a3(),
    )(fakes.REPO)
    catalogo.salvar_inventario([_linha(fakes.REPO)])
    portal = catalogo.criar_projeto("Portal", QUANDO)
    catalogo.associar(portal.id, [fakes.REPO])
    envio = EnviarDocumento(documentos, armazem, fila, catalogo, fakes.RelogioFalso())(
        ADMIN, portal.id, "Manual.md", b"# Deploy", ClasseAtivo.DOCUMENTACAO
    )
    armazem.guardar_partes(envio.documento.hash, [Parte(1, "Abertura", titulo="")])
    servicos = servicos_falsos(
        resposta="O login está em `login` [1].", embedder=embedder, indice=indice, catalogo=catalogo,
        fila=fila, documentos=documentos, armazem=armazem,
    )
    return servicos, envio.documento.id


@pytest.fixture
def app(monkeypatch):
    def iniciar(servicos):
        st.cache_resource.clear()
        monkeypatch.setattr(composicao, "carregar_configuracao", lambda: None)
        monkeypatch.setattr(composicao, "montar_app", lambda _: servicos)
        return AppTest.from_file(APP, default_timeout=10)

    return iniciar


def _sem_rotulo(at) -> list[str]:
    faltam = []
    for tipo in WIDGETS:
        for widget in at.get(tipo):
            rotulo = getattr(widget, "label", None) or widget.proto.label
            if not str(rotulo).strip():
                faltam.append(f"{tipo} {getattr(widget, 'key', '')}")
    return faltam


# Os campos de entrada levam um ícone no rótulo que diz do que tratam (SPEC-030, R8). A busca
# das conversas já traz a lupa dentro do campo; o polegar do feedback é do próprio Streamlit.
CAMPOS = ("selectbox", "multiselect", "text_input", "text_area", "number_input", "checkbox", "toggle", "file_uploader", "button_group")
SEM_ICONE = {"busca-conversas"}


def _sem_icone(at) -> list[str]:
    faltam = []
    for tipo in CAMPOS:
        for widget in at.get(tipo):
            chave = getattr(widget, "key", None) or ""
            if chave in SEM_ICONE or chave.startswith("feedback-"):
                continue
            rotulo = str(getattr(widget, "label", None) or widget.proto.label)
            if not rotulo.startswith(":material/"):
                faltam.append(f"{tipo} {rotulo!r}")
    return faltam


def _percorrer(at, documento_id, conferir) -> dict:
    """Passa pelas telas do app e devolve o que `conferir` achou em cada uma."""
    telas = {"chat (nova)": conferir(at)}
    at.chat_input[0].set_value("Onde fica o login?").run()
    telas["chat (conversa)"] = conferir(at)
    for pagina in (
        "app_pages/conta.py", "app_pages/repositorios.py", "app_pages/projetos.py",
        "app_pages/documentos.py", "app_pages/usuarios.py", "app_pages/modelos.py", "app_pages/resposta.py", "app_pages/painel.py",
    ):
        at.switch_page(pagina).run()
        assert not at.exception, pagina
        telas[pagina] = conferir(at)
    at.query_params["id"] = str(documento_id)
    at.switch_page("app_pages/documento.py").run()
    assert not at.exception
    telas["documento"] = conferir(at)
    return {tela: faltam for tela, faltam in telas.items() if faltam}


def test_todo_campo_das_telas_tem_icone_no_rotulo(app):
    servicos, documento_id = _servicos()
    at = app(servicos).run()
    assert not at.exception
    assert _percorrer(at, documento_id, _sem_icone) == {}


def test_todo_widget_das_telas_do_app_tem_rotulo(app):
    servicos, documento_id = _servicos()
    at = app(servicos).run()
    assert not at.exception
    telas = {"chat (nova)": _sem_rotulo(at)}
    at.chat_input[0].set_value("Onde fica o login?").run()
    telas["chat (conversa)"] = _sem_rotulo(at)
    for pagina in (
        "app_pages/conta.py", "app_pages/repositorios.py", "app_pages/projetos.py",
        "app_pages/documentos.py", "app_pages/usuarios.py", "app_pages/modelos.py", "app_pages/resposta.py", "app_pages/painel.py",
    ):
        at.switch_page(pagina).run()
        assert not at.exception, pagina
        telas[pagina] = _sem_rotulo(at)
    at.query_params["id"] = str(documento_id)
    at.switch_page("app_pages/documento.py").run()
    assert not at.exception
    telas["documento"] = _sem_rotulo(at)
    assert {tela: faltam for tela, faltam in telas.items() if faltam} == {}


def _entrada(app, monkeypatch, identidade, cadastro):
    usuarios = fakes.UsuariosFalsos(cadastro)
    servicos = servicos_falsos(usuarios=usuarios, modo_login=composicao.ModoLogin.GOOGLE)
    monkeypatch.setattr(sessao, "login_configurado", lambda: True)
    monkeypatch.setattr(sessao, "identidade", lambda _casos: identidade)
    return app(servicos).run()


@pytest.mark.parametrize("tela", ["entrar", "sem acesso", "termo"])
def test_todo_widget_das_telas_de_entrada_tem_rotulo(app, monkeypatch, tela):
    ana = sessao.Identidade("ana@gmail.com", True)
    ativo = UsuarioCadastrado("ana@gmail.com", Papel.USUARIO, True, QUANDO)
    cenarios = {
        "entrar": (None, ativo),
        "sem acesso": (ana, UsuarioCadastrado("ana@gmail.com", Papel.USUARIO, False, QUANDO)),
        "termo": (ana, ativo),
    }
    at = _entrada(app, monkeypatch, *cenarios[tela])
    assert not at.exception
    assert at.button, tela  # a tela tem ao menos a sua ação
    assert _sem_rotulo(at) == []
    assert _sem_icone(at) == []


def test_largura_por_tipo_de_tela(app, monkeypatch):
    larguras = []
    original = st.set_page_config

    def anotar(*args, **opcoes):
        if "layout" in opcoes:
            larguras.append(opcoes["layout"])
        return original(*args, **opcoes)

    # O AppTest não guarda a configuração da página; a troca anota o último layout pedido.
    monkeypatch.setattr(st, "set_page_config", anotar)
    servicos, _ = _servicos()
    at = app(servicos).run()
    vistas = {}
    for pagina in sorted(LARGAS | CENTRADAS):
        at.switch_page(pagina).run()
        assert not at.exception, pagina
        vistas[pagina] = larguras[-1]
    assert {p for p, layout in vistas.items() if layout == "wide"} == LARGAS
    assert {p for p, layout in vistas.items() if layout == "centered"} == CENTRADAS


def _rotulo_vazio():
    import streamlit as st

    st.text_input("", key="sem")


def test_a_conferencia_pega_o_rotulo_vazio():
    at = AppTest.from_function(_rotulo_vazio).run()
    assert _sem_rotulo(at) == ["text_input sem"]


def test_desligar_depurador_restaura_largura_centrada(app, monkeypatch):
    larguras = []
    original = st.set_page_config
    def anotar(**opcoes):
        if 'layout' in opcoes:
            larguras.append(opcoes['layout'])
        return original(**opcoes)
    monkeypatch.setattr(st, 'set_page_config', anotar)
    servicos, _ = _servicos()
    at = app(servicos).run()
    at.toggle(key='modo-desenvolvedor').set_value(True).run()
    assert larguras[-1] == 'wide'
    at.toggle(key='modo-desenvolvedor').set_value(False).run()
    assert larguras[-1] == 'centered'
    assert not at.exception
