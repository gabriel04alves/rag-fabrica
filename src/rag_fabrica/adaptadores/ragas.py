"""`JuizRagas`: fidelidade e correção factual (F1) do RAGAS 0.4.3 (ADR-0004, ADR-0035, SPEC-057).

O juiz fala com o provedor pela API compatível com a OpenAI (a Groq, ou a Gemini
no plano B), com o modo JSON do `instructor` que o RAGAS usa para o provedor
`openai`, temperatura 0 e os prompts da versão fixada, em inglês. O cliente
repete no 429 e no 5xx respeitando o `Retry-After`; uma pausa entre as chamadas
poupa a cota por minuto. Esgotadas as repetições, a falha vira
`ProvedorIndisponivel`, e o julgamento para para ser retomado.
"""

import asyncio
import hashlib
import math
import os
import time
from collections.abc import Sequence
from importlib import metadata

# A telemetria do RAGAS mandaria o uso a um servidor de terceiros: fica desligada,
# antes do import, porque a leitura é guardada em cache.
os.environ.setdefault("RAGAS_DO_NOT_TRACK", "true")

import openai  # noqa: E402
from ragas.llms import llm_factory  # noqa: E402
from ragas.metrics.collections import FactualCorrectness, Faithfulness  # noqa: E402

from rag_fabrica.portas import ProvedorIndisponivel  # noqa: E402

# A API da Gemini compatível com a OpenAI, para o plano B do juiz.
URL_GEMINI_OPENAI = "https://generativelanguage.googleapis.com/v1beta/openai/"

TEMPERATURA = 0.0
# As afirmações de uma resposta longa passam de 1.024 tokens, o padrão do RAGAS, e o
# modelo de raciocínio do juiz gasta parte da saída antes do JSON.
MAXIMO_TOKENS = 8192


class JuizRagas:
    def __init__(
        self,
        provedor: str,
        modelo: str,
        url: str,
        chave: str,
        pausa: float = 2.0,
        repeticoes: int = 5,
        timeout: float = 120.0,
    ):
        self._provedor = provedor
        self._modelo = modelo
        self._url = url
        self._chave = chave
        self._pausa = pausa
        self._repeticoes = repeticoes
        self._timeout = timeout

    def __repr__(self) -> str:
        return f"JuizRagas({self.identificador})"  # sem a chave (RNF05)

    @property
    def identificador(self) -> str:
        return f"{self._provedor}:{self._modelo}"

    @property
    def versao(self) -> dict[str, str]:
        return {
            "ragas": metadata.version("ragas"),
            "temperatura": str(TEMPERATURA),
            "prompts": hash_dos_prompts(),
        }

    def fidelidade(self, pergunta: str, resposta: str, contextos: Sequence[str]) -> float | None:
        return self._medir(lambda llm: Faithfulness(llm=llm).ascore(
            user_input=pergunta, response=resposta, retrieved_contexts=list(contextos)
        ))

    def correcao_factual(self, resposta: str, referencia: str) -> float | None:
        return self._medir(lambda llm: FactualCorrectness(llm=llm, mode="f1").ascore(
            response=resposta, reference=referencia
        ))

    def _medir(self, metrica) -> float | None:
        time.sleep(self._pausa)
        try:
            resultado = asyncio.run(self._com_cliente(metrica))
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as erro:
            status = getattr(erro, "status_code", "sem resposta")
            raise ProvedorIndisponivel(f"{self._provedor} {status} {self._modelo}") from None
        valor = resultado.value
        return None if valor is None or (isinstance(valor, float) and math.isnan(valor)) else float(valor)

    async def _com_cliente(self, metrica):
        # Um cliente por medida: o `asyncio.run` fecha o laço, e o cliente fica preso a ele.
        async with openai.AsyncOpenAI(
            base_url=self._url, api_key=self._chave, max_retries=self._repeticoes, timeout=self._timeout
        ) as cliente:
            llm = llm_factory(
                self._modelo, provider="openai", client=cliente, temperature=TEMPERATURA, max_tokens=MAXIMO_TOKENS
            )
            return await metrica(llm)


def hash_dos_prompts() -> str:
    """O hash das instruções dos prompts das duas métricas, para o registro do julgamento."""
    from ragas.metrics.collections.factual_correctness.util import ClaimDecompositionPrompt
    from ragas.metrics.collections.faithfulness.util import NLIStatementPrompt, StatementGeneratorPrompt

    textos = [getattr(p(), "instruction", type(p).__name__) for p in
              (StatementGeneratorPrompt, NLIStatementPrompt, ClaimDecompositionPrompt)]
    return hashlib.sha256("\n\0\n".join(textos).encode()).hexdigest()[:16]
