"""O juiz do RAGAS (ADR-0035, SPEC-057): sem rede, e uma chamada real marcada `integracao`."""

import os
from types import SimpleNamespace

import httpx
import openai
import pytest

from rag_fabrica.adaptadores import ragas as modulo
from rag_fabrica.adaptadores.ragas import JuizRagas
from rag_fabrica.portas import Juiz, ProvedorIndisponivel


def _juiz():
    return JuizRagas("groq", "openai/gpt-oss-120b", "https://exemplo", "segredo-xyz", pausa=0)


def test_cumpre_a_porta_sem_mostrar_a_chave():
    juiz = _juiz()
    assert isinstance(juiz, Juiz) and juiz.identificador == "groq:openai/gpt-oss-120b"
    assert "segredo" not in repr(juiz) and os.environ["RAGAS_DO_NOT_TRACK"] == "true"
    assert juiz.versao["ragas"] == "0.4.3" and juiz.versao["temperatura"] == "0.0" and juiz.versao["prompts"]


def test_nan_vira_nulo(monkeypatch):
    async def medir(self, metrica):
        return SimpleNamespace(value=float("nan"))

    monkeypatch.setattr(JuizRagas, "_com_cliente", medir)
    assert _juiz().fidelidade("p", "r", ["c"]) is None


def test_cota_vira_provedor_indisponivel(monkeypatch):
    async def medir(self, metrica):
        resposta = httpx.Response(429, request=httpx.Request("POST", "https://exemplo"))
        raise openai.RateLimitError("limite", response=resposta, body=None)

    monkeypatch.setattr(JuizRagas, "_com_cliente", medir)
    with pytest.raises(ProvedorIndisponivel, match="groq 429 openai/gpt-oss-120b") as erro:
        _juiz().correcao_factual("r", "ref")
    assert "segredo" not in str(erro.value)


@pytest.mark.integracao
def test_chamada_real_ao_juiz_na_groq():
    """A tarefa 12 da SPEC-057: o RAGAS 0.4.3 com o modo JSON do `instructor`, no juiz do ADR-0035."""
    from rag_fabrica.composicao import carregar_configuracao
    from rag_fabrica.composicao.servicos_avaliacao import juiz

    config = carregar_configuracao()
    if not config.groq_api_key:
        pytest.skip("sem GROQ_API_KEY")
    real = juiz(config)
    contexto = ["O backend do Painel usa Django REST Framework e autentica com JWT pelo SimpleJWT."]
    fiel = real.fidelidade("Como o Painel autentica?", "O Painel autentica com JWT pelo SimpleJWT.", contexto)
    infiel = real.fidelidade("Como o Painel autentica?", "O Painel autentica por sessão no Flask.", contexto)
    correcao = real.correcao_factual(
        "O access token vale 1 dia e o refresh, 7 dias.", "O access token vale 1 dia e o refresh token, 7 dias."
    )
    print(f"\njuiz={real.identificador} versao={real.versao} fiel={fiel} infiel={infiel} correcao={correcao}")
    assert fiel is not None and infiel is not None and fiel > infiel
    assert correcao is not None and correcao > 0.5
