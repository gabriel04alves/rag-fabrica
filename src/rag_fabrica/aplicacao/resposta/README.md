# `aplicacao/resposta`

Da pergunta à resposta registrada. O mesmo caminho serve ao chat e à CLI de avaliação (RF19).

| Módulo ou subpacote | Responsabilidade |
| --- | --- |
| `responder.py` | `Responder`: perfil, escopo, reescrita, estratégia, sugestão e registro (RF19). |
| `simples.py` | O modo simples: uma busca e uma chamada; também a queda do multiagente. |
| `prompt.py` | Instruções fixas, reescrita, moldura da política e montagem do conteúdo. |
| `chamadas.py` | Teto de chamadas ao LLM, etapas do registro e fallback da cadeia (ADR-0025, ADR-0028). |
| `ramos.py` | O ramo nomeado na pergunta (SPEC-044). |
| [`multiagente/`](multiagente/README.md) | O modo multiagente: orquestrador, especialistas, compositor e verificador (ADR-0025). |
