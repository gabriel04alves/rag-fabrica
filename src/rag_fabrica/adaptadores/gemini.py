"""Embeddings e geração pela Gemini API (ADR-0020, que substitui o ADR-0010)."""

import math
import time
from collections.abc import Callable, Sequence

from google import genai
from google.genai import errors, types

from rag_fabrica.dominio import Geracao
from rag_fabrica.portas import ProvedorIndisponivel

MODELO_EMBEDDING = "gemini-embedding-2"
DIMENSAO = 768

# O `gemini-embedding-2` ignora o `task_type` sem avisar; a tarefa vai num
# prefixo do texto, no formato da documentação, e a busca é assimétrica.
PREFIXO_DOCUMENTO = "title: none | text: "
PREFIXO_CONSULTA = "task: search result | query: "
TENTATIVAS = 5


def cliente_gemini(api_key: str) -> genai.Client:
    return genai.Client(api_key=api_key)


# A cota gratuita do embedding conta cada texto do lote como uma requisição
# (100 por minuto). No 429, a API diz quanto esperar; sem isso, um minuto.
ESPERA_COTA = 60.0
ESPERA_COTA_MAXIMA = 120.0  # acima disso é cota diária: melhor falhar com a mensagem
FOLGA_COTA = 1.0


def _atraso_pedido(erro: errors.APIError) -> float | None:
    """O `retryDelay` do `RetryInfo` de um 429, em segundos, se a API mandou."""
    detalhes = ((erro.details or {}).get("error") or {}).get("details") or []
    for detalhe in detalhes:
        atraso = str(detalhe.get("retryDelay", "")).removesuffix("s")
        try:
            return float(atraso)
        except ValueError:
            continue
    return None


def _espera_do_erro(erro: errors.APIError, tentativa: int) -> float | None:
    """Quanto esperar antes de repetir, ou `None` se o erro não é temporário."""
    if erro.code == 429:
        atraso = _atraso_pedido(erro)
        if atraso is None:
            return ESPERA_COTA
        return atraso + FOLGA_COTA if atraso <= ESPERA_COTA_MAXIMA else None
    if erro.code >= 500:
        return 2**tentativa
    return None


def _com_repeticao(chamada: Callable, espera: Callable[[float], None]):
    """Repete em erro temporário: no 429, o tempo que a cota pede; no 5xx, espera crescente."""
    for tentativa in range(TENTATIVAS):
        try:
            return chamada()
        except errors.APIError as erro:
            segundos = _espera_do_erro(erro, tentativa)
            if segundos is None or tentativa == TENTATIVAS - 1:
                raise
            espera(segundos)


def _normalizar(vetor: Sequence[float]) -> list[float]:
    # O gemini-embedding-001 não devolvia vetor unitário abaixo de 3.072
    # dimensões; o 2 já devolve, e renormalizar não muda nada.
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

    @property
    def revisao(self) -> str:
        return MODELO_EMBEDDING  # a API não expõe a versão dos pesos

    @property
    def dimensao(self) -> int:
        return DIMENSAO

    def embeddar_documentos(self, textos: Sequence[str]) -> list[list[float]]:
        vetores = []
        for i in range(0, len(textos), self._lote):
            vetores += self._embeddar(textos[i : i + self._lote], PREFIXO_DOCUMENTO)
        return vetores

    def embeddar_consulta(self, texto: str) -> list[float]:
        return self._embeddar([texto], PREFIXO_CONSULTA)[0]

    def _embeddar(self, textos: Sequence[str], prefixo: str) -> list[list[float]]:
        config = types.EmbedContentConfig(output_dimensionality=DIMENSAO)
        # Um `Content` por texto: o `gemini-embedding-2` junta uma lista de
        # strings num só conteúdo e devolve um vetor só, sem erro.
        conteudos = [types.Content(parts=[types.Part(text=prefixo + t)]) for t in textos]
        resposta = _com_repeticao(
            lambda: self._cliente.models.embed_content(
                model=MODELO_EMBEDDING, contents=conteudos, config=config
            ),
            self._espera,
        )
        if len(resposta.embeddings) != len(textos):
            raise RuntimeError(
                f"{MODELO_EMBEDDING} devolveu {len(resposta.embeddings)} vetores para {len(textos)} textos"
            )
        return [_normalizar(e.values) for e in resposta.embeddings]


class GeradorGemini:
    """Modelo e temperatura chegam a cada chamada, do perfil ativo (SPEC-006, ADR-0021)."""

    def __init__(self, cliente, espera: Callable[[float], None] = time.sleep):
        self._cliente = cliente
        self._espera = espera

    def gerar(
        self, instrucoes: str, conteudo: str, modelo: str, temperatura: float, formato_json: bool = False
    ) -> Geracao:
        config = types.GenerateContentConfig(
            system_instruction=instrucoes,
            temperature=temperatura,
            response_mime_type="application/json" if formato_json else None,
        )
        try:
            resposta = _com_repeticao(
                lambda: self._cliente.models.generate_content(
                    model=modelo, contents=conteudo, config=config
                ),
                self._espera,
            )
        except errors.APIError as erro:
            # Sobrecarga ou cota: o núcleo tenta o próximo modelo da cadeia (SPEC-042).
            if erro.code == 429 or erro.code >= 500:
                raise ProvedorIndisponivel(f"gemini respondeu {erro.code} ao gerar com {modelo}") from None
            raise
        if not resposta.text:
            raise RuntimeError(f"O modelo {modelo} devolveu resposta vazia")
        # Os tokens de raciocínio, quando o modelo pensa, não entram na saída.
        uso = resposta.usage_metadata
        return Geracao(
            resposta.text,
            tokens_entrada=uso.prompt_token_count if uso else None,
            tokens_saida=uso.candidates_token_count if uso else None,
        )
