"""Embeddings e geração pela Gemini API (ADR-0010)."""

import math
import time
from collections.abc import Callable, Sequence

from google import genai
from google.genai import errors, types

MODELO_EMBEDDING = "gemini-embedding-001"
DIMENSAO = 768
TENTATIVAS = 5


def cliente_gemini(api_key: str) -> genai.Client:
    return genai.Client(api_key=api_key)


def _com_repeticao(chamada: Callable, espera: Callable[[float], None]):
    """Repete em erro temporário (429 ou 5xx), com espera crescente."""
    for tentativa in range(TENTATIVAS):
        try:
            return chamada()
        except errors.APIError as erro:
            temporario = erro.code == 429 or erro.code >= 500
            if not temporario or tentativa == TENTATIVAS - 1:
                raise
            espera(2**tentativa)


def _normalizar(vetor: Sequence[float]) -> list[float]:
    # Abaixo de 3.072 dimensões, o gemini-embedding-001 não devolve vetor unitário.
    norma = math.sqrt(sum(v * v for v in vetor)) or 1.0
    return [v / norma for v in vetor]


class EmbedderGemini:
    def __init__(self, cliente, lote: int = 100, espera: Callable[[float], None] = time.sleep):
        self._cliente = cliente
        self._lote = lote
        self._espera = espera

    @property
    def nome(self) -> str:
        return f"{MODELO_EMBEDDING}-{DIMENSAO}"

    def embeddar_documentos(self, textos: Sequence[str]) -> list[list[float]]:
        vetores = []
        for i in range(0, len(textos), self._lote):
            vetores += self._embeddar(textos[i : i + self._lote], "RETRIEVAL_DOCUMENT")
        return vetores

    def embeddar_consulta(self, texto: str) -> list[float]:
        return self._embeddar([texto], "RETRIEVAL_QUERY")[0]

    def _embeddar(self, textos: Sequence[str], tarefa: str) -> list[list[float]]:
        config = types.EmbedContentConfig(task_type=tarefa, output_dimensionality=DIMENSAO)
        resposta = _com_repeticao(
            lambda: self._cliente.models.embed_content(
                model=MODELO_EMBEDDING, contents=list(textos), config=config
            ),
            self._espera,
        )
        return [_normalizar(e.values) for e in resposta.embeddings]


class GeradorGemini:
    def __init__(
        self,
        cliente,
        modelo: str,
        temperatura: float = 0.2,
        espera: Callable[[float], None] = time.sleep,
    ):
        self._cliente = cliente
        self._modelo = modelo
        self._temperatura = temperatura
        self._espera = espera

    @property
    def modelo(self) -> str:
        return self._modelo

    def gerar(self, instrucoes: str, conteudo: str) -> str:
        config = types.GenerateContentConfig(
            system_instruction=instrucoes, temperature=self._temperatura
        )
        resposta = _com_repeticao(
            lambda: self._cliente.models.generate_content(
                model=self._modelo, contents=conteudo, config=config
            ),
            self._espera,
        )
        if not resposta.text:
            raise RuntimeError(f"O modelo {self._modelo} devolveu resposta vazia")
        return resposta.text
