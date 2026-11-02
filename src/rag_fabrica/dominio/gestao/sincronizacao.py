"""A agenda da sincronização dos repositórios (SPEC-015, RF03).

Uma agenda só, para todos os repositórios indexados e não pausados. O intervalo
é fixo e conta da última execução; as datas ficam em UTC.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta

# A cada 1, 6 ou 12 horas, diária ou semanal.
INTERVALOS_HORAS = (1, 6, 12, 24, 168)
INTERVALO_PADRAO_HORAS = 24
SOLICITANTE_AGENDA = "agenda"  # `solicitado_por` dos jobs que a agenda enfileira (RNF02)


@dataclass(frozen=True)
class AgendaSincronizacao:
    ativa: bool = False
    intervalo_horas: int = INTERVALO_PADRAO_HORAS
    ultima_em: datetime | None = None
    alterada_por: str = ""  # quem mexeu por último, pelo id do usuário
    alterada_em: datetime | None = None

    def __post_init__(self) -> None:
        if self.intervalo_horas not in INTERVALOS_HORAS:
            raise ValueError(f"Intervalo inválido: {self.intervalo_horas} h")

    @property
    def proxima_em(self) -> datetime | None:
        """Nula com a agenda desligada ou antes de qualquer execução contada."""
        if not self.ativa or self.ultima_em is None:
            return None
        return self.ultima_em + timedelta(hours=self.intervalo_horas)

    def vencida(self, agora: datetime) -> bool:
        proxima = self.proxima_em
        return proxima is not None and agora >= proxima
