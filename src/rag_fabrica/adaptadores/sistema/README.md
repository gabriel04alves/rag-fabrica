# `adaptadores/sistema`

Serviços locais entregues aos casos de uso pela composição.

| Módulo | Responsabilidade |
| --- | --- |
| `relogio.py` | `RelogioSistema`: instante UTC e duração monotônica. |
| `memoria.py` | Memória residente do processo, com queda para o pico fora do Linux. |
| `pseudonimo.py` | `PseudonimizadorHmac`: id pseudônimo por HMAC (RNF04). |
