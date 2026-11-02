"""Admin › Modelos com AppTest: o mapa de modelos por papel no perfil versionado (SPEC-026)."""

from dataclasses import replace
from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from rag_fabrica import composicao
from rag_fabrica.dominio import MapaModelos, Papel
from rag_fabrica.dominio.resposta.agentes import PapelAgente
from tests import fakes
from tests.app.servicos import servicos_falsos

APP = str(Path(__file__).resolve().parents[2] / "src" / "rag_fabrica" / "app" / "main.py")
MODELOS = "app_pages/modelos.py"
CHAVE = "gsk_chaveQueNaoPodeAparecerNaTela"


def _perfis():
    mapa = MapaModelos.de({PapelAgente.COMPOSITOR: ["p1:forte", "local:reserva"], PapelAgente.ORQUESTRADOR: ["p1:leve"]})
    return fakes.PerfisFalso(replace(fakes.PARAMETROS, modelos=mapa))


def _provedores():
    gerador = fakes.GeradorFalso("ok")
    geradores = {i: gerador for i in ("p1:forte", "p1:leve", "local:reserva", "local:outro")}
    return fakes.ProvedoresFalsos(geradores, sem_chave={"p2": "P2_API_KEY"})


@pytest.fixture
def app(monkeypatch):
    def iniciar(papel=Papel.ADMIN):
        st.cache_resource.clear()
        perfis = _perfis()
        servicos = servicos_falsos(perfis=perfis, provedores=_provedores(), papel=papel)
        monkeypatch.setattr(composicao, "carregar_configuracao", lambda: None)
        monkeypatch.setattr(composicao, "montar_app", lambda _: servicos)
        at = AppTest.from_file(APP, default_timeout=10).run()
        return at.switch_page(MODELOS).run(), perfis

    return iniciar


def _campos(at):
    return [t for t in at.text_input if t.key and t.key.startswith("modelos-")]


def _campo(at, papel: PapelAgente):
    [campo] = [t for t in _campos(at) if t.key.endswith(f"-{papel.value}")]
    return campo


def _salvar(at):
    [botao] = [b for b in at.button if b.key and b.key.startswith("FormSubmitter:modelos-")]
    return botao


def test_mostra_os_provedores_sem_o_valor_da_chave(app):
    at, _ = app()
    assert not at.exception
    tabela = at.dataframe[0].value
    assert list(tabela["Provedor"]) == ["p1", "local", "p2"]
    assert list(tabela["Chave"]) == ["definida", "definida", "falta P2_API_KEY"]
    assert CHAVE not in str(at)


def test_mostra_o_mapa_da_versao_ativa_com_todos_os_papeis(app):
    at, _ = app()
    assert any("versão 1" in c.value for c in at.caption)
    assert _campo(at, PapelAgente.COMPOSITOR).value == "p1:forte, local:reserva"
    assert _campo(at, PapelAgente.ORQUESTRADOR).value == "p1:leve"
    assert _campo(at, PapelAgente.RESPOSTA).value == ""  # o modelo do perfil
    assert len(_campos(at)) == len(PapelAgente)
    assert _salvar(at).label == "Salvar como versão 2"


def test_troca_o_compositor_e_a_ordem_e_cria_a_versao_seguinte(app):
    at, perfis = app()
    _campo(at, PapelAgente.COMPOSITOR).set_value("local:outro, p1:forte")
    _salvar(at).click()
    at.run()
    assert not at.exception
    assert not at.error
    nova = perfis.ativo()
    assert nova.versao == 2
    assert nova.parametros.modelos.para(PapelAgente.COMPOSITOR) == ("local:outro", "p1:forte")
    assert nova.parametros.modelos.para(PapelAgente.ORQUESTRADOR) == ("p1:leve",)
    assert _salvar(at).label == "Salvar como versão 3"


def test_provedor_sem_chave_e_recusado_e_a_pagina_diz_a_variavel(app):
    at, perfis = app()
    _campo(at, PapelAgente.COMPOSITOR).set_value("p2:qualquer")
    _salvar(at).click()
    at.run()
    assert not at.exception
    assert "P2_API_KEY" in at.error[0].value
    assert len(perfis.versoes) == 1


def test_usuario_comum_nao_ve_a_pagina(app):
    """A página nem entra na navegação; quem recusa de fato é o núcleo (teste do `MapaDeModelos`)."""
    with pytest.raises(ValueError, match="Could not find a navigation page"):
        app(Papel.USUARIO)
