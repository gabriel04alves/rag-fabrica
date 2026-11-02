"""Admin › Usuários e Minha conta com AppTest (RF11, RNF04)."""

from datetime import UTC, datetime
from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from rag_fabrica import composicao
from rag_fabrica.app import sessao
from rag_fabrica.app.formatters import tabela_usuarios
from rag_fabrica.dominio import Consentimento, Papel, UsuarioCadastrado
from rag_fabrica.dominio.contas.consentimento import VERSAO_TERMO
from tests import fakes
from tests.app.servicos import servicos_falsos

APP = str(Path(__file__).resolve().parents[2] / "src" / "rag_fabrica" / "app" / "main.py")
USUARIOS = "app_pages/usuarios.py"
CONTA = "app_pages/conta.py"
ANTES = datetime(2026, 10, 1, tzinfo=UTC)
ACEITO = Consentimento(VERSAO_TERMO, ANTES)


@pytest.fixture
def entrar(monkeypatch):
    """Sobe o app no modo Google como a pessoa dada, já liberada e com consentimento."""

    def iniciar(email: str, papel: Papel, pagina: str):
        st.cache_resource.clear()
        usuarios = fakes.UsuariosFalsos(
            UsuarioCadastrado("ana@gmail.com", Papel.ADMIN, True, ANTES, ACEITO),
            UsuarioCadastrado("bia@gmail.com", Papel.USUARIO, True, ANTES, ACEITO),
            UsuarioCadastrado(email, papel, True, ANTES, ACEITO),
        )
        servicos = servicos_falsos(usuarios=usuarios, modo_login=composicao.ModoLogin.GOOGLE)
        monkeypatch.setattr(composicao, "carregar_configuracao", lambda: None)
        monkeypatch.setattr(composicao, "montar_app", lambda _: servicos)
        monkeypatch.setattr(sessao, "login_configurado", lambda: True)
        monkeypatch.setattr(sessao, "identidade", lambda _casos: sessao.Identidade(email, True, "Pessoa"))
        at = AppTest.from_file(APP, default_timeout=10).run()
        return at.switch_page(pagina).run(), usuarios

    return iniciar


def test_admin_ve_as_contas(entrar):
    at, _ = entrar("ana@gmail.com", Papel.ADMIN, USUARIOS)
    assert not at.exception
    tabela = at.dataframe[0].value
    assert list(tabela["E-mail"]) == ["ana@gmail.com", "bia@gmail.com"]


def test_admin_adiciona_conta(entrar):
    at, usuarios = entrar("ana@gmail.com", Papel.ADMIN, USUARIOS)
    # Adicionar fica num formulário próprio, separado da edição (SPEC-030, R10).
    at.text_input(key="usuario-email").input(" Caio@Gmail.com ")
    at.button(key="FormSubmitter:nova-conta-Adicionar conta").click().run()
    assert not at.exception
    assert "caio@gmail.com" in at.selectbox(key="usuario-conta").options
    caio = usuarios.obter("caio@gmail.com")
    assert (caio.papel, caio.ativo, caio.consentimento) == (Papel.USUARIO, True, None)


def test_admin_altera_conta_escolhida(entrar):
    at, usuarios = entrar("ana@gmail.com", Papel.ADMIN, USUARIOS)
    at.selectbox(key="usuario-conta").select("bia@gmail.com").run()
    assert "Nova conta" not in at.selectbox(key="usuario-conta").options
    at.toggle(key="usuario-ativo-bia@gmail.com").set_value(False).run()  # grava ao mudar
    assert not at.exception
    assert usuarios.obter("bia@gmail.com").ativo is False
    assert "Conta bia@gmail.com salva." in [t.value for t in at.toast]


def test_recusa_do_nucleo_aparece_na_tela(entrar):
    at, usuarios = entrar("ana@gmail.com", Papel.ADMIN, USUARIOS)
    at.selectbox(key="usuario-conta").select("ana@gmail.com").run()
    at.toggle(key="usuario-ativo-ana@gmail.com").set_value(False).run()
    assert not at.exception
    assert "própria conta" in at.error[0].value
    assert usuarios.obter("ana@gmail.com").ativo is True
    assert at.toggle(key="usuario-ativo-ana@gmail.com").value is True  # o campo volta ao gravado


def test_usuario_comum_nao_abre_a_pagina(entrar):
    with pytest.raises(ValueError):
        entrar("bia@gmail.com", Papel.USUARIO, USUARIOS)


def test_minha_conta_mostra_os_dados_e_o_termo(entrar):
    at, _ = entrar("bia@gmail.com", Papel.USUARIO, CONTA)
    assert not at.exception
    texto = " ".join(str(m.value) for m in at.markdown)
    assert "bia@gmail.com" in texto and "Usuário" in texto
    assert "pseudônimo" in texto
    assert at.title[0].value == "Perfil"
    # Sair fica no menu "Minha conta", não na página (SPEC-030, R9).
    assert not at.main.button


def test_tabela_de_usuarios_mostra_o_consentimento_pendente():
    [linha] = tabela_usuarios([UsuarioCadastrado("caio@gmail.com", Papel.USUARIO, False, ANTES)])
    assert linha == {
        "E-mail": "caio@gmail.com",
        "Papel": "Usuário",
        "Ativo": False,
        "Consentimento": "pendente",
        "Cadastrado em": ANTES,
    }
