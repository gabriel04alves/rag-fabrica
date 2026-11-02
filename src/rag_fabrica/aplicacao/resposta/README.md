# `aplicacao/resposta`

Da pergunta à resposta registrada. O mesmo caminho serve ao chat e à CLI de avaliação (RF19).

| Módulo ou subpacote | Responsabilidade |
| --- | --- |
| `responder.py` | `Responder`: perfil, escopo, reescrita, estratégia, sugestão e registro (RF19). |
| `estrategia.py` | `Pedido` e `Registro`: o contrato entre o `Responder` e as estratégias. |
| `recuperacao.py` | A busca nos repositórios: limiar, ramo, junção dos trechos e ordem cronológica (RF06, RF14). |
| `saida.py` | A saída do modelo: citações renumeradas, abstenção do modelo e recusa da política (RF12, RF14). |
| `simples.py` | `EstrategiaSimples`: uma busca e uma chamada; também a queda do multiagente. |
| `prompt.py` | Instruções fixas, reescrita, moldura da política e montagem do conteúdo. |
| `chamadas.py` | Teto de chamadas ao LLM, etapas do registro e fallback da cadeia (ADR-0025, ADR-0028). |
| `ramos.py` | O ramo nomeado na pergunta (SPEC-044). |
| [`multiagente/`](multiagente/README.md) | O modo multiagente: orquestrador, especialistas, compositor e verificador (ADR-0025). |
