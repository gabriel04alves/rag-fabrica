"""RAM do processo do worker, em MB (SPEC-049).

Lê o conjunto residente (VmRSS) do `/proc`, que é o que o limite de memória do contêiner
conta. Fora do Linux, cai para o pico do processo (`resource`).
"""

from pathlib import Path

PROC_STATUS = Path("/proc/self/status")


def memoria_do_processo_mb(status: Path = PROC_STATUS) -> int:
    try:
        for linha in status.read_text().splitlines():
            if linha.startswith("VmRSS:"):
                return int(linha.split()[1]) // 1024  # kB
    except OSError:
        pass
    import resource
    import sys

    pico = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return pico // (1024 * 1024) if sys.platform == "darwin" else pico // 1024
