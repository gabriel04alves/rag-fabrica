# `aplicacao/resposta`

Da pergunta à resposta registrada. O mesmo caminho serve ao chat e à CLI de avaliação (RF19).

| Módulo ou subpacote | Responsabilidade |
| --- | --- |
| `responder.py` | `Responder`, em passos: perfil, pedido (com a reescrita e o ramo), estratégia, sugestão de autores e fechamento (RF19). `rastrear` devolve também a `Consulta` registrada, com a origem (chat ou avaliação), o contexto fixo e as notas do ramo (SPEC-057). |
| `registro_consulta.py` | `montar_consulta` e o `Registrador`: grava a consulta, com sucesso ou erro, e avisa o fim ao modo desenvolvedor (RF16, RF18). |
| `estrategia.py` | `Pedido` e `Registro`: o contrato entre o `Responder` e as estratégias. |
| `recuperacao.py` | A busca nos repositórios: limiar, ramo, junção dos trechos e ordem cronológica (RF06, RF14). |
| `saida.py` | A saída do modelo: citações renumeradas, abstenção do modelo e recusa da política (RF12, RF14). |
| `simples.py` | `EstrategiaSimples`: uma busca e uma chamada; também a queda do multiagente. |
| `prompt.py` | Instruções fixas, reescrita, moldura da política e montagem do conteúdo. |
| `chamadas.py` | Teto de chamadas ao LLM, etapas do registro e fallback da cadeia (ADR-0025, ADR-0028). |
| `ramos.py` | O ramo nomeado na pergunta: reconhecimento, avisos e `com_aviso_do_ramo`, sem LLM (SPEC-044). |
| [`multiagente/`](multiagente/README.md) | O modo multiagente: orquestrador, especialistas, compositor e verificador (ADR-0025). |
| `base.py` | `EstrategiaBase`: a configuração Base da avaliação, uma chamada sem índice com o primário do compositor (SPEC-057). |
