"""Conversas e mensagens no SQLite (RF06) e os campos novos de `consultas`."""

import sqlite3
from datetime import UTC, datetime, timedelta

import pytest

from rag_fabrica import portas
from rag_fabrica.adaptadores.sqlite import CatalogoSqlite, ConversasSqlite
from rag_fabrica.dominio import (
    ClasseAtivo,
    Consulta,
    Fonte,
    Mensagem,
    OrigemAbstencao,
    PapelMensagem,
    Repositorio,
    Resposta,
    TipoFonte,
)

INSTANTE = datetime(2026, 10, 19, 12, 0, tzinfo=UTC)
BACK = Repositorio("fabrica-ifc", "portal-back")
FRONT = Repositorio("fabrica-ifc", "portal-front")


@pytest.fixture
def caminho(tmp_path):
    return tmp_path / "catalogo.db"


def test_cumpre_a_porta(caminho):
    assert isinstance(ConversasSqlite(caminho), portas.Conversas)


def test_criar_e_obter_guarda_o_escopo(caminho):
    conversas = ConversasSqlite(caminho)
    criada = conversas.criar("p-1", 3, "Portal", (BACK, FRONT), "Onde fica o login?", INSTANTE)
    assert conversas.obter(criada.id) == criada
    assert criada.repositorios == (BACK, FRONT)
    assert conversas.obter(criada.id + 1) is None


def test_listar_so_as_do_usuario_mais_recentes_primeiro(caminho):
    conversas = ConversasSqlite(caminho)
    antiga = conversas.criar("p-1", 3, "Portal", (BACK,), "a", INSTANTE)
    nova = conversas.criar("p-1", 3, "Portal", (BACK,), "b", INSTANTE + timedelta(minutes=1))
    conversas.criar("p-2", 3, "Portal", (BACK,), "c", INSTANTE)
    assert [c.id for c in conversas.listar("p-1")] == [nova.id, antiga.id]


def test_mensagens_voltam_em_ordem_com_a_resposta(caminho):
    conversas = ConversasSqlite(caminho)
    conversa = conversas.criar("p-1", 3, "Portal", (BACK,), "a", INSTANTE)
    fonte = Fonte(BACK, "app/models.py", "abc", 1, 9, ClasseAtivo.CODIGO, TipoFonte.CODIGO, ramo="dev")
    resposta = Resposta("Fica em models [1].", [fonte])
    abstencao = Resposta(
        "Não encontrei.", [], fontes_citadas=False, abstencao=True, origem_abstencao=OrigemAbstencao.MODELO
    )
    conversas.acrescentar(
        conversa.id,
        [
            Mensagem(PapelMensagem.USUARIO, "Onde fica?", INSTANTE),
            Mensagem(PapelMensagem.ASSISTENTE, resposta.texto, INSTANTE, resposta),
            Mensagem(PapelMensagem.USUARIO, "E o X?", INSTANTE),
            Mensagem(PapelMensagem.ASSISTENTE, abstencao.texto, INSTANTE, abstencao),
        ],
    )
    mensagens = conversas.mensagens(conversa.id)
    assert [m.papel for m in mensagens] == [PapelMensagem.USUARIO, PapelMensagem.ASSISTENTE] * 2
    assert mensagens[1].resposta == resposta
    assert mensagens[3].resposta == abstencao
    assert mensagens[0].resposta is None


def test_fonte_reaberta_mantem_a_data_e_a_antiga_volta_sem(caminho):
    conversas = ConversasSqlite(caminho)
    conversa = conversas.criar("p-1", 3, "Portal", (BACK,), "a", INSTANTE)
    fonte = Fonte(BACK, "pull/8", "abc", 1, 9, ClasseAtivo.RACIOCINIO, TipoFonte.PR, data="2024-05-15")
    resposta = Resposta("Veio no PR [1].", [fonte])
    conversas.acrescentar(conversa.id, [Mensagem(PapelMensagem.ASSISTENTE, resposta.texto, INSTANTE, resposta)])
    [reaberta] = conversas.mensagens(conversa.id)
    assert reaberta.resposta.fontes[0].rotulo() == "PR #8, 2024-05-15"

    # a mensagem gravada antes da SPEC-025 não tem a chave
    with sqlite3.connect(caminho) as banco:
        banco.execute("UPDATE mensagens SET resposta = replace(resposta, ', \"data\": \"2024-05-15\"', '')")
    [antiga] = conversas.mensagens(conversa.id)
    assert antiga.resposta.fontes[0].data == ""


def test_consulta_grava_abstencao_projeto_conversa_e_reescrita(caminho):
    CatalogoSqlite(caminho).registrar_consulta(
        Consulta(
            pergunta="e no frontend?",
            repositorios=[FRONT.nome_completo],
            trechos=[],
            modelo="gerador-x",
            latencia_ms=10,
            criada_em=INSTANTE,
            resposta=Resposta(
                "Não encontrei.", [], fontes_citadas=False, abstencao=True,
                origem_abstencao=OrigemAbstencao.LIMIAR,
            ),
            projeto_id=3,
            projeto="Portal",
            conversa_id=9,
            pergunta_reescrita="Onde fica o login no frontend do Portal?",
        )
    )
    with sqlite3.connect(caminho) as conexao:
        conexao.row_factory = sqlite3.Row
        linha = conexao.execute("SELECT * FROM consultas").fetchone()
    assert linha["abstencao"] == 1 and linha["origem_abstencao"] == "limiar"
    assert (linha["projeto_id"], linha["projeto"], linha["conversa_id"]) == (3, "Portal", 9)
    assert linha["pergunta_reescrita"] == "Onde fica o login no frontend do Portal?"
