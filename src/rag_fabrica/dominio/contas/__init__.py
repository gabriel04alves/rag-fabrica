"""API pública do contexto contas."""

from rag_fabrica.dominio.contas.acesso import (
    Papel,
    Usuario,
    Consentimento,
    UsuarioCadastrado,
    normalizar_email,
    email_valido,
    AcessoNegado,
    ProjetoNaoPermitido,
    NaoCadastrado,
    UsuarioInativo,
    EmailNaoVerificado,
    ConsentimentoPendente,
    CadastroInvalido,
)
from rag_fabrica.dominio.contas.consentimento import (
    VERSAO_TERMO,
    TERMO,
)

__all__ = [
    "Papel",
    "Usuario",
    "Consentimento",
    "UsuarioCadastrado",
    "normalizar_email",
    "email_valido",
    "AcessoNegado",
    "ProjetoNaoPermitido",
    "NaoCadastrado",
    "UsuarioInativo",
    "EmailNaoVerificado",
    "ConsentimentoPendente",
    "CadastroInvalido",
    "VERSAO_TERMO",
    "TERMO",
]
