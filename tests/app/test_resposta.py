"""Admin › Resposta com AppTest: temperatura, top-k, limiar e política no perfil versionado (SPEC-017)."""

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
RESPOSTA = "app_pages/resposta.py"
CHAVE = "gsk_chaveQueNaoPodeAparecerNaTela"
MAPA = MapaModelos.de({PapelAgente.COMPOSITOR: ["p1:forte", "local:reserva"]})


def _perfis():
    return fakes.PerfisFalso(replace(fakes.PARAMETROS, modelos=MAPA))


def _provedores():
    gerador = fakes.GeradorFalso("ok")
    return fakes.ProvedoresFalsos({"p1:forte": gerador, "local:reserva": gerador}, sem_chave={"p2": "P2_API_KEY"})


@pytest.fixture
def app(monkeypatch):
    def iniciar(papel=Papel.ADMIN):
        st.cache_resource.clear()
        perfis = _perfis()
        servicos = servicos_falsos(perfis=perfis, provedores=_provedores(), papel=papel)
        monkeypatch.setattr(composicao, "carregar_configuracao", lambda: None)
        monkeypatch.setattr(composicao, "montar_app", lambda _: servicos)
        at = AppTest.from_file(APP, default_timeout=10).run()
        return at.switch_page(RESPOSTA).run(), perfis

    return iniciar


def _numero(at, campo: str):
    [widget] = [n for n in at.number_input if n.key and n.key.endswith(f"-{campo}")]
    return widget


def _politica(at):
    [widget] = [t for t in at.text_area if t.key and t.key.endswith("-politica")]
    return widget


def _salvar(at):
    [botao] = [b for b in at.button if b.key and b.key.startswith("FormSubmitter:resposta-")]
    return botao


def test_mostra_os_provedores_sem_o_valor_da_chave(app, monkeypatch):
    monkeypatch.setenv("P1_API_KEY", CHAVE)
    at, _ = app()
    assert not at.exception
    tabela = at.dataframe[0].value
    assert list(tabela["Provedor"]) == ["p1", "local", "p2"]
    assert list(tabela["Chave"]) == ["definida", "definida", "falta P2_API_KEY"]
    assert CHAVE not in str(at)


def test_mostra_os_valores_da_versao_ativa_e_o_modelo_so_para_leitura(app):
    at, _ = app()
    assert (_numero(at, "temperatura").value, _numero(at, "top_k").value) == (0.2, 8)
    assert _numero(at, "limiar").value == 2.0
    assert _politica(at).value == ""
    assert any("Versão 1" in c.value and fakes.PARAMETROS.modelo in c.value for c in at.caption)
    assert _salvar(at).label == "Salvar como versão 2"
    assert not [t for t in at.text_input if t.key and "modelo" in t.key]  # o modelo não se edita aqui


def test_campos_respeitam_as_faixas(app):
    at, _ = app()
    assert (_numero(at, "temperatura").min, _numero(at, "temperatura").max) == (0.0, 2.0)
    assert (_numero(at, "top_k").min, _numero(at, "top_k").max) == (1, 50)
    assert (_numero(at, "limiar").min, _numero(at, "limiar").max) == (0.0, 2.0)
    assert _politica(at).max_chars == 2000


def test_salva_os_quatro_campos_na_versao_seguinte_e_mantem_o_modelo_e_o_mapa(app):
    at, perfis = app()
    _numero(at, "temperatura").set_value(0.5)
    _numero(at, "top_k").set_value(5)
    _numero(at, "limiar").set_value(0.35)
    _politica(at).set_value("Não responda sobre preços.")
    _salvar(at).click()
    at.run()
    assert not at.exception and not at.error
    nova = perfis.ativo()
    assert nova.versao == 2
    assert (nova.parametros.temperatura, nova.parametros.top_k, nova.parametros.limiar) == (0.5, 5, 0.35)
    assert nova.parametros.politica == "Não responda sobre preços."
    assert nova.parametros.modelo == fakes.PARAMETROS.modelo and nova.parametros.modelos == MAPA
    assert perfis.obter(1).parametros.politica == ""
    assert _salvar(at).label == "Salvar como versão 3"  # os campos voltam com a versão gravada
    assert _numero(at, "top_k").value == 5


def test_salvar_sem_mudar_nada_e_recusado(app):
    at, perfis = app()
    _salvar(at).click()
    at.run()
    assert not at.exception
    assert "iguais" in at.error[0].value
    assert len(perfis.versoes) == 1


def test_politica_com_segredo_e_recusada_sem_repetir_o_valor(app):
    at, perfis = app()
    _politica(at).set_value(f"Use a chave {CHAVE} e o token ghp_abcdefghijklmnopqrstuvwxyz0123456789.")
    _salvar(at).click()
    at.run()
    assert not at.exception
    assert "segredo" in at.error[0].value
    # O campo guarda o que o admin digitou, para ele corrigir; o que a página escreve não repete o valor.
    mostrado = [e.value for e in at.error] + [m.value for m in at.markdown] + [c.value for c in at.caption]
    assert not any("ghp_abcdefghijklmnopqrstuvwxyz0123456789" in texto or CHAVE in texto for texto in mostrado)
    assert len(perfis.versoes) == 1


def test_usuario_comum_nao_ve_a_pagina(app):
    """A página nem entra na navegação; quem recusa de fato é o núcleo (testes dos casos de uso)."""
    with pytest.raises(ValueError, match="Could not find a navigation page"):
        app(Papel.USUARIO)
