# `dominio/resposta/agentes`

Entidades e regras do modo multiagente (ADR-0025 e ADR-0026). O esforço é
um nível; a composição o liga aos modelos configurados. O `__init__.py`
reexporta os símbolos públicos que os consumidores já importavam.

| Módulo | Responsabilidade |
| --- | --- |
| `papeis.py` | Papéis, especialidades, esforço por papel, estilo, risco e modos de resposta. |
| `leitura.py` | Leitura tolerante do JSON e reconhecimento dos especialistas. |
| `plano.py` | TarefaAgente, Plano e PlanoInvalido: o plano não escolhe repositório. |
| `veredito.py` | Veredito, SituacaoVeredito e VereditoInvalido, com uma revalidação. |
| `etapa.py` | Etapa e SituacaoEtapa: registro de uma chamada ao LLM. |
| `marcas.py` | MARCA_GERAL e contar_marcas_gerais para a atribuição de origem. |
| `variante.py` | `Variante`: a completa do chat, a Base sem índice e a sem raciocínio (sem o porquê, a classe A3 e a linha do tempo), só pedidas pela avaliação (SPEC-057). |

`plano.py` e `veredito.py` usam `leitura.ler_json` e `leitura.especialista`.
Esses auxiliares perderam o prefixo privado ao passarem a ser compartilhados
(R8); seus corpos e as mensagens de validação continuam iguais.
