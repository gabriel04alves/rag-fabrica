"""Entrada no app: login Google, recusas, consentimento e navegação por papel (RF11, RNF04)."""

from datetime import UTC, datetime
from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from rag_fabrica import composicao
from rag_fabrica.app import sessao
from rag_fabrica.app.components import PERFIL
from rag_fabrica.dominio import Consentimento, Papel, UsuarioCadastrado
from rag_fabrica.dominio.contas.consentimento import VERSAO_TERMO
from tests import fakes
from tests.app.servicos import servicos_falsos

APP = str(Path(__file__).resolve().parents[2] / "src" / "rag_fabrica" / "app" / "main.py")
ANTES = datetime(2026, 10, 1, tzinfo=UTC)
ACEITO = Consentimento(VERSAO_TERMO, ANTES)


def _cadastro(email, papel=Papel.USUARIO, ativo=True, consentimento=ACEITO):
    return UsuarioCadastrado(email, papel, ativo, ANTES, consentimento)


@pytest.fixture
def google(monkeypatch):
    """Sobe o app no modo Google, com a identidade que o teste disser."""

    def iniciar(identidade: sessao.Identidade | None, *cadastros: UsuarioCadastrado, configurado: bool = True):
        st.cache_resource.clear()
        usuarios = fakes.UsuariosFalsos(_cadastro("ana@gmail.com", Papel.ADMIN), *cadastros)
        servicos = servicos_falsos(usuarios=usuarios, modo_login=composicao.ModoLogin.GOOGLE)
        monkeypatch.setattr(composicao, "carregar_configuracao", lambda: None)
        monkeypatch.setattr(composicao, "montar_app", lambda _: servicos)
        monkeypatch.setattr(sessao, "login_configurado", lambda: configurado)
        monkeypatch.setattr(sessao, "identidade", lambda _casos: identidade)
        return AppTest.from_file(APP, default_timeout=10).run(), usuarios

    return iniciar


def _textos(at) -> str:
    return " ".join(
        str(e.value) for e in [*at.markdown, *at.error, *at.warning, *at.info, *at.title, *at.caption]
    )


def test_sem_login_so_ha_a_tela_de_entrada(google):
    at, _ = google(None)
    assert not at.exception
    assert [b.label for b in at.button] == ["Entrar com Google"]
    assert not at.chat_input
    with pytest.raises(ValueError):
        at.switch_page("app_pages/chat.py")


@pytest.mark.parametrize(
    ("identidade", "cadastros", "mensagem"),
    [
        (sessao.Identidade("eva@gmail.com", True, "Eva"), (), "não está liberado"),
        (sessao.Identidade("caio@gmail.com", True, "Caio"), (_cadastro("caio@gmail.com", ativo=False),), "desativada"),
        (sessao.Identidade("bia@gmail.com", False, "Bia"), (_cadastro("bia@gmail.com"),), "não confirmou"),
    ],
)
def test_quem_nao_pode_entrar_ve_o_motivo_e_nao_usa_o_chat(google, identidade, cadastros, mensagem):
    at, _ = google(identidade, *cadastros)
    assert not at.exception
    assert mensagem in _textos(at)
    assert identidade.email in _textos(at)
    assert [b.label for b in at.button] == ["Entrar com outra conta"]
    assert not at.chat_input


def test_primeiro_acesso_pede_o_consentimento_antes_do_chat(google):
    at, usuarios = google(sessao.Identidade("bia@gmail.com", True, "Bia"), _cadastro("bia@gmail.com", consentimento=None))
    assert not at.exception
    assert "pseudônimo" in _textos(at)
    assert not at.chat_input
    aceitar = next(b for b in at.button if b.label == "Aceitar e continuar")
    assert aceitar.disabled
    at.checkbox[0].check().run()
    next(b for b in at.button if b.label == "Aceitar e continuar").click().run()
    assert not at.exception
    assert usuarios.obter("bia@gmail.com").consentimento.versao == VERSAO_TERMO
    assert "pseudônimo" not in _textos(at)


def test_desativar_vale_na_proxima_interacao(google):
    at, usuarios = google(sessao.Identidade("bia@gmail.com", True, "Bia"), _cadastro("bia@gmail.com"))
    assert not at.exception and "desativada" not in _textos(at)
    usuarios.salvar("bia@gmail.com", Papel.USUARIO, False, ANTES)
    at.run()
    assert "desativada" in _textos(at)
    assert not at.chat_input


def test_usuario_comum_nao_ve_as_paginas_de_admin(google):
    at, _ = google(sessao.Identidade("bia@gmail.com", True, "Bia"), _cadastro("bia@gmail.com"))
    assert not at.exception
    with pytest.raises(ValueError):
        at.switch_page("app_pages/repositorios.py")


def test_admin_entra_pelo_email_e_ve_as_paginas_de_admin(google):
    at, _ = google(sessao.Identidade("Ana@Gmail.com", True, "Ana"))
    assert not at.exception
    at.switch_page("app_pages/repositorios.py").run()
    assert not at.exception


def test_google_sem_a_secao_auth_orienta_o_lancador(google):
    at, _ = google(None, configurado=False)
    assert "servidor.py" in _textos(at)
    assert not at.button


def test_modo_local_avisa_que_nao_ha_login(monkeypatch):
    st.cache_resource.clear()
    servicos = servicos_falsos()
    monkeypatch.setattr(composicao, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(composicao, "montar_app", lambda _: servicos)
    at = AppTest.from_file(APP, default_timeout=10).run()
    assert not at.exception
    # Uma legenda com selo, e não um aviso amarelo no topo de toda página (SPEC-030).
    assert "Sem login" in at.caption[0].value and not at.warning


def _menus(monkeypatch, servicos) -> list[dict]:
    st.cache_resource.clear()
    monkeypatch.setattr(composicao, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(composicao, "montar_app", lambda _: servicos)
    menus = []
    navegar = st.navigation

    def anotar(paginas, **opcoes):
        menus.append(paginas)
        return navegar(paginas, **opcoes)

    # O AppTest roda o script neste processo: a troca vale para o `st.navigation` do main.py.
    monkeypatch.setattr(st, "navigation", anotar)
    at = AppTest.from_file(APP, default_timeout=10).run()
    assert not at.exception
    return menus


def test_menu_admin_segue_o_caminho_do_admin(monkeypatch):
    menus = _menus(monkeypatch, servicos_falsos())
    assert [p.title for p in menus[-1]["Admin"]] == [
        "Repositórios", "Sincronização", "Projetos", "Documentos", "Usuários", "Modelos", "Resposta", "Painel"
    ]


ADMIN = ["Repositórios", "Sincronização", "Projetos", "Documentos", "Usuários", "Modelos", "Resposta", "Painel"]


def _links(at) -> list[str]:
    """Os links da navegação, sem o Perfil, que fica no expander da conta."""
    return [link.proto.label for link in at.sidebar.get("page_link") if link.proto.label != "Perfil"]


def _conta(at):
    """O expander da conta, o último da barra, e o rótulo dos itens dentro dele."""
    conta = at.sidebar.expander[-1]
    itens = [link.proto.label for link in conta.get("page_link")] + [b.label for b in conta.button]
    return conta, itens


def _abrir_perfil(at):
    assert "Perfil" in _conta(at)[1]
    return at.switch_page(PERFIL).run()


def test_navegacao_fica_na_barra_lateral_com_configuracoes_no_topo(google, monkeypatch):
    """Configurações em cima de "Nova conversa", e a conta no fim (SPEC-030, R9, R13, R15)."""
    opcoes = []
    navegar = st.navigation

    def anotar(paginas, **kwargs):
        opcoes.append(kwargs)
        return navegar(paginas, **kwargs)

    monkeypatch.setattr(st, "navigation", anotar)
    at, _ = google(sessao.Identidade("ana@gmail.com", True, "Ana"))
    assert not at.exception
    assert opcoes[-1]["position"] == "hidden"
    # No chat, as páginas de gestão ficam recolhidas numa linha, para a conta caber na tela (SPEC-050).
    secao, conta = at.sidebar.expander
    assert secao.label == "Configurações" and not secao.proto.expanded
    assert _links(at) == ADMIN
    # A conta segue o mesmo formato: um expander recolhido com o nome.
    assert (conta.label, conta.proto.expanded, _conta(at)[1]) == ("Ana", False, ["Perfil", "Sair"])
    assert at.sidebar.button[0].label == "Nova conversa"  # logo abaixo de Configurações
    # Um divisor entre Configurações e o chat, e outro antes da conta.
    assert len(at.sidebar.divider) == 2


def test_fora_do_chat_voltar_fica_no_topo(monkeypatch):
    """Quando a barra muda, a ordem acompanha: voltar, Configurações e a conta (SPEC-030, R15)."""
    _menus(monkeypatch, servicos_falsos())
    at = AppTest.from_file(APP, default_timeout=10).run()
    at.switch_page("app_pages/projetos.py").run()
    assert not at.exception
    assert at.title[0].value == "Projetos"
    assert _links(at) == ["Voltar ao chat", *ADMIN]
    assert at.sidebar.expander[0].proto.expanded  # fora do chat, a gestão é a navegação
    # Sem as conversas: um divisor depois de voltar e outro antes da conta.
    assert not at.sidebar.button and len(at.sidebar.divider) == 2
    _abrir_perfil(at)
    assert at.title[0].value == "Perfil"
    assert _links(at)[0] == "Voltar ao chat"


def test_perfil_do_usuario_comum_so_tem_voltar_e_a_conta(google):
    bia = _cadastro("bia@gmail.com")
    at, _ = google(sessao.Identidade("bia@gmail.com", True, "Bia"), bia)
    _abrir_perfil(at)
    assert not at.exception
    assert _links(at) == ["Voltar ao chat"]


def test_modo_local_nao_tem_sair(monkeypatch):
    _menus(monkeypatch, servicos_falsos())
    at = AppTest.from_file(APP, default_timeout=10).run()
    assert _conta(at)[1] == ["Perfil"]


def test_usuario_comum_nao_tem_as_configuracoes(google):
    bia = _cadastro("bia@gmail.com")
    at, _ = google(sessao.Identidade("bia@gmail.com", True, "Bia"), bia)
    assert not at.exception
    assert [e.label for e in at.sidebar.expander] == ["Bia"]
    assert not _links(at) and len(at.sidebar.divider) == 1


def test_login_apresenta_exemplo_ilustrativo_e_chama_provedor_nativo(google, monkeypatch):
    chamados = []
    monkeypatch.setattr(st, 'login', chamados.append)
    at, _ = google(None)
    html = ' '.join(e.proto.body for e in at.get('html'))
    assert 'Entenda o código.' in html
    assert 'Exemplo ilustrativo' in html
    assert 'Sem evidência' in html
    assert '<a ' not in html  # não inventa fonte clicável no exemplo fictício
    at.button[0].click().run()
    assert chamados == [sessao.PROVEDOR]
    assert not at.exception


def test_apresentacao_do_login_sai_ao_entrar_e_navegar(google, monkeypatch):
    at, _ = google(None)
    assert at.get('html')
    monkeypatch.setattr(sessao, 'identidade', lambda _: sessao.Identidade('ana@gmail.com', True, 'Ana'))
    at.run()
    assert not at.get('html')
    at.switch_page('app_pages/projetos.py').run()
    assert not at.exception and not at.get('html')
