"""Ramo nomeado na pergunta: normalização e reconhecimento (SPEC-044)."""

import pytest

from rag_fabrica.dominio.resposta.ramos import normalizar_ramo, reconhecer_ramo, sem_ramo_no_texto

CATALOGO = ("main", "dev", "feat/login", "docs", "Hotfix-12")


@pytest.mark.parametrize("nome", ["dev", "DEV", "origin/dev", "refs/heads/dev", " Dev "])
def test_normaliza_o_nome_do_ramo(nome):
    assert normalizar_ramo(nome) == "dev"


@pytest.mark.parametrize(
    "pergunta",
    [
        "O que já tem desenvolvido na dev do repo?",
        "o que mudou no ramo DEV?",
        "E na origin/dev?",
        "o que está na branch dev",
        "diagrama do que roda em `dev`",
        "e na dev?",
    ],
)
def test_reconhece_o_ramo_do_catalogo(pergunta):
    reconhecido = reconhecer_ramo(pergunta, CATALOGO)
    assert reconhecido is not None
    assert (reconhecido.nome, reconhecido.no_catalogo) == ("dev", True)


def test_devolve_o_nome_como_no_github():
    reconhecido = reconhecer_ramo("o que tem na dev?", ("main", "Dev"))
    assert reconhecido is not None and reconhecido.nome == "Dev"
    reconhecido = reconhecer_ramo("o que tem no HOTFIX-12?", CATALOGO)
    assert reconhecido is not None and reconhecido.nome == "Hotfix-12"


@pytest.mark.parametrize(
    "pergunta",
    [
        "Como está a docs do projeto?",  # nome simples sem pista
        "dev é quem desenvolve",
        "O que tem no developer guide?",  # não é palavra inteira
        "Quem fez o login?",
        "Qual a stack do projeto?",
    ],
)
def test_nome_simples_sem_pista_nao_conta(pergunta):
    assert reconhecer_ramo(pergunta, CATALOGO) is None


def test_nome_composto_dispensa_a_pista():
    reconhecido = reconhecer_ramo("o que feat/login muda?", CATALOGO)
    assert reconhecido is not None and reconhecido.nome == "feat/login"


def test_fica_o_nome_mais_longo_e_no_empate_o_primeiro():
    catalogo = ("feat", "feat/login", "dev", "main")
    reconhecido = reconhecer_ramo("o que tem no ramo feat/login?", catalogo)
    assert reconhecido is not None and reconhecido.nome == "feat/login"
    reconhecido = reconhecer_ramo("o que tem na main e na dev?", catalogo)
    assert reconhecido is not None and reconhecido.nome == "main"


@pytest.mark.parametrize(
    ("pergunta", "nome"),
    [
        ("o que tem na develop?", "develop"),
        ("o que roda no ramo homolog?", "homolog"),
        ("o que tem na branch `xpto`?", "xpto"),
        ("e no ramo feat/cadastro?", "feat/cadastro"),
        ("o que tem em origin/staging?", "staging"),
    ],
)
def test_reconhece_o_ramo_que_o_catalogo_nao_tem(pergunta, nome):
    reconhecido = reconhecer_ramo(pergunta, CATALOGO)
    assert reconhecido is not None
    assert (reconhecido.nome, reconhecido.no_catalogo) == (nome, False)


@pytest.mark.parametrize(
    "pergunta",
    [
        "qual o ramo padrão?",
        "qual ramo tem o login?",
        "Quais branches existem?",
        "como o desenvolvimento evoluiu?",
    ],
)
def test_palavra_comum_depois_de_ramo_nao_e_ramo(pergunta):
    assert reconhecer_ramo(pergunta, CATALOGO) is None


def test_o_catalogo_vem_antes_do_nome_desconhecido():
    reconhecido = reconhecer_ramo("o que tem na develop e na dev?", CATALOGO)
    assert reconhecido is not None and (reconhecido.nome, reconhecido.no_catalogo) == ("dev", True)


@pytest.mark.parametrize(
    ("texto", "sem_ramo"),
    [
        ("O que já foi desenvolvido na dev do repo?", "O que já foi desenvolvido do repo?"),
        ("Quais arquivos existem no ramo dev?", "Quais arquivos existem?"),
        ("O que foi desenvolvido na branch DEV até agora?", "O que foi desenvolvido até agora?"),
        ("diagrama do que roda em `origin/dev`", "diagrama do que roda"),
        ("o que muda no ramo feat/login", "o que muda"),
        ("Arquivos da devcontainer no dev", "Arquivos da devcontainer"),
    ],
)
def test_tira_o_ramo_do_texto_da_busca(texto, sem_ramo):
    """Com o filtro ativo, o nome do ramo não vai ao embedding (verificação da SPEC-044)."""
    assert sem_ramo_no_texto(texto, "dev" if "login" not in texto else "feat/login") == sem_ramo


def test_texto_so_com_o_ramo_fica_como_veio():
    assert sem_ramo_no_texto("na dev?", "dev") == "na dev?"
