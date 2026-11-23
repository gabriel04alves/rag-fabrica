"""Esquema, leitura e resolução do SHA do golden (SPEC-057, RF08)."""

import json
from collections import Counter
from pathlib import Path

import pytest

from rag_fabrica.dominio.avaliacao import (
    Categoria,
    Esperado,
    GoldenInvalido,
    PerguntaGolden,
    ShaAmbiguo,
    TipoReferencia,
    ler_golden,
    resolver_sha,
    resolver_shas,
)

GOLDEN = Path(__file__).resolve().parents[3] / "avaliacao" / "golden.jsonl"
REPO = "org/back"


def linha(**campos) -> str:
    base = {
        "id": "p-a1-001",
        "projeto": "Painel",
        "repositorios": [REPO],
        "categoria": "A1",
        "pergunta": "Onde fica o modelo?",
        "resposta_referencia": "Em models.py.",
        "ativos_referencia": [{"tipo": "arquivo", "repositorio": REPO, "caminho": "models.py", "linhas": [1, 9]}],
    }
    base.update(campos)
    return json.dumps({k: v for k, v in base.items() if v is not ...}, ensure_ascii=False)


def test_le_uma_pergunta_completa():
    [p] = ler_golden([linha(ramo="dev")])
    assert isinstance(p, PerguntaGolden)
    assert p.categoria is Categoria.A1 and p.ramo == "dev" and p.esperado is None
    [ativo] = p.ativos
    assert ativo.tipo is TipoReferencia.ARQUIVO and ativo.caminho == "models.py" and ativo.linhas == (1, 9)


def test_aceita_esperado_e_diretorio_de_autoria():
    autoria = [{"tipo": "autoria", "repositorio": REPO, "diretorio": "src/core"}]
    [p] = ler_golden([linha(categoria="A3", esperado="fora_do_indice", ativos_referencia=autoria)])
    assert p.esperado is Esperado.FORA_DO_INDICE
    assert p.ativos[0].diretorio == "src/core"


def test_linhas_em_branco_sao_ignoradas_e_a_numeracao_continua():
    with pytest.raises(GoldenInvalido, match="linha 3"):
        ler_golden([linha(), "", linha(id="x", categoria="A9")])


@pytest.mark.parametrize(
    "texto, trecho",
    [
        ("{não é json", "JSON"),
        (linha(categoria="A4"), "categoria"),
        (linha(pergunta=...), "pergunta"),
        (linha(extra=1), "extra"),
        (linha(esperado="talvez"), "esperado"),
        (linha(repositorios=[]), "repositorios"),
        (linha(resposta_referencia=""), "resposta_referencia"),
        (linha(ativos_referencia=[{"tipo": "wiki", "repositorio": REPO}]), "tipo"),
        (linha(ativos_referencia=[{"tipo": "issue", "repositorio": REPO}]), "numero"),
        (linha(ativos_referencia=[{"tipo": "commit", "repositorio": REPO, "sha": "xyz"}]), "sha"),
        (linha(ativos_referencia=[{"tipo": "arquivo", "repositorio": "outro/repo", "caminho": "a"}]), "escopo"),
        (linha(ativos_referencia=[{"tipo": "linha-do-tempo", "repositorio": REPO, "inicio": "2024-13", "fim": "2025-01"}]), "inicio"),
        (linha(ativos_referencia=[{"tipo": "arquivo", "repositorio": REPO, "caminho": "a", "linhas": [9, 1]}]), "linhas"),
        (linha(categoria="abstencao"), "abstencao"),
    ],
)
def test_recusa_linha_fora_do_esquema_apontando_a_linha(texto, trecho):
    with pytest.raises(GoldenInvalido) as erro:
        ler_golden([linha(id="ok"), texto])
    assert erro.value.linha == 2 and "linha 2" in str(erro.value)
    assert trecho in str(erro.value)


def test_recusa_id_repetido():
    with pytest.raises(GoldenInvalido, match=r"linha 2.*p-a1-001"):
        ler_golden([linha(), linha()])


def test_abstencao_sem_referencia():
    [p] = ler_golden([linha(categoria="abstencao", resposta_referencia="", ativos_referencia=[])])
    assert p.categoria is Categoria.ABSTENCAO and not p.ativos and not p.resposta_referencia


def test_resolve_sha_curto_por_prefixo():
    assert resolver_sha("0e192b6", ["0e192b6aa", "1234567"]) == "0e192b6aa"


def test_recusa_prefixo_ambiguo_e_ausente():
    with pytest.raises(ShaAmbiguo, match="0e1"):
        resolver_sha("0e1", ["0e192b6aa", "0e1ffff00"])
    with pytest.raises(LookupError):
        resolver_sha("abcdef0", ["0e192b6aa"])


def test_resolver_shas_troca_o_curto_pelo_completo_e_aponta_a_pergunta():
    commit = [{"tipo": "commit", "repositorio": REPO, "sha": "0e192b6"}]
    [p] = ler_golden([linha(ativos_referencia=commit)])
    [resolvida] = resolver_shas([p], {REPO: ["0e192b6aa", "fff"]})
    assert resolvida.ativos[0].sha == "0e192b6aa"
    with pytest.raises(ShaAmbiguo, match="p-a1-001"):
        resolver_shas([p], {REPO: ["0e192b6aa", "0e192b6bb"]})


def test_golden_do_humano_passa_na_leitura_com_a_distribuicao():
    perguntas = ler_golden(GOLDEN.read_text(encoding="utf-8").splitlines())
    assert len(perguntas) == 50
    assert Counter(p.projeto for p in perguntas) == {"Painel": 26, "Fabroku": 24}
    assert Counter(p.categoria.value for p in perguntas) == {"A1": 12, "A2": 12, "A3": 16, "A5": 5, "abstencao": 5}
    assert sum(1 for p in perguntas if p.resposta_referencia) == 45
