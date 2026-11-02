"""Entrada, consentimento e gestão de usuários (RF11, RNF04, ADR-0002).

A interface pergunta ao núcleo, a cada interação, se a pessoa pode entrar: assim
desativar uma conta vale na próxima ação dela, sem esperar o cookie do login
expirar. O admin edita a tabela `usuarios`, e o núcleo não deixa o sistema
sem admin ativo.
"""

from collections.abc import Iterable

from rag_fabrica.aplicacao.acesso import exigir_admin
from rag_fabrica.dominio import (
    CadastroInvalido,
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
from rag_fabrica.dominio.contas.consentimento import VERSAO_TERMO
from rag_fabrica.portas import Relogio, Usuarios


def _liberado(usuarios: Usuarios, email: str, email_verificado: bool) -> UsuarioCadastrado:
    """O cadastro de quem pode entrar, sem olhar o consentimento."""
    if not email_verificado:
        raise EmailNaoVerificado("O Google não confirmou este e-mail")
    cadastro = usuarios.obter(normalizar_email(email))
    if cadastro is None:
        raise NaoCadastrado("Este e-mail não está liberado")
    if not cadastro.ativo:
        raise UsuarioInativo("Esta conta está desativada")
    return cadastro


class Entrar:
    """O cadastro de quem entrou, ou a recusa que diz o porquê."""

    def __init__(self, usuarios: Usuarios):
        self._usuarios = usuarios

    def __call__(self, email: str, email_verificado: bool) -> UsuarioCadastrado:
        cadastro = _liberado(self._usuarios, email, email_verificado)
        if cadastro.consentimento is None or cadastro.consentimento.versao < VERSAO_TERMO:
            raise ConsentimentoPendente("Falta aceitar o termo de consentimento")
        return cadastro


class RegistrarConsentimento:
    def __init__(self, usuarios: Usuarios, relogio: Relogio):
        self._usuarios = usuarios
        self._relogio = relogio

    def __call__(self, email: str, email_verificado: bool, versao: int) -> None:
        # A versão é a que a pessoa leu: se o termo mudou nesse meio-tempo, ela lê de novo.
        if versao != VERSAO_TERMO:
            raise ValueError("O termo mudou; leia a versão atual")
        cadastro = _liberado(self._usuarios, email, email_verificado)
        self._usuarios.registrar_consentimento(cadastro.email, versao, self._relogio.agora())


class ListarUsuarios:
    def __init__(self, usuarios: Usuarios):
        self._usuarios = usuarios

    def __call__(self, usuario: Usuario) -> list[UsuarioCadastrado]:
        exigir_admin(usuario)
        return self._usuarios.listar()


class SalvarUsuario:
    """Adiciona ou altera uma conta: papel e ativo."""

    def __init__(self, usuarios: Usuarios, relogio: Relogio):
        self._usuarios = usuarios
        self._relogio = relogio

    def __call__(self, usuario: Usuario, email: str, papel: Papel, ativo: bool) -> UsuarioCadastrado:
        exigir_admin(usuario)
        email = normalizar_email(email)
        if not email_valido(email):
            raise CadastroInvalido(f"E-mail inválido: {email!r}")
        continua_admin = papel is Papel.ADMIN and ativo
        if email == usuario.id and not continua_admin:
            raise CadastroInvalido("Você não pode desativar nem tirar o papel de admin da própria conta")
        outros_admins = [
            u for u in self._usuarios.listar() if u.email != email and u.papel is Papel.ADMIN and u.ativo
        ]
        if not continua_admin and not outros_admins:
            raise CadastroInvalido("O sistema precisa de ao menos um admin ativo")
        return self._usuarios.salvar(email, papel, ativo, self._relogio.agora())


class SemearAdmins:
    """Libera como admin os e-mails do `.env`: cria ou reativa, nunca rebaixa ninguém."""

    def __init__(self, usuarios: Usuarios, relogio: Relogio):
        self._usuarios = usuarios
        self._relogio = relogio

    def __call__(self, emails: Iterable[str]) -> None:
        for email in {normalizar_email(e) for e in emails if e.strip()}:
            cadastro = self._usuarios.obter(email)
            if cadastro is None or cadastro.papel is not Papel.ADMIN or not cadastro.ativo:
                self._usuarios.salvar(email, Papel.ADMIN, True, self._relogio.agora())
