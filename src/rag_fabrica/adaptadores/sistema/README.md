# `adaptadores/sistema`

Serviços locais entregues aos casos de uso pela composição.

| Módulo | Responsabilidade |
| --- | --- |
| `relogio.py` | `RelogioSistema`: instante UTC e duração monotônica. |
| `memoria.py` | Memória residente do processo, com queda para o pico fora do Linux. |
| `cpu.py` | `MedidorCpu`: uso de CPU do processo entre duas leituras; núcleos que o processo enxerga. |
| `pseudonimo.py` | `PseudonimizadorHmac`: id pseudônimo por HMAC (RNF04). |
| `ambiente.py` | `AmbienteLocal`: o commit do código (`git rev-parse`), as versões das bibliotecas (`importlib.metadata`) e a data de coleta das discussões, para o registro da rodada (SPEC-057). |
