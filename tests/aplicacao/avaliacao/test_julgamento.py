"""O julgamento com juiz falso: recusa, contextos, tratamento, cache, retomada e relatório (SPEC-057)."""

import json

import pytest

from rag_fabrica.aplicacao.avaliacao.julgamento import JuizRecusado, JulgarRodada
from rag_fabrica.aplicacao.avaliacao.relatorio import GerarRelatorio
from rag_fabrica.dominio.avaliacao import Configuracao, Julgamento, Metrica
from rag_fabrica.portas import Juiz, ProvedorIndisponivel
from tests import fakes
from tests.aplicacao.avaliacao.test_rodada import ambiente  # noqa: F401


class JuizFalso:
    def __init__(self, identificador="gemini:juiz-falso"):
        self.identificador = identificador
        self.versao = {"ragas": "0.4.3", "temperatura": "0.0", "prompts": "p1"}
        self.chamadas: list[tuple] = []
        self.falhar = 0

    def _chamar(self, *args):
        if self.falhar:
            self.falhar -= 1
            raise ProvedorIndisponivel("groq 429 juiz")
        self.chamadas.append(args)

    def fidelidade(self, pergunta, resposta, contextos):
        self._chamar("fidelidade", pergunta, resposta, tuple(contextos))
        return 0.8

    def correcao_factual(self, resposta, referencia):
        self._chamar("correcao", resposta, referencia)
        return 0.5


def _rodada(ambiente):
    caso, armazem, _, _, _, _ = ambiente
    caso("r1")
    perfis = caso._perfis
    return armazem, perfis


def test_juiz_falso_cumpre_a_porta():
    assert isinstance(JuizFalso(), Juiz)


@pytest.mark.parametrize("identificador", ["groq:compositor", "groq:orquestrador", "gemini:gerador-falso"])
def test_recusa_juiz_que_e_modelo_da_rodada(ambiente, identificador):
    armazem, perfis = _rodada(ambiente)
    with pytest.raises(JuizRecusado, match="modelo da versão 1"):
        JulgarRodada(armazem, JuizFalso(identificador), perfis, fakes.RelogioFalso())("r1")


def test_fidelidade_recebe_a_resposta_tratada_e_os_trechos_de_todos_mais_o_contexto(ambiente):
    armazem, perfis = _rodada(ambiente)
    juiz = JuizFalso()
    resumo = JulgarRodada(armazem, juiz, perfis, fakes.RelogioFalso())("r1")
    fidelidades = [c for c in juiz.chamadas if c[0] == "fidelidade"]
    # Agêntico, sem A3 e Cruzado com evidência; a Base não tem contexto.
    assert fidelidades and all("[geral]" not in c[2] for c in fidelidades)
    saidas = [json.loads(json.dumps(s)) for s in armazem.saidas("r1")]
    agentico = next(s for s in saidas if s["configuracao"] == "agentico" and s["pergunta"] == "painel-a3-001")
    esperados = {t["texto"] for t in agentico["trechos"] + agentico["contexto"]}
    chamada = next(c for c in fidelidades if set(c[3]) == esperados)
    assert len(chamada[3]) == len(esperados)  # sem repetir
    julgamentos = [Julgamento.de_dict(d) for d in armazem.julgamentos("r1")]
    fid = [j for j in julgamentos if j.metrica is Metrica.FIDELIDADE and not j.sem_juiz]
    assert all(j.removido["frases_gerais"] == 1 for j in fid if j.configuracao is Configuracao.AGENTICO)
    assert resumo.julgados == len(juiz.chamadas) and resumo.erros == 0 and resumo.pendente is None


def test_base_fica_fora_da_fidelidade(ambiente):
    armazem, perfis = _rodada(ambiente)
    JulgarRodada(armazem, JuizFalso(), perfis, fakes.RelogioFalso())("r1")
    julgamentos = [Julgamento.de_dict(d) for d in armazem.julgamentos("r1")]
    assert not any(j.configuracao is Configuracao.BASE and j.metrica is Metrica.FIDELIDADE for j in julgamentos)
    assert any(j.configuracao is Configuracao.BASE and j.metrica is Metrica.CORRECAO_FACTUAL for j in julgamentos)


def test_cache_nao_julga_de_novo_e_o_relatorio_nao_chama_o_juiz(ambiente):
    armazem, perfis = _rodada(ambiente)
    juiz = JuizFalso()
    JulgarRodada(armazem, juiz, perfis, fakes.RelogioFalso())("r1")
    chamadas = len(juiz.chamadas)
    resumo = JulgarRodada(armazem, juiz, perfis, fakes.RelogioFalso())("r1")
    assert len(juiz.chamadas) == chamadas and resumo.julgados == 0 and resumo.do_cache > 0
    dados = GerarRelatorio(armazem)("r1").dados
    assert len(juiz.chamadas) == chamadas
    assert dados["juiz"]["modelo"] == "gemini:juiz-falso" and dados["juiz"]["faltam"] == 0
    agentico = dados["juiz"]["metricas"]["fidelidade"]["agentico"]["total"]
    assert agentico["valor"] == pytest.approx(0.8)
    assert dados["juiz"]["metricas"]["correcao_factual"]["base"]["total"]["valor"] == pytest.approx(0.5)
    assert "correcao_factual_respondidas" in dados["juiz"]["metricas"]
    central = dados["central"]
    assert set(central) == {"agentico", "sem-a3"} and central["agentico"]["perguntas"] == 1
    assert central["agentico"]["fidelidade"]["valor"] == pytest.approx(0.8)
    md = armazem.relatorios[("r1", "relatorio.md")]
    assert "## Resultado central" in md and "## Com juiz" in md and "juiz-falso" in md


def test_outro_juiz_julga_tudo_de_novo(ambiente):
    armazem, perfis = _rodada(ambiente)
    JulgarRodada(armazem, JuizFalso(), perfis, fakes.RelogioFalso())("r1")
    outro = JuizFalso("gemini:outro-juiz")
    resumo = JulgarRodada(armazem, outro, perfis, fakes.RelogioFalso())("r1")
    assert resumo.do_cache == 0 and outro.chamadas


def test_cota_para_e_a_execucao_seguinte_retoma(ambiente):
    armazem, perfis = _rodada(ambiente)
    juiz = JuizFalso()
    juiz.falhar = 1
    resumo = JulgarRodada(armazem, juiz, perfis, fakes.RelogioFalso())("r1")
    assert resumo.pendente and resumo.julgados == 0
    resumo = JulgarRodada(armazem, juiz, perfis, fakes.RelogioFalso())("r1")
    assert resumo.pendente is None and resumo.julgados > 0


def test_estimar_conta_so_o_que_falta(ambiente):
    armazem, perfis = _rodada(ambiente)
    julgar = JulgarRodada(armazem, JuizFalso(), perfis, fakes.RelogioFalso())
    estimativa = julgar.estimar("r1")
    assert estimativa.chamadas == 2 * estimativa.itens["fidelidade"] + 4 * estimativa.itens["correcao_factual"]
    assert estimativa.tokens_entrada > 0 and estimativa.juiz == "gemini:juiz-falso"
    julgar("r1")
    depois = julgar.estimar("r1")
    assert depois.chamadas == 0 and depois.itens == {"fidelidade": 0, "correcao_factual": 0}
