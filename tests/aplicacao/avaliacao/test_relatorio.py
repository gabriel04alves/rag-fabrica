"""O relatório sem juiz, das saídas guardadas (SPEC-057)."""

import json

import pytest

from rag_fabrica.aplicacao.avaliacao.relatorio import GerarRelatorio
from tests.aplicacao.avaliacao.test_rodada import ambiente  # noqa: F401


def test_relatorio_da_rodada_sem_chamar_o_llm(ambiente):
    caso, armazem, _, _, gerador, _ = ambiente
    caso("r1")
    chamadas = len(gerador.chamadas)

    relatorio = GerarRelatorio(armazem)("r1")

    assert len(gerador.chamadas) == chamadas
    dados = json.loads(armazem.relatorios[("r1", "relatorio.json")])
    assert dados == json.loads(json.dumps(relatorio.dados))
    assert dados["rodada"]["situacao"] == "concluida" and dados["golden"]["perguntas"] == 2
    assert dados["saidas"]["base"] == {"ok": 2}
    assert set(dados["recuperacao"]["recall"]) == {"agentico", "sem-a3", "cruzado"}
    assert dados["recuperacao"]["recall"]["agentico"]["total"]["valor"] == 1.0
    assert dados["abstencao"]["cruzado"]["cruzado"]["casos"] == 2
    assert dados["custo"]["base"]["chamadas"] == {"resposta": 2}
    md = armazem.relatorios[("r1", "relatorio.md")]
    assert md == relatorio.markdown
    for titulo in ("# Relatório da rodada r1", "## Saídas", "## Recuperação", "## Abstenção", "## Custo"):
        assert titulo in md
    assert "piso de referência" in md and "controle negativo" in md


def test_rodada_inexistente(ambiente):
    _, armazem, _, _, _, _ = ambiente
    with pytest.raises(ValueError, match="não existe"):
        GerarRelatorio(armazem)("nada")
