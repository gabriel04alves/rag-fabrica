"""Relógio do sistema para instantes UTC e duração monotônica."""

import time
from datetime import UTC, datetime


class RelogioSistema:
    def agora(self) -> datetime:
        return datetime.now(UTC)

    def segundos(self) -> float:
        return time.perf_counter()
