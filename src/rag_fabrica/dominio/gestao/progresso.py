"""Etapas e contagens de progresso da ingestão (SPEC-029)."""

from dataclasses import dataclass
from enum import StrEnum


class EtapaIngestao(StrEnum):
    """Etapas da ingestão na ordem em que o worker passa por elas (SPEC-029)."""

    DISCUSSOES = "discussoes"
    RAMOS = "ramos"
    HISTORICO = "historico"
    ATIVOS = "ativos"
    EMBEDDING = "embedding"
    INDICE = "indice"

    @property
    def rotulo(self) -> str:
        return _ROTULOS_ETAPA[self]


_ROTULOS_ETAPA = {
    EtapaIngestao.DISCUSSOES: "issues e PRs",
    EtapaIngestao.RAMOS: "ramos",
    EtapaIngestao.HISTORICO: "commits e autores",
    EtapaIngestao.ATIVOS: "ativos e chunks",
    EtapaIngestao.EMBEDDING: "embedding",
    EtapaIngestao.INDICE: "gravando no índice",
}


@dataclass(frozen=True)
class ProgressoIngestao:
    """Onde a ingestão está. Só etapa e contagens, nunca texto ingerido (RF18)."""

    etapa: EtapaIngestao
    ramos: int | None = None  # conhecido depois da leitura dos ramos
    textos_embeddados: int = 0
    textos_total: int | None = None  # conhecido depois dos chunks
    memoria_mb: int | None = None  # RAM do worker neste instante (SPEC-049)
    cpu_pct: int | None = None  # CPU do worker desde o aviso anterior; 100 é um núcleo (SPEC-054)
    threads: int | None = None  # RAG_EMBEDDER_THREADS do worker; `None` é o padrão do PyTorch
    nucleos: int | None = None  # núcleos que o processo do worker enxerga

    @property
    def fracao(self) -> float | None:
        """Textos embeddados sobre o total, ou `None` antes de saber o total."""
        if self.textos_total is None:
            return None
        return self.textos_embeddados / self.textos_total if self.textos_total else 1.0

    @property
    def descricao(self) -> str:
        """Texto curto que a página e a CLI mostram."""
        partes = [self.etapa.rotulo]
        if self.textos_total is not None:
            partes[0] += f" {_milhar(self.textos_embeddados)}/{_milhar(self.textos_total)} textos"
        if self.ramos is not None:
            partes.append(f"{self.ramos} ramos")
        return " · ".join(partes)


def _milhar(n: int) -> str:
    return f"{n:,}".replace(",", ".")
