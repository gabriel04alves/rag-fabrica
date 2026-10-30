"""Diferença entre os chunks do índice e os que a ingestão montou (SPEC-015).

A identidade é `Chunk.id` (caminho, blob e linhas). O arquivo alterado tem blob
novo, então só os chunks dele mudam de id; o ramo que saiu do conjunto deixa
ids sem par, que são apagados (expurgo do ADR-0027). Só o texto novo ou mudado
precisa de embedding.

O `sha` do chunk não conta como mudança: todo commit novo o troca em todos os
chunks, e o conteúdo de quem tem o mesmo id é o mesmo. O chunk mantém o SHA da
ingestão que o gravou, e o link da citação segue valendo.
"""

from collections.abc import Sequence
from dataclasses import dataclass, field, replace

from rag_fabrica.dominio.modelos import Chunk


@dataclass(frozen=True)
class DiferencaIndice:
    acrescentar: list[Chunk] = field(default_factory=list)  # id novo
    substituir: list[Chunk] = field(default_factory=list)  # id igual, texto diferente
    atualizar: list[Chunk] = field(default_factory=list)  # id e texto iguais, metadado diferente
    apagar: list[str] = field(default_factory=list)  # ids que sumiram
    inalterados: int = 0

    @property
    def precisa_de_embedding(self) -> list[Chunk]:
        return [*self.acrescentar, *self.substituir]

    @property
    def vazia(self) -> bool:
        return not (self.acrescentar or self.substituir or self.atualizar or self.apagar)


def _por_id(chunks: Sequence[Chunk]) -> dict[str, Chunk]:
    """Ids únicos; o repetido fica com o primeiro, como o Chroma faria."""
    unicos: dict[str, Chunk] = {}
    for chunk in chunks:
        unicos.setdefault(chunk.id, chunk)
    return unicos


def diferenca_do_indice(antigos: Sequence[Chunk], novos: Sequence[Chunk]) -> DiferencaIndice:
    """O que acrescentar, substituir, atualizar e apagar para o índice ficar igual a `novos`."""
    velhos, atuais = _por_id(antigos), _por_id(novos)
    acrescentar, substituir, atualizar = [], [], []
    inalterados = 0
    for id_, novo in atuais.items():
        velho = velhos.get(id_)
        if velho is None:
            acrescentar.append(novo)
        elif velho.texto != novo.texto:
            substituir.append(novo)
        elif replace(velho, sha=novo.sha) != novo:
            atualizar.append(novo)
        else:
            inalterados += 1
    apagar = [id_ for id_ in velhos if id_ not in atuais]
    return DiferencaIndice(acrescentar, substituir, atualizar, apagar, inalterados)
