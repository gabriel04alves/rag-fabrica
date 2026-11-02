# `dominio/gestao`

Entidades da operação administrativa e do worker.

| Módulo | Responsabilidade |
| --- | --- |
| `projetos.py` | Projetos, visibilidade e repositórios expostos por projetos abertos (ADR-0016). |
| `jobs.py` | Pedidos da fila do worker, prazos e recusas (RF02). |
| `progresso.py` | Etapas e contagens do progresso da ingestão (SPEC-029). |
| `situacao.py` | JobEmExecucao e SituacaoDaIngestao: situação agregada do painel (SPEC-049). |
| `estado.py` | EstadoRepositorio: situação de um repositório na gestão (RF02). |
| `sincronizacao.py` | Agenda única de sincronização (RF03). |
| `painel.py` | Consultas registradas e números agregados do painel (RF16). |
