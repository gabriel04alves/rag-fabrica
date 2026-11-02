"""Mapa do repositório: a estrutura do ramo padrão como ativo A1 citável (SPEC-038)."""

import random
from datetime import UTC, datetime

from rag_fabrica.aplicacao.ingestao.ativos import (
    MAXIMO_ARQUIVOS_CHAVE,
    MAXIMO_EXTENSOES,
    MAXIMO_PASTAS_MAPA,
    montar_ativos,
)
from rag_fabrica.aplicacao.ingestao.chunking import JANELA_PADRAO, janelas_com_cabecalho
from rag_fabrica.aplicacao.segredos import MASCARA
from rag_fabrica.dominio import Arquivo, Captura, ClasseAtivo, Ramo, TipoFonte
from tests import fakes

DATA = datetime(2026, 3, 1, tzinfo=UTC)
RAMOS = [Ramo("main", DATA, padrao=True, sha="abc1234def"), Ramo("dev", DATA, sha="fff")]

ARVORE = (
    "README.md",
    "package.json",
    "Dockerfile",
    ".gitignore",
    "src/main.js",
    "src/App.vue",
    "src/components/Header.vue",
    "src/components/Footer.vue",
    "src/assets/logo.png",
    "backend/manage.py",
    "backend/app/migrations/0001_inicial.py",
    "backend/app/models.py",
    "node_modules/vue/package.json",
    ".github/workflows/ci.yml",
)


def _mapas(arvore, arquivos=(), ramos=RAMOS):
    captura = Captura(fakes.REPO, "abc1234def", list(arquivos), ramos=list(ramos), arvore=tuple(arvore))
    ativos, segredos = montar_ativos(captura, [], [])
    return [a for a in ativos if a.tipo_fonte is TipoFonte.MAPA], segredos


def _mapa(arvore, **kw):
    [mapa], _ = _mapas(arvore, **kw)
    return mapa


def test_mapa_e_um_ativo_a1_com_arvore_arquivos_chave_e_extensoes():
    mapa = _mapa(ARVORE)
    assert (mapa.classe, mapa.caminho, mapa.sha) == (ClasseAtivo.CODIGO, "mapa", "abc1234def")
    assert mapa.cabecalho == f"Mapa do repositório {fakes.REPO.nome_completo} no ramo main (commit abc1234)"
    assert mapa.texto.splitlines()[0] == mapa.cabecalho
    texto = mapa.texto
    assert "13 arquivos em 8 pastas." in texto  # node_modules fica de fora
    assert "- na raiz: 4 arquivos" in texto
    assert "- src/ (5)" in texto and "  - src/components/ (2)" in texto
    assert "- backend/ (3)" in texto and "    - backend/app/migrations/ (1)" in texto
    assert "node_modules" not in texto
    chave = texto.split("Arquivos-chave:\n")[1].split("\n\n")[0].splitlines()
    assert chave == [
        "- Dockerfile",
        "- README.md",
        "- package.json",
        "- backend/manage.py",
        "- .github/workflows/ci.yml",
    ]
    assert "Extensões mais comuns: .py (3), .vue (3), .js (1), .json (1), .md (1), .png (1), .yml (1)" in texto


def test_pastas_aparecem_em_ordem_de_caminho_com_a_mae_antes_da_filha():
    linhas = [l.strip() for l in _mapa(ARVORE).texto.splitlines() if l.strip().endswith(")") and "/ (" in l]
    assert linhas == sorted(linhas, key=lambda l: l.removeprefix("- ").split(" (")[0])


def test_sem_arvore_nao_ha_mapa():
    mapas, _ = _mapas((), arquivos=[Arquivo("src/app.py", "x = 1")])
    assert mapas == []


def test_arquivo_so_de_outro_ramo_nao_entra_no_mapa():
    """A árvore é a do ramo padrão; os arquivos de todos os ramos não contam."""
    mapa = _mapa(("src/app.py",), arquivos=[Arquivo("src/so_dev.py", "x = 1", "b1", ("dev",))])
    assert "so_dev" not in mapa.texto and "1 arquivo em 1 pasta." in mapa.texto


def test_sem_ramo_padrao_conhecido_o_cabecalho_fica_sem_ramo():
    assert _mapa(("a.py",), ramos=[]).cabecalho == f"Mapa do repositório {fakes.REPO.nome_completo} (commit abc1234)"


def test_mapa_e_mascarado():
    token = "ghp_" + "Z9y8X7w6V5" * 4
    mapa, segredos = _mapas((f"config/{token}/chave.txt",))
    assert token not in mapa[0].texto and MASCARA in mapa[0].texto
    assert segredos == 1


def test_mapa_e_deterministico():
    embaralhada = list(ARVORE)
    random.Random(7).shuffle(embaralhada)
    assert _mapa(ARVORE).texto == _mapa(ARVORE).texto == _mapa(embaralhada).texto


def test_repositorio_grande_respeita_os_tetos_e_cabe_nos_chunks():
    arvore = [f"modulo{i:03d}/sub{j}/fundo{k}/mais/arquivo{i}_{j}_{k}.ext{i % 30}"
              for i in range(200) for j in range(3) for k in range(2)]
    arvore += [f"pacote{i:02d}/package.json" for i in range(50)]
    mapa = _mapa(arvore)
    texto = mapa.texto
    pastas = [l for l in texto.splitlines() if l.strip().startswith("- ") and l.rstrip().endswith(")") and "/ (" in l]
    assert len(pastas) == MAXIMO_PASTAS_MAPA
    assert "- e mais " in texto and " pastas" in texto
    chave = texto.split("Arquivos-chave:\n")[1].split("\n\n")[0].splitlines()
    assert len(chave) == MAXIMO_ARQUIVOS_CHAVE + 1 and chave[-1] == "- e mais 38 arquivos-chave"
    extensoes = texto.rsplit("Extensões mais comuns: ", 1)[1]
    assert extensoes.count("(") == MAXIMO_EXTENSOES and extensoes.endswith("e outras 23")
    for _, _, chunk in janelas_com_cabecalho(texto, JANELA_PADRAO, mapa.cabecalho):
        assert len(chunk) <= JANELA_PADRAO.max_caracteres
