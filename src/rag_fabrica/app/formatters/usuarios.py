"""Usuários em linhas de tabela e o consentimento em texto (RF11)."""

from rag_fabrica.app.formatters.rotulos import ROTULO_PAPEL
from rag_fabrica.dominio import UsuarioCadastrado


def consentimento_em_texto(usuario: UsuarioCadastrado) -> str:
    c = usuario.consentimento
    return f"versão {c.versao}, em {c.em:%d/%m/%Y}" if c else "pendente"


def tabela_usuarios(usuarios: list[UsuarioCadastrado]) -> list[dict]:
    return [
        {
            "E-mail": u.email,
            "Papel": ROTULO_PAPEL[u.papel],
            "Ativo": u.ativo,
            "Consentimento": consentimento_em_texto(u),
            "Cadastrado em": u.criado_em,
        }
        for u in usuarios
    ]
