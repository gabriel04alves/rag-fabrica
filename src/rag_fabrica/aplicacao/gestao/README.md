# `aplicacao/gestao`

O que o admin opera pela interface. O trabalho longo vira job na fila (RF02).

| Módulo | Responsabilidade |
| --- | --- |
| `catalogo.py` | `ListarRepositorios`, a leitura do catálogo. |
| `repositorios.py` | Estado de cada repositório e as ações por job: sincronizar, reindexar, pausar e remover (RF02). |
| `projetos.py` | Projetos, visibilidade e acesso por usuário (RF01, ADR-0016). |
| `inventario.py` | Inventário da organização na interface e exportação. |
| `jobs.py` | `ListarJobs`, `PainelDaIngestao`, `SolicitarIngestao` e `SolicitarInventario` (RF02). |
| `sincronizacao.py` | Agenda e "sincronizar todos"; só enfileiram (SPEC-015). |
| `painel.py` | `PainelDeUso`: consultas, abstenções e feedback (RF16, RF17). |
| [`documentos/`](documentos/README.md) | Documentos enviados: envio, vínculo, descrição, remoção e leitura (RF04, RF11, RF15). |
