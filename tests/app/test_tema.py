"""Tema do app: contraste WCAG AA nos dois modos e opções do cliente (SPEC-030)."""

import re
import tomllib
from pathlib import Path

import pytest

from rag_fabrica.aplicacao.gestao.documentos import TAMANHO_MAXIMO

CONFIG = Path(__file__).resolve().parents[2] / "src" / "rag_fabrica" / "app" / ".streamlit" / "config.toml"
AA = 4.5
# A primária como cor de componente (borda, seleção, foco) pede 3:1 (WCAG 1.4.11).
COMPONENTE = 3.0
# O Streamlit escreve o texto do botão primário em branco nos dois modos (conferido no Chrome).
TEXTO_DO_BOTAO = "#FFFFFF"


def _luminancia(cor: str) -> float:
    canais = [int(cor.lstrip("#")[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    r, g, b = (c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in canais)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(frente: str, fundo: str) -> float:
    claro, escuro = sorted((_luminancia(frente), _luminancia(fundo)), reverse=True)
    return (claro + 0.05) / (escuro + 0.05)


@pytest.fixture(scope="module")
def config() -> dict:
    return tomllib.loads(CONFIG.read_text(encoding="utf-8"))


def test_contraste_da_formula_wcag():
    assert contraste("#FFFFFF", "#000000") == pytest.approx(21)
    # A primária padrão do Streamlit não passa: era o achado T1 da auditoria.
    assert contraste("#FFFFFF", "#FF4B4B") < AA


@pytest.mark.parametrize("modo", ["light", "dark"])
@pytest.mark.parametrize(
    ("frente", "fundo"),
    [
        ("textColor", "backgroundColor"),
        ("textColor", "secondaryBackgroundColor"),
        ("linkColor", "backgroundColor"),
        (TEXTO_DO_BOTAO, "primaryColor"),
    ],
)
def test_texto_passa_no_aa(config, modo, frente, fundo):
    cores = config["theme"][modo]
    cor_da_frente = frente if frente.startswith("#") else cores[frente]
    assert contraste(cor_da_frente, cores[fundo]) >= AA, (modo, frente, fundo)


@pytest.mark.parametrize("modo", ["light", "dark"])
def test_primaria_se_destaca_do_fundo(config, modo):
    cores = config["theme"][modo]
    assert contraste(cores["primaryColor"], cores["backgroundColor"]) >= COMPONENTE


def test_cliente_sem_deploy_e_sem_traceback(config):
    # "viewer" tira Deploy, Rerun e cache, mas deixa a troca de tema no menu (SPEC-050).
    assert config["client"]["toolbarMode"] == "viewer"
    assert config["client"]["showErrorDetails"] == "none"


def test_tema_sem_fonte_externa(config):
    assert "fontFaces" not in config["theme"]
    assert not any("font" in chave.lower() for chave in config["theme"] if chave != "headingFontSizes")


def test_limite_de_envio_igual_ao_do_nucleo(config):
    assert config["server"]["maxUploadSize"] == TAMANHO_MAXIMO // (1024 * 1024)


@pytest.mark.parametrize("modo", ["light", "dark"])
def test_barra_lateral_tem_tom_proprio_e_texto_legivel(config, modo):
    """A barra lateral se distingue do conteúdo e o texto dela passa no AA (SPEC-030)."""
    cores, barra = config["theme"][modo], config["theme"][modo]["sidebar"]
    assert barra["backgroundColor"] != cores["backgroundColor"]
    assert contraste(barra["textColor"], barra["backgroundColor"]) >= AA
    assert contraste(barra["textColor"], barra["secondaryBackgroundColor"]) >= AA
    # O texto da barra é secundário: menos contraste que o do conteúdo, sem cair abaixo do AA.
    assert contraste(barra["textColor"], barra["backgroundColor"]) < contraste(
        cores["textColor"], cores["backgroundColor"]
    )


def _tokens_do_login(modo: str) -> dict[str, str]:
    """As cores `--rf-*` do login: `light-dark(claro, escuro)`, que segue o tema escolhido no app."""
    css = (CONFIG.parents[1] / "login" / "estilo.css").read_text()
    base = dict(re.findall(r"(--rf-[a-z-]+):\s*(#[0-9A-Fa-f]{6});", css))
    pares = re.findall(r"(--rf-[a-z-]+):\s*light-dark\((#[0-9A-Fa-f]{6}),\s*(#[0-9A-Fa-f]{6})\)", css)
    return base | {nome: claro if modo == "light" else escuro for nome, claro, escuro in pares}


def test_cores_do_login_sem_light_dark_caem_no_claro():
    css = (CONFIG.parents[1] / "login" / "estilo.css").read_text()
    base = dict(re.findall(r"(--rf-[a-z-]+):\s*(#[0-9A-Fa-f]{6});", css))
    pares = re.findall(r"(--rf-[a-z-]+):\s*light-dark\((#[0-9A-Fa-f]{6}),", css)
    assert pares and all(base[nome] == claro for nome, claro in pares)


@pytest.mark.parametrize("modo", ["light", "dark"])
@pytest.mark.parametrize(
    ("texto", "fundo"),
    [
        ("--rf-texto", "--rf-fundo-cartao"),
        ("--rf-suave", "--rf-fundo-cartao"),
        ("--rf-texto", "--rf-fundo-balao"),
        ("--rf-citacao", "--rf-fundo-citacao"),
        ("--rf-suave", "--rf-fundo-fonte"),
        ("--rf-destaque", "--rf-fundo-pagina"),
        ("--rf-suave", "--rf-fundo-pagina"),
        ("--rf-mais", "--rf-fundo-fonte"),
        ("--rf-menos", "--rf-fundo-fonte"),
        ("--rf-editor-texto", "--rf-editor-fundo"),
        ("--rf-editor-texto", "--rf-editor-realce"),
        ("--rf-editor-suave", "--rf-editor-fundo"),
        ("--rf-editor-suave", "--rf-editor-realce"),
    ],
)
def test_contraste_da_apresentacao_do_login(modo, texto, fundo):
    """A apresentação acompanha o tema do sistema, com texto AA nos dois modos (SPEC-050)."""
    cores = _tokens_do_login(modo)
    assert contraste(cores[texto], cores[fundo]) >= AA


def test_fundo_da_apresentacao_e_o_do_tema(config):
    for modo in ("light", "dark"):
        assert _tokens_do_login(modo)["--rf-fundo-pagina"] == config["theme"][modo]["backgroundColor"]
