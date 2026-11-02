"""Usuários cadastrados, recusas de acesso e o termo de consentimento (RF11, RNF04)."""

from datetime import UTC, datetime

import pytest

from rag_fabrica.dominio import (
    AcessoNegado,
    ConsentimentoPendente,
    EmailNaoVerificado,
    NaoCadastrado,
    Papel,
    Usuario,
    UsuarioCadastrado,
    UsuarioInativo,
    email_valido,
    normalizar_email,
)
from rag_fabrica.dominio.contas.consentimento import TERMO, VERSAO_TERMO

AGORA = datetime(2026, 10, 20, 12, 0, tzinfo=UTC)


def test_email_normalizado_sem_espacos_e_minusculo():
    assert normalizar_email("  Ana.Silva@Gmail.COM ") == "ana.silva@gmail.com"


@pytest.mark.parametrize("email", ["ana@gmail.com", "a.b+c@ifc.edu.br"])
def test_email_valido(email):
    assert email_valido(email)


@pytest.mark.parametrize("email", ["", "ana", "ana@", "@gmail.com", "ana@gmail", "ana silva@gmail.com"])
def test_email_invalido(email):
    assert not email_valido(email)


def test_usuario_cadastrado_vira_usuario_com_o_email_como_id():
    cadastrado = UsuarioCadastrado("ana@gmail.com", Papel.ADMIN, True, AGORA)
    assert cadastrado.usuario() == Usuario("ana@gmail.com", Papel.ADMIN)
    assert cadastrado.consentimento is None


@pytest.mark.parametrize("recusa", [NaoCadastrado, UsuarioInativo, EmailNaoVerificado, ConsentimentoPendente])
def test_recusas_sao_acesso_negado(recusa):
    assert issubclass(recusa, AcessoNegado)


def test_termo_versionado():
    assert VERSAO_TERMO >= 1
    assert "pseudônimo" in TERMO


def test_termo_cita_as_avaliacoes_e_os_comentarios():
    # A SPEC-018 passou a gravar o voto e o comentário de cada resposta (RF17, RNF04).
    assert VERSAO_TERMO == 2
    assert "avaliações das respostas" in TERMO
    assert "comentários" in TERMO
