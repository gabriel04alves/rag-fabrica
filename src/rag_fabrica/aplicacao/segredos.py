"""Filtro de segredos da camada prata (RF18).

Mascara credenciais antes do chunking e do embedding, para que nunca cheguem
ao índice nem a uma resposta. Os padrões seguem as regras de credencial mais
comuns do gitleaks: prefixos de token conhecidos, blocos de chave privada,
senha em URL e literal atribuído a um nome de segredo. Regex não pega todo
segredo; a contagem por repositório entra no diagnóstico (Cap. 5).
"""

import re

MASCARA = "[segredo removido]"

# Tokens com formato próprio: o valor inteiro sai.
_TOKENS = [
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,255}\b"),  # GitHub clássico
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{22,255}\b"),  # GitHub fine-grained
    re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b"),  # Google
    re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),  # AWS
    re.compile(r"\bxox[abprs]-[0-9A-Za-z-]{10,}\b"),  # Slack
    re.compile(r"\b[rs]k_live_[0-9A-Za-z]{16,}\b"),  # Stripe
    re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),  # JWT
    re.compile(
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----(?:.*?-----END [A-Z ]*PRIVATE KEY-----|.*\Z)",
        re.DOTALL,
    ),
]

# Só a senha sai: `postgres://usuario:[segredo removido]@host`.
_SENHA_EM_URL = re.compile(r"(\b[a-z][a-z0-9+.-]*://[^\s:/@]+:)([^\s@/]+)(@)", re.IGNORECASE)

# Literal entre aspas, com 8 caracteres ou mais, atribuído a um nome de segredo.
# Variável de template (`${X}`, `{{ x }}`, `<x>`) não é segredo.
_ATRIBUICAO = re.compile(
    r"""(\b[A-Za-z0-9_]*(?:password|passwd|senha|secret|token|api_?key|access_?key)[A-Za-z0-9_]*"""
    r"""["']?\s*[:=]\s*)(["'])(?![$<{%])([^"'\s]{8,})\2""",
    re.IGNORECASE,
)


def mascarar(texto: str) -> tuple[str, int]:
    """Texto com os segredos trocados por `MASCARA`, e quantos foram trocados."""
    total = 0
    for padrao in _TOKENS:
        texto, n = padrao.subn(MASCARA, texto)
        total += n
    texto, n = _SENHA_EM_URL.subn(rf"\g<1>{MASCARA}\g<3>", texto)
    total += n
    texto, n = _ATRIBUICAO.subn(rf"\g<1>\g<2>{MASCARA}\g<2>", texto)
    return texto, total + n


def contem_segredo(texto: str) -> bool:
    """Se o texto tem algo com cara de segredo, sem mascarar (decisão da SPEC-007)."""
    return mascarar(texto)[1] > 0


def sem_segredos(texto: str) -> str:
    """O texto que pode ser gravado: pergunta, resposta e erro do chat (RF18, SPEC-014).

    O modelo recebe a pergunta como veio; só o que fica no banco é mascarado.
    """
    return mascarar(texto)[0]
