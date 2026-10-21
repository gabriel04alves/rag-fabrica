"""Filtro de segredos da camada prata (RF18)."""

import pytest

from rag_fabrica.aplicacao.segredos import MASCARA, mascarar

# Valores falsos, montados em partes para não parecerem credenciais reais no repositório.
GITHUB = "ghp_" + "a1B2c3D4e5" * 3 + "f6G7h8"
GITHUB_FINO = "github_pat_" + "11AAAAAAA0" * 3 + "_xyz"
GOOGLE = "AIza" + "Sy" + "B" * 33
AWS = "AKIA" + "IOSFODNN7EXAMPLE"
SLACK = "xoxb-" + "1234567890-abcdefghij"
STRIPE = "sk_live_" + "4eC39HqLyjWDarjtT1zdp7dc"
JWT = "eyJhbGciOiJIUzI1NiJ9" + "." + "eyJzdWIiOiIxMjM0NTY3ODkwIn0" + "." + "dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U"


@pytest.mark.parametrize("segredo", [GITHUB, GITHUB_FINO, GOOGLE, AWS, SLACK, STRIPE, JWT])
def test_mascara_tokens_conhecidos(segredo):
    texto, n = mascarar(f"config = {segredo} # fim")
    assert segredo not in texto
    assert texto == f"config = {MASCARA} # fim"
    assert n == 1


def test_mascara_bloco_de_chave_privada():
    bloco = "-----BEGIN RSA PRIVATE KEY-----\nMIIEow\nIBAAKC\n-----END RSA PRIVATE KEY-----"
    texto, n = mascarar(f"antes\n{bloco}\ndepois")
    assert texto == f"antes\n{MASCARA}\ndepois"
    assert n == 1


def test_mascara_so_a_senha_da_url():
    texto, n = mascarar("DATABASE_URL=postgres://fabrica:s3nhaForte@db:5432/app")
    assert texto == f"DATABASE_URL=postgres://fabrica:{MASCARA}@db:5432/app"
    assert n == 1


@pytest.mark.parametrize(
    ("linha", "valor"),
    [
        ("SECRET_KEY = 'django-insecure-abc123xyz'", "django-insecure-abc123xyz"),
        ('"password": "hunter2hunter2"', "hunter2hunter2"),
        ("senha_admin='minhaSenha2024'", "minhaSenha2024"),
        ('API_KEY: "c0ffee00c0ffee00"', "c0ffee00c0ffee00"),
    ],
)
def test_mascara_literal_atribuido_a_nome_de_segredo(linha, valor):
    texto, n = mascarar(linha)
    assert valor not in texto
    assert MASCARA in texto
    assert n == 1


@pytest.mark.parametrize(
    "linha",
    [
        'password = request.POST["password"]',
        "token = os.getenv('GITHUB_TOKEN')",
        'senha: "${DB_SENHA}"',
        "password = 'curta'",
        "def validar_token(token):",
        "Este PR troca a senha padrão por uma variável de ambiente.",
    ],
)
def test_nao_mascara_codigo_legitimo(linha):
    assert mascarar(linha) == (linha, 0)


def test_conta_cada_ocorrencia():
    texto, n = mascarar(f"{GITHUB}\n{AWS}\nSECRET_KEY = 'abcdefgh12345'")
    assert n == 3
    assert texto.count(MASCARA) == 3


def test_contem_segredo_sem_mascarar():
    from rag_fabrica.aplicacao.segredos import contem_segredo

    assert contem_segredo("meu token é ghp_" + "a" * 36)
    assert not contem_segredo("Onde fica o login?")
