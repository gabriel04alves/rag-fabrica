"""Embedding e operações do índice vetorial (ADR-0003, RF02)."""

from collections.abc import Sequence
from typing import Any, Protocol, runtime_checkable

from rag_fabrica.dominio import (
    Chunk,
    DiferencaIndice,
    Trecho,
    TipoFonte,
)


Vetor = list[float]


@runtime_checkable
class Embedder(Protocol):
    @property
    def nome(self) -> str:
        """Modelo e dimensão, usados no nome da collection."""
        ...

    @property
    def revisao(self) -> str:
        """Versão fixa dos pesos; num modelo de API, o próprio id do modelo (RNF03)."""
        ...

    @property
    def dimensao(self) -> int: ...

    def embeddar_documentos(self, textos: Sequence[str]) -> list[Vetor]: ...

    def embeddar_consulta(self, texto: str) -> Vetor: ...


@runtime_checkable
class IndiceVetorial(Protocol):
    def substituir(
        self, colecao: str, chunks: Sequence[Chunk], vetores: Sequence[Vetor]
    ) -> None:
        """Recria a collection com estes chunks. Só o worker chama."""
        ...

    def chunks(self, colecao: str) -> list[Chunk]:
        """Todos os chunks que a collection guarda; `LookupError` se ela não existe (SPEC-015)."""
        ...

    def aplicar(self, colecao: str, diferenca: DiferencaIndice, vetores: Sequence[Vetor]) -> None:
        """Apaga, acrescenta, substitui e atualiza o metadado, sem refazer a collection.

        `vetores` acompanha `diferenca.precisa_de_embedding`, na mesma ordem; o que só
        mudou de metadado mantém o vetor que já tem. Só o worker chama.
        """
        ...

    def remover(self, colecao: str) -> None:
        """Apaga a collection, se existe. Só o worker chama."""
        ...

    def remover_documento(self, colecao: str, documento_id: int) -> None:
        """Tira os chunks do documento da collection de documentos. Só o worker chama."""
        ...

    def gravar_documento(
        self, colecao: str, documento_id: int, chunks: Sequence[Chunk], vetores: Sequence[Vetor]
    ) -> None:
        """Troca só os chunks deste documento na collection de documentos. Só o worker chama."""
        ...

    def buscar(
        self,
        colecao: str,
        vetor: Vetor,
        k: int,
        documentos: Sequence[int] | None = None,
        tipos: Sequence[TipoFonte] | None = None,
        ramo: str | None = None,
        em_andamento: bool | None = None,
    ) -> list[Trecho]:
        """Os k trechos mais próximos, em ordem crescente de distância cosseno.

        Com `documentos`, só os chunks desses documentos (RF04): a collection de
        documentos é uma só, e o projeto da conversa escolhe quais valem. Com
        `tipos`, só os chunks desses tipos de fonte: a busca por classe de cada
        especialista (SPEC-039). Com `ramo`, arquivo, commit e PR precisam
        trazê-lo em `ramos`; os outros tipos não guardam ramo e passam (SPEC-044,
        SPEC-043). Com `em_andamento` falso, saem os arquivos que só estão em
        ramos em andamento; verdadeiro, ficam só eles (SPEC-043). Só vale nas
        collections de repositório.
        """
        ...

    def por_tipo(self, colecao: str, tipo: TipoFonte) -> list[Chunk]:
        """Todos os chunks de um tipo, em ordem de linha, fora da busca por semelhança.

        Generaliza o `mapa`: o mapa e a linha do tempo inteira são ferramentas de
        leitura do modo multiagente (SPEC-039).
        """
        ...

    def mapa(self, colecao: str) -> list[Chunk]:
        """Os chunks do mapa do repositório, em ordem de linha; vazio sem mapa.

        Vão para o contexto de toda resposta, fora da busca por semelhança (SPEC-038).
        """
        ...

    def configuracao(self, colecao: str) -> dict[str, Any]:
        """Parâmetros fixos do índice da collection, como o HNSW, para registro (RNF03)."""
        ...
