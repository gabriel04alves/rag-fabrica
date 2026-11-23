# `dominio/avaliacao`

O golden, a rodada e as métricas da avaliação, sem dependência de tecnologia (RF08, RF19, SPEC-057).

| Módulo | Responsabilidade |
| --- | --- |
| `golden.py` | Esquema do golden (`PerguntaGolden`, `AtivoReferencia`, `Categoria`, `Esperado`), leitura do JSONL com erro por linha e resolução do SHA curto por prefixo. |
