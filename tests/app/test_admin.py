"""Páginas de admin com AppTest e serviços falsos."""

from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from rag_fabrica import composicao
from rag_fabrica.app.tabelas import resumo_do_erro, tabela_inventario, tabela_jobs
from rag_fabrica.dominio import (
    Atividade,
    Consentimento,
    LinhaInventario,
    Papel,
    Repositorio,
    TipoJob,
    Usuario,
    UsuarioCadastrado,
    Visibilidade,
)
from rag_fabrica.dominio.consentimento import VERSAO_TERMO
from tests import fakes
from tests.app.servicos import servicos_falsos

APP = str(Path(__file__).resolve().parents[2] / "src" / "rag_fabrica" / "app" / "main.py")
INVENTARIO = "app_pages/inventario.py"
PROJETOS = "app_pages/projetos.py"
FRONT = Repositorio("fabrica-ifc", "portal-front")
TOKEN = "ghp_tokenQueNaoPodeAparecerNaTela"


def _linha(repo, erro=None):
    return LinhaInventario(
        repositorio=repo, visibilidade="privado", linguagem="Python", arquivos=12, linhas_codigo=340,
        tem_readme=True, tem_docs=False, tem_adr=True, issues_discutidas=4, prs_discutidos=7,
        primeiro_commit=datetime(2024, 3, 1, tzinfo=UTC), ultimo_commit=datetime(2025, 9, 1, tzinfo=UTC),
        semestres={"2024.1": Atividade(10, 2)}, anos={"2024": Atividade(10, 2)},
        levantado_em=datetime(2026, 10, 18, tzinfo=UTC), erro=erro,
    )


@pytest.fixture
def estado():
    catalogo, fila = fakes.CatalogoFalso(), fakes.FilaFalsa()
    catalogo.salvar_inventario([_linha(fakes.REPO), _linha(FRONT, erro="repositório vazio")])
    return catalogo, fila


@pytest.fixture
def app(monkeypatch):
    def iniciar(servicos):
        st.cache_resource.clear()
        monkeypatch.setattr(composicao, "carregar_configuracao", lambda: None)
        monkeypatch.setattr(composicao, "montar_app", lambda _: servicos)
        return AppTest.from_file(APP, default_timeout=10).run()

    return iniciar


def test_inventario_lista_metricas_e_pede_atualizacao(app, estado):
    catalogo, fila = estado
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    at.switch_page(INVENTARIO).run()
    assert not at.exception
    tabela = at.dataframe[0].value
    assert list(tabela["Repositório"]) == ["fabrica-ifc/portal", "fabrica-ifc/portal-front"]
    assert tabela.iloc[0]["Linhas de código"] == 340

    at.button(key="atualizar").click().run()
    [job] = fila.listar(10)
    assert (job.tipo, job.parametros) == (TipoJob.INVENTARIO, {"org": "fabrica-ifc"})


def test_marcar_para_ingestao_grava_jobs(app, estado):
    catalogo, fila = estado
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    at.switch_page(INVENTARIO).run()
    at.multiselect(key="ingerir").set_value(["fabrica-ifc/portal"]).run()
    at.button(key="pedir_ingestao").click().run()
    assert not at.exception
    assert [(j.tipo, j.parametros) for j in fila.listar(10)] == [
        (TipoJob.INGESTAO, {"repositorio": "fabrica-ifc/portal"})
    ]


def test_ingestao_avisa_os_repositorios_pulados(app, estado):
    catalogo, fila = estado
    catalogo.pausar(fakes.REPO, True)
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    at.switch_page(INVENTARIO).run()
    at.multiselect(key="ingerir").set_value(["fabrica-ifc/portal"]).run()
    at.button(key="pedir_ingestao").click().run()
    assert fila.listar(10) == []
    assert "pausados ou já na fila" in at.toast[0].value


def test_csv_para_download(app, estado):
    catalogo, fila = estado
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    at.switch_page(INVENTARIO).run()
    assert not at.exception
    rotulos = [b.label for b in at.get("download_button")]
    assert "Baixar CSV" in rotulos and "Baixar CSV dos ramos" in rotulos


def test_painel_de_jobs_mostra_erro_sem_token(app, estado):
    catalogo, fila = estado
    job = fila.enfileirar(TipoJob.INVENTARIO, {"org": "fabrica-ifc"}, "admin-local", datetime(2026, 10, 18, tzinfo=UTC))
    fila.falhar(job.id, "GitHub respondeu 401 ao consultar repositories", datetime(2026, 10, 18, tzinfo=UTC))
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    at.switch_page(INVENTARIO).run()
    tela = " ".join(str(d.value.to_dict()) for d in at.dataframe)
    assert "GitHub respondeu 401" in tela and TOKEN not in tela


def test_inventario_vazio_orienta_o_worker(app):
    at = app(servicos_falsos())
    at.switch_page(INVENTARIO).run()
    assert not at.exception
    assert "rag-worker executar" in at.info[0].value


def test_criar_projeto_e_associar_repositorios(app, estado):
    catalogo, fila = estado
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    at.switch_page(PROJETOS).run()
    at.text_input[0].set_value("Portal")
    at.form_submit_button[0].click().run()
    assert not at.exception
    [projeto] = catalogo.listar_projetos()
    # O cartão já abre no projeto criado.
    assert at.subheader[0].value == "Portal"
    at.multiselect(key=f"repos-{projeto.id}").set_value(["fabrica-ifc/portal", "fabrica-ifc/portal-front"]).run()
    at.button(key=f"salvar-{projeto.id}").click().run()
    assert catalogo.listar_projetos()[0].repositorios == [fakes.REPO, FRONT]
    assert at.dataframe[0].value.iloc[0]["Repositórios"] == 2


def test_nome_repetido_mostra_erro(app, estado):
    catalogo, fila = estado
    catalogo.criar_projeto("Portal", datetime(2026, 10, 18, tzinfo=UTC))
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    at.switch_page(PROJETOS).run()
    at.text_input[0].set_value("Portal")
    at.form_submit_button[0].click().run()
    assert "Portal" in at.error[0].value


def _com_projetos(app, estado):
    catalogo, fila = estado
    instante = datetime(2026, 10, 18, tzinfo=UTC)
    portal = catalogo.criar_projeto("Portal", instante)
    catalogo.criar_projeto("Hackathon", instante)
    catalogo.associar(portal.id, [fakes.REPO])
    at = app(servicos_falsos(catalogo=catalogo, fila=fila))
    at.switch_page(PROJETOS).run()
    at.selectbox(key="projeto").set_value(portal.id).run()
    return at, catalogo, portal


def test_renomear_projeto(app, estado):
    at, catalogo, portal = _com_projetos(app, estado)
    at.text_input(key=f"nome-{portal.id}").set_value("Portal novo")
    at.button(key=f"renomear-{portal.id}").click().run()
    assert not at.exception
    assert [p.nome for p in catalogo.listar_projetos()] == ["Hackathon", "Portal novo"]
    assert "Portal novo" in [s.value for s in at.subheader]


@pytest.mark.parametrize(("nome", "mensagem"), [("Hackathon", "Hackathon"), ("  ", "nome")])
def test_renomear_com_nome_invalido_mostra_erro(app, estado, nome, mensagem):
    at, catalogo, portal = _com_projetos(app, estado)
    at.text_input(key=f"nome-{portal.id}").set_value(nome)
    at.button(key=f"renomear-{portal.id}").click().run()
    assert mensagem in at.error[0].value
    assert [p.nome for p in catalogo.listar_projetos()] == ["Hackathon", "Portal"]


def test_remover_projeto_pede_confirmacao(app, estado):
    at, catalogo, portal = _com_projetos(app, estado)
    assert at.button(key=f"remover-{portal.id}").disabled
    at.checkbox(key=f"confirmar-{portal.id}").check().run()
    assert not at.button(key=f"remover-{portal.id}").disabled
    at.button(key=f"remover-{portal.id}").click().run()
    assert not at.exception
    assert [p.nome for p in catalogo.listar_projetos()] == ["Hackathon"]
    assert [s.value for s in at.subheader] == ["Hackathon"]
    assert "Desfaz o projeto e os vínculos" in at.caption[-1].value


BOLSISTA, SAIU = "bolsista@ifc.edu.br", "saiu@ifc.edu.br"


def _contas():
    instante = datetime(2026, 10, 1, tzinfo=UTC)
    return fakes.UsuariosFalsos(
        UsuarioCadastrado(
            composicao.ID_LOCAL, Papel.ADMIN, True, instante, Consentimento(VERSAO_TERMO, instante)
        ),
        UsuarioCadastrado(BOLSISTA, Papel.USUARIO, True, instante),
        UsuarioCadastrado(SAIU, Papel.USUARIO, False, instante),
    )


def _acesso(app, estado):
    catalogo, fila = estado
    instante = datetime(2026, 10, 18, tzinfo=UTC)
    portal = catalogo.criar_projeto("Portal", instante)
    aberto = catalogo.criar_projeto("Aberto", instante)
    catalogo.associar(portal.id, [fakes.REPO, FRONT])
    catalogo.associar(aberto.id, [FRONT])
    at = app(servicos_falsos(catalogo=catalogo, fila=fila, usuarios=_contas()))
    at.switch_page(PROJETOS).run()
    at.selectbox(key="projeto").set_value(portal.id).run()
    return at, catalogo, portal


def _visibilidade(at, projeto):
    return next(b for b in at.get("button_group") if b.key == f"visibilidade-{projeto.id}")


def test_restringir_projeto_e_escolher_os_membros(app, estado):
    at, catalogo, portal = _acesso(app, estado)
    assert not at.exception
    membros = at.multiselect(key=f"membros-{portal.id}")
    # Só contas ativas sem papel de admin; o admin já vê tudo.
    assert membros.options == [BOLSISTA] and membros.disabled
    _visibilidade(at, portal).set_value(Visibilidade.RESTRITO).run()
    at.multiselect(key=f"membros-{portal.id}").set_value([BOLSISTA])
    at.button(key=f"acesso-{portal.id}").click().run()
    assert not at.exception
    lido = next(p for p in catalogo.listar_projetos() if p.id == portal.id)
    assert lido.visibilidade is Visibilidade.RESTRITO and lido.membros == {BOLSISTA}
    assert any("Restrito · 1 membro" in m.value for m in at.markdown)


def test_aviso_de_repositorio_restrito_em_projeto_aberto(app, estado):
    at, catalogo, portal = _acesso(app, estado)
    def avisos():
        return [w.value for w in at.warning if "projeto aberto" in w.value]

    assert avisos() == []
    catalogo.definir_acesso(portal.id, Visibilidade.RESTRITO, [SAIU])
    at.run()
    assert avisos() == ["Também em projeto aberto, à vista de todos: fabrica-ifc/portal-front."]
    # O membro desativado continua na lista enquanto for membro.
    assert SAIU in at.multiselect(key=f"membros-{portal.id}").options


def test_projetos_tem_tabela_seletor_e_cartao_de_um_so(app, estado):
    at, catalogo, portal = _com_projetos(app, estado)
    assert not at.exception
    tabela = at.dataframe[0].value
    assert list(tabela["Projeto"]) == ["Hackathon", "Portal"]
    assert list(tabela["Repositórios"]) == [0, 1]
    assert list(tabela["Acesso"]) == ["Aberto a todos", "Aberto a todos"]
    assert [s.value for s in at.subheader] == ["Portal"]
    rotulos = [b.label for b in at.button]
    assert "Salvar repositórios" in rotulos and "Salvar documentos" in rotulos


def test_projetos_vazio_aponta_o_formulario(app):
    at = app(servicos_falsos())
    at.switch_page(PROJETOS).run()
    assert not at.exception
    assert at.info[0].proto.title == "Sem projetos"
    assert at.text_input[0].label == "Nome do projeto novo"


def test_usuario_sem_papel_nao_ve_as_paginas_de_admin(app):
    at = app(servicos_falsos(papel=Papel.USUARIO))
    assert not at.exception
    with pytest.raises(ValueError):
        at.switch_page(INVENTARIO)


def test_tabelas_sao_texto_sem_dados_pessoais():
    linhas = tabela_inventario([_linha(fakes.REPO)])
    assert linhas[0]["Semestres (commits/contribuidores)"] == "2024.1: 10/2"
    assert linhas[0]["Anos (commits/contribuidores)"] == "2024: 10/2"
    assert linhas[0]["ADR"] is True
    jobs = tabela_jobs([fakes.FilaFalsa().enfileirar(TipoJob.INGESTAO, {"repositorio": "a/b"}, "admin-local", datetime(2026, 10, 18, tzinfo=UTC))])
    assert jobs[0]["Status"] == "na fila" and jobs[0]["Pedido"] == "a/b"
    assert jobs[0]["Tipo"] == "ingerir"


def test_rotulos_da_tela_tem_acento_e_erro_resumido():
    linha = tabela_inventario([_linha(fakes.REPO)], {"fabrica-ifc/portal"})[0]
    assert linha["No índice"] is True
    assert tabela_inventario([replace(_linha(fakes.REPO), visibilidade="publico")])[0]["Visibilidade"] == "público"
    longo = "falhou\n" + "Traceback (most recent call last):"
    assert resumo_do_erro(longo) == "falhou"
    assert resumo_do_erro("x" * 400).endswith("…") and len(resumo_do_erro("x" * 400)) == 160
