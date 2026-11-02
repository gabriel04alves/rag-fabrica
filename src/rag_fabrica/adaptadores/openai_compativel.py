"""Geração por qualquer API compatível com a da OpenAI: Groq e Ollama (SPEC-039, ADR-0025).

Usa só a biblioteca padrão (`urllib`), como o pacote `github/`. A chave entra no
cabeçalho e não sai daqui: as mensagens de erro levam o provedor, o status e o
modelo, nunca o corpo da resposta nem os cabeçalhos (RNF05). OpenRouter, LM
Studio e vLLM entram pelo mesmo adaptador, só com outra URL.
"""

import json
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from typing import Any

from rag_fabrica.dominio import Geracao
from rag_fabrica.portas import ProvedorIndisponivel

URL_GROQ = "https://api.groq.com/openai/v1"
URL_OLLAMA = "http://localhost:11434/v1"

TENTATIVAS = 5
# No 429, o `Retry-After` diz quanto esperar; sem ele, alguns segundos. Acima
# do máximo é cota diária, e esperar no meio de uma pergunta não serve.
ESPERA_COTA = 5.0
ESPERA_COTA_MAXIMA = 60.0
FOLGA_COTA = 1.0


class ErroProvedor(RuntimeError):
    pass


class ErroProvedorIndisponivel(ErroProvedor, ProvedorIndisponivel):
    """Sobrecarga ou cota depois das repetições: o núcleo tenta o próximo modelo (SPEC-042)."""


class _Temporario(Exception):
    def __init__(self, status: int, espera: float | None):
        self.status = status
        self.espera = espera


class GeradorOpenAICompativel:
    def __init__(
        self,
        url_base: str,
        chave: str | None,
        provedor: str,
        espera: Callable[[float], None] = time.sleep,
        timeout: float = 120.0,
    ):
        self._url = url_base.rstrip("/") + "/chat/completions"
        self._chave = chave
        self._provedor = provedor
        self._espera = espera
        self._timeout = timeout

    def gerar(
        self, instrucoes: str, conteudo: str, modelo: str, temperatura: float, formato_json: bool = False
    ) -> Geracao:
        corpo: dict[str, Any] = {
            "model": modelo,
            "messages": [
                {"role": "system", "content": instrucoes},
                {"role": "user", "content": conteudo},
            ],
            "temperature": temperatura,
        }
        if formato_json:
            corpo["response_format"] = {"type": "json_object"}
        dados = self._com_repeticao(corpo, modelo)
        try:
            texto = dados["choices"][0]["message"]["content"] or ""
        except (KeyError, IndexError, TypeError):
            raise ErroProvedor(f"{self._provedor} devolveu resposta sem texto para {modelo}") from None
        if not texto.strip():
            raise ErroProvedor(f"O modelo {self._provedor}:{modelo} devolveu resposta vazia")
        uso = dados.get("usage") or {}
        return Geracao(texto, tokens_entrada=uso.get("prompt_tokens"), tokens_saida=uso.get("completion_tokens"))

    def _com_repeticao(self, corpo: dict[str, Any], modelo: str) -> dict[str, Any]:
        for tentativa in range(TENTATIVAS):
            try:
                return self._postar(corpo, modelo)
            except _Temporario as temporario:
                espera = temporario.espera if temporario.status == 429 else float(2**tentativa)
                if espera is None or tentativa == TENTATIVAS - 1:
                    raise ErroProvedorIndisponivel(
                        f"{self._provedor} respondeu {temporario.status} ao gerar com {modelo}"
                    ) from None
                self._espera(espera)
        raise AssertionError("inalcançável")

    def _postar(self, corpo: dict[str, Any], modelo: str) -> dict[str, Any]:
        cabecalhos = {"Content-Type": "application/json", "User-Agent": "rag-fabrica"}
        if self._chave:
            cabecalhos["Authorization"] = f"Bearer {self._chave}"
        pedido = urllib.request.Request(
            self._url, data=json.dumps(corpo).encode(), headers=cabecalhos, method="POST"
        )
        try:
            with urllib.request.urlopen(pedido, timeout=self._timeout) as resposta:
                return json.load(resposta)
        except urllib.error.HTTPError as erro:
            if erro.code == 429:
                raise _Temporario(429, _espera_da_cota(erro.headers.get("Retry-After"))) from None
            if erro.code >= 500:
                raise _Temporario(erro.code, None) from None
            raise ErroProvedor(f"{self._provedor} respondeu {erro.code} ao gerar com {modelo}") from None
        except (urllib.error.URLError, TimeoutError, OSError) as erro:
            motivo = getattr(erro, "reason", erro)
            raise ErroProvedor(f"Sem conexão com {self._provedor} ao gerar com {modelo}: {motivo}") from None


def _espera_da_cota(retry_after: str | None) -> float | None:
    """Segundos a esperar no 429, ou `None` se a espera é longa demais para uma pergunta."""
    try:
        atraso = float(retry_after) if retry_after else None
    except ValueError:
        atraso = None
    if atraso is None:
        return ESPERA_COTA
    return atraso + FOLGA_COTA if atraso <= ESPERA_COTA_MAXIMA else None
