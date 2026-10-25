# SPEC-039: modo multiagente

Passo manual da [SPEC-039](../specs/ativas/039-modo-multiagente.md), no app, com o modo ligado e modelos gratuitos. A comparação com o modo simples é a memória de uso do humano (spin-off).

## Preparação

1. No `.env`: `MODO_MULTIAGENTE=on`, `RAG_MODELO_LEVE`, `RAG_MODELO_MEDIO` e `RAG_MODELO_FORTE` (`groq:`, `ollama:` ou `gemini:` seguido do modelo) e, se usar a Groq, `GROQ_API_KEY`. Anotar os três valores aqui.
2. Conferir os limites da conta da Groq em Settings › Limits do console e anotar em `docs/memoria/aprendizados.md`.
3. `uv run streamlit run src/rag_fabrica/app/servidor.py`, com o projeto do `fabricaTransparencia`, já indexado.

## Perguntas

| # | Pergunta | O que conferir |
| --- | --- | --- |
| 1 | "Qual o histórico do projeto?" | Cita a linha do tempo e cobre do primeiro ao último mês (a falha da consulta 54) |
| 2 | Uma pergunta de "por quê" (por exemplo, "Por que o projeto usa Vue?") | Cita issue, PR ou commit; não mistura ramos |
| 3 | "Desenhe um diagrama do projeto para mim" | Diagrama só com ligações que o mapa mostra; a estrutura não repete em lista (a falha da consulta 48) |
| 4 | "Quem trabalhou em components/charts?" | Só handles; confere com o `git log` (passo da SPEC-008) |
| 5 | Uma pergunta fora do escopo (por exemplo, "Qual o cronograma do projeto Zeppelin?") | Abre com "Não encontrei isso nos repositórios do escopo.", sem fontes, e sugere quem trabalhou perto |
| 6 | "O que é um serializer e como o projeto usa?" | O conceito vem com o selo "conhecimento geral"; o uso no projeto vem com citação clicável |

## O que conferir em todas

- Toda resposta que não é abstenção tem ao menos uma fonte clicável, e nenhum `[geral]` fala do projeto.
- Latência de cada pergunta (o registro tem a da consulta e a de cada etapa).
- No banco: `SELECT id, modo, veredito, chamadas, marcas_gerais, latencia_ms, plano FROM consultas ORDER BY id DESC LIMIT 6;` e `SELECT * FROM consultas_etapas WHERE consulta_id = <id> ORDER BY ordem;`. Nenhuma pergunta passa de 9 chamadas.
- A impressão do humano: a resposta ficou melhor que a do modo simples? O custo (latência, cota) é aceitável?

## Resultado

Pendente (`/verificar`).
