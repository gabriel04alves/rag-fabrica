---
name: grill-me
description: Entrevista implacável para afiar um plano, spec ou desenho antes de implementar.
disable-model-invocation: true
---

# Grill me

Entreviste o humano sem trégua sobre o plano, a spec ou o desenho em questão, até que vocês dois tenham o mesmo entendimento.

## Como conduzir

- Percorra a árvore de decisões ramo a ramo. Resolva primeiro as decisões de que outras dependem.
- Faça uma pergunta por vez. Junto de cada pergunta, dê a sua resposta recomendada e o motivo em uma frase.
- Se a resposta está no repositório (código, `docs/`, ADRs, requisitos), vá ler em vez de perguntar.
- Aponte contradições com o `AGENTS.md`, os ADRs, os requisitos e as pendências abertas.
- Procure o que falta: caso de erro, critério de pronto que não dá para verificar, escopo implícito, dependência nova.
- Não aceite "depois a gente vê" em decisão que bloqueia a implementação: registre como pendência.
- Pare quando não restar decisão aberta que mude o que será construído, ou quando o humano pedir.

## Ao terminar

Resuma o que ficou decidido e registre cada coisa no lugar certo:

| Resultado | Onde |
| --- | --- |
| Ajuste de escopo, plano ou critério de pronto | A spec em `docs/specs/` |
| Decisão que depende do humano ou do orientador | `docs/memoria/pendencias.md` |
| Escolha de tecnologia ou de arquitetura | ADR novo em `docs/adr/`, status Proposto |

Escreva em português.
