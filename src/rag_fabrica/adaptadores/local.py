"""Embeddings locais, em CPU, com o `sentence-transformers` (ADR-0023).

O modelo, a revisão dos pesos e a dimensão chegam da composição (ADR-0021). O
PyTorch só é importado na primeira chamada: o app e os testes não pagam a
carga quando o embedder é outro.
"""

import threading
from collections.abc import Callable, Sequence
from typing import Any

# Em CPU, o fp32 foi mais rápido que o bf16 padrão dos pesos (aprendizados.md).
PRECISAO = "float32"
# Chunks de até 2.048 tokens: lote pequeno segura o pico de RAM.
LOTE = 4


def carregar_sentence_transformer(precisao: str, threads: int | None = None, **argumentos: Any):
    import torch
    from sentence_transformers import SentenceTransformer

    if threads is not None:
        # Global ao processo: sem isso o PyTorch abre uma thread por núcleo do host,
        # mesmo sob o limite de CPU do contêiner (SPEC-049).
        torch.set_num_threads(threads)
    return SentenceTransformer(model_kwargs={"dtype": getattr(torch, precisao)}, **argumentos)


class _EmbedderLocal:
    _prompt_consulta: str
    _prompt_documento: str | None  # nulo: o documento vai sem prefixo
    _argumentos_carga: dict[str, Any] = {}

    def __init__(
        self,
        modelo: str,
        revisao: str,
        dimensao: int,
        lote: int = LOTE,
        threads: int | None = None,
        carregar: Callable[..., Any] = carregar_sentence_transformer,
    ):
        self._modelo = modelo
        self._revisao = revisao
        self._dimensao = dimensao
        self._lote = lote
        self._threads = threads
        self._carregar = carregar
        self._carregado = None
        self._trava = threading.Lock()  # o Streamlit atende sessões em threads

    @property
    def nome(self) -> str:
        return f"{self._modelo.rsplit('/', 1)[-1]}-{self._dimensao}-{self._revisao[:7]}"

    @property
    def revisao(self) -> str:
        return self._revisao

    @property
    def dimensao(self) -> int:
        return self._dimensao

    def embeddar_documentos(self, textos: Sequence[str]) -> list[list[float]]:
        if not textos:
            return []
        if self._prompt_documento is None:
            # Vazio, e não nulo: com nulo, o modelo aplicaria o prompt padrão.
            return self._embeddar(textos, prompt="")
        return self._embeddar(textos, prompt_name=self._prompt_documento)

    def embeddar_consulta(self, texto: str) -> list[float]:
        return self._embeddar([texto], prompt_name=self._prompt_consulta)[0]

    def _modelo_carregado(self):
        with self._trava:
            if self._carregado is None:
                try:
                    self._carregado = self._carregar(
                        model_name_or_path=self._modelo,
                        revision=self._revisao,
                        device="cpu",
                        precisao=PRECISAO,
                        threads=self._threads,
                        **self._argumentos_carga,
                    )
                except Exception as erro:
                    # Sem troca de modelo: vetores de outro modelo não se comparam.
                    raise RuntimeError(
                        f"Não foi possível carregar o modelo de embedding {self._modelo} "
                        f"({self._revisao[:7]}): {erro}"
                    ) from erro
            return self._carregado

    def _embeddar(self, textos: Sequence[str], **prompt: str) -> list[list[float]]:
        vetores = self._modelo_carregado().encode(
            list(textos),
            batch_size=self._lote,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
            **prompt,
        )
        if len(vetores) != len(textos) or vetores.shape[1] != self._dimensao:
            raise RuntimeError(
                f"{self._modelo} devolveu {len(vetores)} vetores de {vetores.shape[1]} dimensões "
                f"para {len(textos)} textos; a configuração pede {self._dimensao}"
            )
        return vetores.tolist()


class EmbedderEmbeddingGemma(_EmbedderLocal):
    """Só o núcleo de texto: os codificadores de imagem e áudio ficam de fora."""

    _prompt_consulta = "SearchQuery"
    _prompt_documento = "Document"
    _argumentos_carga = {"config_kwargs": {"vision_config": None, "audio_config": None}}


class EmbedderHarrier(_EmbedderLocal):
    """A instrução de tarefa vai só na consulta."""

    _prompt_consulta = "web_search_query"
    _prompt_documento = None
