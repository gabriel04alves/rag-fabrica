# `dominio/avaliacao`

O golden, a rodada e as métricas da avaliação, sem dependência de tecnologia (RF08, RF19, SPEC-057).

| Módulo | Responsabilidade |
| --- | --- |
| `golden.py` | Esquema do golden (`PerguntaGolden`, `AtivoReferencia`, `Categoria`, `Esperado`), leitura do JSONL com erro por linha e resolução do SHA curto por prefixo. |
| `catalogo.py` | O catálogo do índice para o validador (caminhos por ramo, issues, PRs, commits, períodos da linha do tempo, diretórios de autoria) e `conferir_golden`, que aponta o que falta. |
| `rodada.py` | `Configuracao` (Base, agêntico, sem A3, Cruzado), os escopos de cada pergunta com a troca do Cruzado, o `Congelamento` com as divergências e o `RegistroRodada` (RF19, RNF03). |
| `saida.py` | `Saida`, `TrechoGuardado` e `EtapaGuardada`: uma linha por tentativa, com a resposta bruta, os trechos por agente, o contexto fixo, as notas, o plano e as etapas; `ultimas` dá a última tentativa de cada par. |
