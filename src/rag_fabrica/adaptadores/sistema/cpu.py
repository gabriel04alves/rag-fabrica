"""CPU do processo do worker (SPEC-054).

O uso é o tempo de CPU do processo (usuário e sistema, todas as threads) entre duas
leituras, dividido pelo tempo de relógio, em porcentagem de um núcleo: 200% são dois
núcleos cheios. Sem dependência nova: `os.times` e `time.monotonic` bastam.
"""

import os
import time
from collections.abc import Callable


def _tempo_cpu() -> float:
    tempos = os.times()
    return tempos.user + tempos.system


class MedidorCpu:
    """Cada chamada devolve o uso desde a chamada anterior (ou desde a construção)."""

    def __init__(
        self,
        tempo_cpu: Callable[[], float] = _tempo_cpu,
        relogio: Callable[[], float] = time.monotonic,
    ):
        self._tempo_cpu = tempo_cpu
        self._relogio = relogio
        self._cpu_anterior = tempo_cpu()
        self._instante_anterior = relogio()

    def __call__(self) -> int | None:
        cpu, instante = self._tempo_cpu(), self._relogio()
        decorrido = instante - self._instante_anterior
        uso = cpu - self._cpu_anterior
        self._cpu_anterior, self._instante_anterior = cpu, instante
        if decorrido <= 0:
            return None
        return round(100 * uso / decorrido)


def nucleos_disponiveis() -> int:
    """Núcleos que o processo pode usar; no contêiner sem limite, os do host."""
    try:
        return len(os.sched_getaffinity(0))
    except AttributeError:  # fora do Linux
        return os.cpu_count() or 1
