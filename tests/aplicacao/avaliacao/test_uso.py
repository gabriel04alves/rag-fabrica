"""O relatório de uso com banco falso: agregação sem texto (SPEC-057, RNF04)."""

from datetime import UTC, datetime

import pytest

from rag_fabrica.aplicacao.avaliacao.uso import RelatorioDeUso, uso_em_markdown
from rag_fabrica.dominio import Voto
from rag_fabrica.dominio.avaliacao import SEM_PROJETO, ConsultaDeUso

T = datetime(2026, 11, 25, tzinfo=UTC)


class LeituraFalsa:
    def __init__(self, consultas):
        self.lidas = consultas
        self.periodos = []

    def consultas(self, desde, ate):
        self.periodos.append((desde, ate))
        return self.lidas


def _c(projeto, usuario, abstencao=False, origem=None, erro=False, voto=None):
    return ConsultaDeUso(T, projeto, usuario, None if erro else abstencao, origem, erro, voto)


def test_por_projeto_e_total_sem_texto_nem_pseudonimo():
    leitura = LeituraFalsa([
        _c("Painel", "p-ana", voto=Voto.POSITIVO),
        _c("Painel", "p-ana", abstencao=True, origem="limiar", voto=Voto.NEGATIVO),
        _c("Painel", "p-bia", abstencao=True, origem="modelo"),
        _c("Fabroku", "p-ana", erro=True),
        _c(None, "p-caio", voto=Voto.POSITIVO),
    ])
    relatorio = RelatorioDeUso(leitura)(T, datetime(2026, 12, 1, tzinfo=UTC))
    painel = relatorio.por_projeto["Painel"]
    assert (painel.consultas, painel.usuarios, painel.avaliadas, painel.positivas) == (3, 2, 2, 1)
    assert painel.abstencoes == {"limiar": 1, "modelo": 1} and painel.taxa_abstencao == pytest.approx(2 / 3)
    assert relatorio.por_projeto["Fabroku"].erros == 1 and relatorio.por_projeto["Fabroku"].taxa_abstencao is None
    assert SEM_PROJETO in relatorio.por_projeto
    total = relatorio.total
    assert (total.consultas, total.usuarios, total.positivas) == (5, 3, 2) and total.taxa_positiva == pytest.approx(2 / 3)
    md = uso_em_markdown(relatorio)
    assert "| Painel | 3 | 2 | 0 | limiar 1, modelo 1 | 67% | 2 | 1 (50%) |" in md
    assert "p-ana" not in md and "**Total**" in md


def test_periodo_invertido_e_recusado():
    with pytest.raises(ValueError, match="período"):
        RelatorioDeUso(LeituraFalsa([]))(T, T)
