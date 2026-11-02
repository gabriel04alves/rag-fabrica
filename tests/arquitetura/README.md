# Guardas de arquitetura

Análise estática de `src/rag_fabrica`, só com `ast` e `pathlib`.
Execute `uv run pytest tests/arquitetura -v`; a suíte normal também as executa.

| Módulo | Responsabilidade |
| --- | --- |
| `catraca.py` | `EXCECOES`, motivos, tetos iniciais e recusa de exceções obsoletas |
| `leitura.py` | Leitura do AST e resolução estática de imports absolutos, relativos e aliases |
| `test_tamanhos.py` | Tetos de módulos, classes, funções e pastas (R7, R15) |
| `test_pacotes.py` | Inicializadores, __all__, nomes, README e docstrings (R9, R10, R12, R14, N3) |
| `test_dependencias.py` | Símbolos privados, TYPE_CHECKING e utilitários com escopo (R5, R8, R17) |

Uma exceção só permanece enquanto a infração existir; tamanhos não podem
crescer além do retrato inicial. Ao resolvê-la, retire a entrada correspondente.
R6 e R11 também exigem revisão humana: AST não prova responsabilidade única
nem que uma função é semanticamente genérica. R13 usa a suíte de comportamento
e hashes existentes. Ciclos por contrato entram na tarefa 3 e o espelho dos
contextos na tarefa 9, conforme a SPEC-034.
