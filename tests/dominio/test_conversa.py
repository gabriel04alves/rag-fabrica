from datetime import UTC, datetime

import pytest

from rag_fabrica.dominio import (
    ClasseAtivo,
    Conversa,
    Fonte,
    Mensagem,
    PapelMensagem,
    Repositorio,
    Resposta,
    TipoFonte,
)

REPO = Repositorio("fabrica-ifc", "portal")
QUANDO = datetime(2026, 10, 19, tzinfo=UTC)


def test_conversa_exige_ao_menos_um_repositorio():
    with pytest.raises(ValueError):
        Conversa(1, "p-1", 7, "Portal", (), "título", QUANDO)


def test_conversa_guarda_escopo_imutavel():
    conversa = Conversa(1, "p-1", 7, "Portal", (REPO,), "Onde fica o login?", QUANDO)
    assert conversa.repositorios == (REPO,)
    with pytest.raises(AttributeError):
        conversa.projeto_id = 8  # type: ignore[misc]


def test_titulo_da_conversa_e_o_inicio_da_pergunta():
    assert Conversa.titulo_para("  Onde fica   o login?  ") == "Onde fica o login?"
    assert len(Conversa.titulo_para("x" * 200)) <= 60


def test_mensagem_do_assistente_leva_a_resposta():
    resposta = Resposta("Não encontrei.", [], fontes_citadas=False, abstencao=True)
    mensagem = Mensagem(PapelMensagem.ASSISTENTE, resposta.texto, QUANDO, resposta)
    assert mensagem.resposta.abstencao
    assert PapelMensagem.USUARIO.value == "user"


def _fonte(ramo: str = "") -> Fonte:
    return Fonte(REPO, "app/models.py", "abc", 1, 9, ClasseAtivo.CODIGO, TipoFonte.CODIGO, ramo=ramo)


def test_rotulo_mostra_o_ramo_quando_nao_e_o_padrao():
    assert _fonte().rotulo() == "app/models.py, L1–L9"
    assert _fonte("feat/login").rotulo() == "app/models.py, L1–L9 (ramo feat/login)"


def test_ramo_nao_muda_o_permalink():
    assert _fonte("feat/login").permalink() == _fonte().permalink()
