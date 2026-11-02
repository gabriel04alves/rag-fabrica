"""Entrada, consentimento e gestão de usuários no núcleo (RF11, RNF04)."""

from datetime import UTC, datetime

import pytest

from rag_fabrica.aplicacao.contas.usuarios import (
    Entrar,
    ListarUsuarios,
    RegistrarConsentimento,
    SalvarUsuario,
    SemearAdmins,
)
from rag_fabrica.dominio import (
    AcessoNegado,
    CadastroInvalido,
    Consentimento,
    ConsentimentoPendente,
    EmailNaoVerificado,
    NaoCadastrado,
    Papel,
    Usuario,
    UsuarioCadastrado,
    UsuarioInativo,
)
from rag_fabrica.dominio.contas.consentimento import VERSAO_TERMO
from tests import fakes

ANTES = datetime(2026, 10, 1, tzinfo=UTC)
ACEITO = Consentimento(VERSAO_TERMO, ANTES)
ADMIN = Usuario("ana@gmail.com", Papel.ADMIN)
COMUM = Usuario("bia@gmail.com", Papel.USUARIO)


def cadastrados(*extras: UsuarioCadastrado) -> fakes.UsuariosFalsos:
    return fakes.UsuariosFalsos(
        UsuarioCadastrado("ana@gmail.com", Papel.ADMIN, True, ANTES, ACEITO),
        UsuarioCadastrado("bia@gmail.com", Papel.USUARIO, True, ANTES, ACEITO),
        *extras,
    )


# Entrar


def test_entra_com_email_normalizado():
    entrou = Entrar(cadastrados())("  Bia@Gmail.com ", email_verificado=True)
    assert entrou.usuario() == COMUM


def test_email_nao_verificado_e_recusado():
    with pytest.raises(EmailNaoVerificado):
        Entrar(cadastrados())("bia@gmail.com", email_verificado=False)


def test_fora_da_tabela_e_recusado():
    with pytest.raises(NaoCadastrado):
        Entrar(cadastrados())("eva@gmail.com", email_verificado=True)


def test_inativo_e_recusado_mesmo_com_consentimento():
    usuarios = cadastrados(UsuarioCadastrado("caio@gmail.com", Papel.USUARIO, False, ANTES, ACEITO))
    with pytest.raises(UsuarioInativo):
        Entrar(usuarios)("caio@gmail.com", email_verificado=True)


def test_desativar_vale_na_proxima_entrada():
    usuarios = cadastrados()
    entrar = Entrar(usuarios)
    entrar("bia@gmail.com", email_verificado=True)
    usuarios.salvar("bia@gmail.com", Papel.USUARIO, False, ANTES)
    with pytest.raises(UsuarioInativo):
        entrar("bia@gmail.com", email_verificado=True)


@pytest.mark.parametrize("consentimento", [None, Consentimento(VERSAO_TERMO - 1, ANTES)])
def test_sem_consentimento_da_versao_atual_e_recusado(consentimento):
    usuarios = cadastrados(UsuarioCadastrado("caio@gmail.com", Papel.USUARIO, True, ANTES, consentimento))
    with pytest.raises(ConsentimentoPendente):
        Entrar(usuarios)("caio@gmail.com", email_verificado=True)


# Consentimento


def test_consentimento_libera_a_entrada():
    usuarios = cadastrados(UsuarioCadastrado("caio@gmail.com", Papel.USUARIO, True, ANTES))
    RegistrarConsentimento(usuarios, fakes.RelogioFalso())("Caio@gmail.com", True, VERSAO_TERMO)
    assert usuarios.obter("caio@gmail.com").consentimento == Consentimento(VERSAO_TERMO, fakes.RelogioFalso().agora())
    assert Entrar(usuarios)("caio@gmail.com", True).email == "caio@gmail.com"


def test_consentimento_de_quem_nao_pode_entrar_e_recusado():
    usuarios = cadastrados(UsuarioCadastrado("caio@gmail.com", Papel.USUARIO, False, ANTES))
    registrar = RegistrarConsentimento(usuarios, fakes.RelogioFalso())
    with pytest.raises(UsuarioInativo):
        registrar("caio@gmail.com", True, VERSAO_TERMO)
    with pytest.raises(NaoCadastrado):
        registrar("eva@gmail.com", True, VERSAO_TERMO)
    with pytest.raises(EmailNaoVerificado):
        registrar("caio@gmail.com", False, VERSAO_TERMO)


def test_consentimento_de_versao_antiga_e_recusado():
    usuarios = cadastrados(UsuarioCadastrado("caio@gmail.com", Papel.USUARIO, True, ANTES))
    with pytest.raises(ValueError):
        RegistrarConsentimento(usuarios, fakes.RelogioFalso())("caio@gmail.com", True, VERSAO_TERMO - 1)


# Gestão pelo admin


def test_listar_e_salvar_exigem_admin():
    usuarios = cadastrados()
    with pytest.raises(AcessoNegado):
        ListarUsuarios(usuarios)(COMUM)
    with pytest.raises(AcessoNegado):
        SalvarUsuario(usuarios, fakes.RelogioFalso())(COMUM, "eva@gmail.com", Papel.ADMIN, True)
    assert usuarios.obter("eva@gmail.com") is None


def test_admin_lista_e_adiciona_com_email_normalizado():
    usuarios = cadastrados()
    salvo = SalvarUsuario(usuarios, fakes.RelogioFalso())(ADMIN, " Eva@Gmail.com", Papel.USUARIO, True)
    assert salvo.email == "eva@gmail.com"
    assert [u.email for u in ListarUsuarios(usuarios)(ADMIN)] == ["ana@gmail.com", "bia@gmail.com", "eva@gmail.com"]


def test_email_invalido_e_recusado():
    with pytest.raises(CadastroInvalido):
        SalvarUsuario(cadastrados(), fakes.RelogioFalso())(ADMIN, "eva", Papel.USUARIO, True)


@pytest.mark.parametrize(("papel", "ativo"), [(Papel.USUARIO, True), (Papel.ADMIN, False)])
def test_admin_nao_rebaixa_nem_desativa_a_si_mesmo(papel, ativo):
    usuarios = cadastrados(UsuarioCadastrado("caio@gmail.com", Papel.ADMIN, True, ANTES, ACEITO))
    with pytest.raises(CadastroInvalido):
        SalvarUsuario(usuarios, fakes.RelogioFalso())(ADMIN, "ana@gmail.com", papel, ativo)
    assert usuarios.obter("ana@gmail.com").papel is Papel.ADMIN


def test_sistema_nunca_fica_sem_admin_ativo():
    # O admin local (modo sem login) não está na tabela como e-mail; rebaixar o
    # único admin cadastrado deixaria o sistema sem admin.
    local = Usuario("admin-local", Papel.ADMIN)
    with pytest.raises(CadastroInvalido):
        SalvarUsuario(cadastrados(), fakes.RelogioFalso())(local, "ana@gmail.com", Papel.USUARIO, True)


def test_admin_rebaixa_outro_admin_quando_sobra_um():
    usuarios = cadastrados(UsuarioCadastrado("caio@gmail.com", Papel.ADMIN, True, ANTES, ACEITO))
    SalvarUsuario(usuarios, fakes.RelogioFalso())(ADMIN, "caio@gmail.com", Papel.USUARIO, False)
    assert usuarios.obter("caio@gmail.com").papel is Papel.USUARIO


# Admins do .env


def test_semear_cria_e_reativa_admins_sem_rebaixar_ninguem():
    usuarios = cadastrados(UsuarioCadastrado("caio@gmail.com", Papel.USUARIO, False, ANTES, ACEITO))
    SemearAdmins(usuarios, fakes.RelogioFalso())([" Eva@Gmail.com", "caio@gmail.com"])
    assert usuarios.obter("eva@gmail.com").papel is Papel.ADMIN
    caio = usuarios.obter("caio@gmail.com")
    assert (caio.papel, caio.ativo, caio.consentimento) == (Papel.ADMIN, True, ACEITO)
    assert usuarios.obter("bia@gmail.com").papel is Papel.USUARIO
