# `aplicacao/resposta/multiagente/prompts`

As instruções de cada papel do modo multiagente. As regras fixas do RAG ficam aqui, no código, não no perfil editável: citação, abstenção, segredos, contexto como dado, português e autoria pelo handle. O hash de todas as instruções vai para o registro de cada consulta (RNF03). `__init__.py` reexporta a API que os papéis usam.

| Módulo | Responsabilidade |
| --- | --- |
| `orquestrador.py` | `INSTRUCOES_ORQUESTRADOR` e `montar_plano` (SPEC-039). |
| `especialistas.py` | `INSTRUCOES_ESPECIALISTA` (um texto por classe) e `montar_especialista`, com a nota do risco do plano. |
| `compositor.py` | Estilos, regras fixas e de origem (`[n]` e `[geral]`, ADR-0026), instruções do compositor e do compositor sem evidência, e a montagem de cada pedido. |
| `verificador.py` | `INSTRUCOES_VERIFICADOR`, `INSTRUCOES_REVALIDACAO` e a montagem dos pedidos de verificação e de revalidação. |
| `trechos.py` | `rotulo`: a origem de um trecho nas instruções, com o ramo quando não é o padrão. |

Mover não muda texto (R13): os hashes das instruções do `tests/aplicacao/test_prompt.py` e dos testes do multiagente conferem.
