"""Documentos em Admin › Documentos e Projetos, a página do documento e a fonte no chat (SPEC-016, SPEC-030)."""

from datetime import UTC, datetime
from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from rag_fabrica import composicao
from rag_fabrica.aplicacao.gestao.documentos import EnviarDocumento
from rag_fabrica.aplicacao.ingestao.indexacao_documentos import IndexarDocumento
from rag_fabrica.aplicacao.ingestao.ingerir import Ingerir
from rag_fabrica.dominio import (
    ClasseAtivo,
    Papel,
    Parte,
    StatusJob,
    TipoJob,
    Usuario,
)
from tests import fakes
from tests.app.servicos import servicos_falsos

APP = str(Path(__file__).resolve().parents[2] / "src" / "rag_fabrica" / "app" / "main.py")
PROJETOS = "app_pages/projetos.py"
DOCUMENTO = "app_pages/documento.py"
GESTAO = "app_pages/documentos.py"
ADMIN = Usuario(composicao.ID_LOCAL, Papel.ADMIN)
QUANDO = datetime(2026, 10, 21, tzinfo=UTC)


class Estado:
    def __init__(self):
        self.catalogo, self.fila = fakes.CatalogoFalso(), fakes.FilaFalsa()
        self.documentos, self.armazem = fakes.DocumentosFalsos(), fakes.ArmazemFalso()
        self.portal = self.catalogo.criar_projeto("Portal", QUANDO)
        self.news = self.catalogo.criar_projeto("News", QUANDO)
        enviar = EnviarDocumento(self.documentos, self.armazem, self.fila, self.catalogo, fakes.RelogioFalso())
        self.manual = enviar(ADMIN, self.portal.id, "Manual.md", b"# Deploy\nsegredo", ClasseAtivo.DOCUMENTACAO)
        self.ata = enviar(ADMIN, self.news.id, "Ata.md", b"# Ata", ClasseAtivo.REUNIOES)

    def servicos(self, papel=Papel.ADMIN):
        return servicos_falsos(
            catalogo=self.catalogo, fila=self.fila, documentos=self.documentos, armazem=self.armazem, papel=papel
        )


@pytest.fixture
def estado():
    return Estado()


@pytest.fixture
def app(monkeypatch):
    def iniciar(servicos, pagina=None, **parametros):
        st.cache_resource.clear()
        monkeypatch.setattr(composicao, "carregar_configuracao", lambda: None)
        monkeypatch.setattr(composicao, "montar_app", lambda _: servicos)
        at = AppTest.from_file(APP, default_timeout=10)
        for chave, valor in parametros.items():
            at.query_params[chave] = valor
        at.run()
        if pagina:
            at.switch_page(pagina).run()
        return at

    return iniciar


def _tabela(at, n=0):
    return at.dataframe[n].value


def test_envio_fica_em_documentos_e_oferece_a2_e_a4(app, estado):
    at = app(estado.servicos(), GESTAO)
    assert not at.exception
    assert at.expander[0].label == "Enviar documentos"
    assert at.selectbox(key="projeto-envio").options == ["News", "Portal"]
    controle = next(b for b in at.get("button_group") if b.key == "classe-envio")
    assert [o.content for o in controle.proto.options] == ["Documentação (A2)", "Atas e planos (A4)"]
    assert len(at.get("file_uploader")) == 2  # o envio e a versão nova
    assert list(_tabela(at)["Classe"]) == ["Atas e planos (A4)", "Documentação (A2)"]


def test_enviar_sem_arquivo_mostra_erro(app, estado):
    at = app(estado.servicos(), GESTAO)
    at.button(key="FormSubmitter:enviar-Enviar documentos").click().run()
    assert "Escolha ao menos um arquivo" in at.error[0].value
    assert at.text_area(key="descricao-envio").max_chars == 500
    assert at.get("file_uploader")[0].proto.multiple_files


def test_sem_documentos_o_envio_vem_aberto(app):
    catalogo = fakes.CatalogoFalso()
    catalogo.criar_projeto("Portal", QUANDO)
    at = app(servicos_falsos(catalogo=catalogo), GESTAO)
    assert not at.exception
    assert at.expander[0].label == "Enviar documentos" and at.expander[0].proto.expanded
    assert at.info[0].proto.title == "Sem documentos"


def test_sem_projetos_o_envio_leva_a_projetos(app):
    at = app(servicos_falsos(), GESTAO)
    assert not at.exception
    assert at.info[0].proto.title == "Sem projetos"
    assert at.page_link[0].proto.label == "Ir para Configurações › Projetos"
    assert len(at.get("file_uploader")) == 0


def _projeto(app, estado):
    at = app(estado.servicos(), PROJETOS)
    at.selectbox(key="projeto").set_value(estado.portal.id).run()
    return at


def test_projeto_mostra_os_documentos_vinculados(app, estado):
    at = _projeto(app, estado)
    assert not at.exception
    escolha = at.multiselect(key=f"documentos-{estado.portal.id}")
    assert escolha.value == [estado.manual.documento.id]
    assert list(at.dataframe[0].value["Documentos"]) == [1, 1]
    # O envio não fica mais no projeto.
    assert len(at.get("file_uploader")) == 0


def test_vincular_varios_documentos_ja_enviados(app, estado):
    terceiro = EnviarDocumento(
        estado.documentos, estado.armazem, estado.fila, estado.catalogo, fakes.RelogioFalso()
    )(ADMIN, estado.news.id, "Plano.md", b"# Plano", ClasseAtivo.REUNIOES)
    at = _projeto(app, estado)
    ids = [estado.manual.documento.id, estado.ata.documento.id, terceiro.documento.id]
    at.multiselect(key=f"documentos-{estado.portal.id}").set_value(ids).run()
    assert not at.exception
    assert [d.nome for d in estado.documentos.listar(estado.portal.id)] == ["Ata.md", "Manual.md", "Plano.md"]


def test_desvincular_documentos(app, estado):
    at = _projeto(app, estado)
    at.multiselect(key=f"documentos-{estado.portal.id}").set_value([]).run()
    assert estado.documentos.obter(estado.manual.documento.id).projetos == ()


def _gestao(app, estado, papel=Papel.ADMIN):
    at = app(estado.servicos(papel))
    at.switch_page(GESTAO).run()
    at.selectbox(key="documento").set_value(estado.manual.documento.id).run()
    return at


def test_gestao_lista_todos_os_documentos_com_os_projetos(app, estado):
    at = app(estado.servicos(), GESTAO)
    assert not at.exception
    tabela = _tabela(at)
    assert list(tabela["Documento"]) == ["Ata.md", "Manual.md"]
    assert list(tabela["Projetos"]) == ["News", "Portal"]
    assert list(tabela["Versão"]) == [1, 1]


def test_gestao_tentar_de_novo_depois_do_erro(app, estado):
    estado.fila.falhar(estado.manual.job.id, "PDF sem camada de texto", QUANDO)
    at = _gestao(app, estado)
    assert "PDF sem camada de texto" in list(_tabela(at)["Erro"])
    at.button(key=f"reindexar-{estado.manual.documento.id}").click().run()
    assert estado.fila.ultimos_por_documento()[estado.manual.documento.id].status is StatusJob.PENDENTE


def test_gestao_salva_a_descricao(app, estado):
    at = _gestao(app, estado)
    at.text_area(key=f"texto-descricao-{estado.manual.documento.id}").set_value("Manual do servidor de deploy")
    at.button(key=f"FormSubmitter:descricao-{estado.manual.documento.id}-Salvar descrição").click().run()
    assert not at.exception
    assert estado.documentos.obter(estado.manual.documento.id).descricao == "Manual do servidor de deploy"


def test_gestao_troca_os_projetos(app, estado):
    at = _gestao(app, estado)
    at.multiselect(key=f"projetos-{estado.manual.documento.id}").set_value([estado.news.id]).run()
    assert not [b for b in at.button if b.label == "Salvar projetos"]
    assert estado.documentos.obter(estado.manual.documento.id).projetos == (estado.news.id,)


def test_gestao_remove_com_confirmacao(app, estado):
    estado.fila.concluir(estado.manual.job.id, {}, QUANDO)
    at = _gestao(app, estado)
    botao = f"remover-{estado.manual.documento.id}"
    assert at.button(key=botao).disabled
    at.checkbox(key=f"confirmar-{estado.manual.documento.id}").check().run()
    at.button(key=botao).click().run()
    assert not at.exception
    ultimo = estado.fila.ultimos_por_documento()[estado.manual.documento.id]
    assert ultimo.tipo is TipoJob.REMOCAO_DOCUMENTO
    assert "removendo" in list(_tabela(at)["Situação"])


def test_gestao_nao_aparece_para_o_usuario_comum(app, estado):
    at = app(estado.servicos(Papel.USUARIO))
    with pytest.raises(ValueError):
        at.switch_page(GESTAO)


def _com_partes(estado):
    estado.armazem.guardar_partes(
        estado.manual.documento.hash,
        [Parte(1, "Abertura", titulo=""), Parte(2, "# Deploy\nsenha [segredo removido]", titulo="Deploy")],
    )


def test_pagina_do_documento_mostra_a_parte_citada_mascarada(app, estado):
    _com_partes(estado)
    at = app(estado.servicos(papel=Papel.USUARIO), DOCUMENTO, id=str(estado.manual.documento.id), parte="2")
    assert not at.exception
    assert at.title[0].value == "Manual.md"
    assert at.selectbox[0].value == 2
    assert "[segredo removido]" in at.text[0].value
    assert not at.get("download_button")


def test_pagina_do_documento_oferece_o_original_ao_admin(app, estado):
    _com_partes(estado)
    at = app(estado.servicos(), DOCUMENTO, id=str(estado.manual.documento.id), parte="1")
    assert not at.exception
    assert len(at.get("download_button")) == 1
    assert at.text[0].value == "Abertura"
    assert any("versão 1" in c.value for c in at.caption)


def test_pagina_do_documento_mostra_a_descricao(app, estado):
    _com_partes(estado)
    estado.documentos.atualizar_descricao(estado.manual.documento.id, "Manual do servidor")
    at = app(estado.servicos(), DOCUMENTO, id=str(estado.manual.documento.id), parte="1")
    assert [t.value for t in at.text] == ["Manual do servidor", "Abertura"]


def test_pagina_do_documento_com_link_invalido(app, estado):
    at = app(estado.servicos(), DOCUMENTO, id="x")
    assert "incompleto" in at.error[0].value
    at = app(estado.servicos(), DOCUMENTO, id="99")
    assert "não existe" in at.error[0].value


def test_chat_cita_o_documento_com_link_para_a_pagina(app):
    embedder, indice, catalogo = fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso()
    documentos, armazem = fakes.DocumentosFalsos(), fakes.ArmazemFalso()
    fila, relogio = fakes.FilaFalsa(), fakes.RelogioFalso()
    Ingerir(fakes.ColetorFalso({"a.py": "x = 1"}, sha="abc"), embedder, indice, catalogo, relogio, **fakes.sem_a3())(
        fakes.REPO
    )
    portal = catalogo.criar_projeto("Portal", QUANDO)
    catalogo.associar(portal.id, [fakes.REPO])
    envio = EnviarDocumento(documentos, armazem, fila, catalogo, relogio)(
        ADMIN, portal.id, "Plano.pdf", b"%PDF-Plano de deploy no servidor", ClasseAtivo.REUNIOES
    )
    IndexarDocumento(documentos, armazem, fakes.ExtratorFalso(), embedder, indice, relogio)(envio.documento.id)
    servicos = servicos_falsos(
        resposta="Deploy pelo plano [1].", embedder=embedder, indice=indice, catalogo=catalogo,
        fila=fila, documentos=documentos, armazem=armazem,
    )
    at = app(servicos)
    at.chat_input[0].set_value("Como é o plano de deploy no servidor?").run()
    assert not at.exception
    fontes = next(m.value for m in at.markdown if "documento?id=" in m.value)
    assert f"[documentos · Plano.pdf, p. 1](documento?id={envio.documento.id}&parte=1)" in fontes


def test_pagina_do_documento_sem_indice_avisa_o_que_falta(app, estado):
    at = app(estado.servicos(), DOCUMENTO, id=str(estado.manual.documento.id))
    assert not at.exception
    assert at.info[0].proto.title == "Ainda não indexado"
    assert len(at.selectbox) == 0


def test_documento_na_fila_diz_por_que_as_acoes_esperam(app, estado):
    at = _gestao(app, estado)
    assert any(c.value.startswith("Situação: na fila.") for c in at.caption)
    assert at.button(key=f"reindexar-{estado.manual.documento.id}").disabled



def test_gestao_mostra_o_envio_no_fuso_de_sao_paulo(app, estado, servidor_em_utc):
    """O servidor roda em UTC; a hora na tela é a de São Paulo (12 h UTC são 9 h)."""
    at = _gestao(app, estado)
    assert not at.exception
    assert "enviada em 18/10/2026 09:00" in " ".join(c.value for c in at.caption)
