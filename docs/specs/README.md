# Specs (SDD)

Cada entrega do desenvolvimento tem uma spec: o contrato entre o humano e o agente sobre o que fazer, o que não fazer e quando está pronto.

## Ciclo de uma spec

1. **Rascunho:** o humano ou o agente copia [`template.md`](template.md) para `NNN-titulo.md` e preenche objetivo, requisitos cobertos e critérios de aceite.
2. **Aprovada:** o humano revisa e muda o status. O agente só implementa specs aprovadas.
3. **Em andamento:** o agente implementa, marcando as tarefas e registrando desvios na própria spec.
4. **Concluída:** todos os critérios de aceite passam e a verificação foi executada. O agente atualiza `memoria/estado.md`.

Uma decisão de arquitetura que surge durante a spec vira ADR; a spec só aponta para ele.

## Regras

- Um critério de aceite é verificável: um teste, um comando ou uma checagem manual descrita passo a passo.
- Os critérios vêm do "Aceite" dos requisitos em [`requisitos/funcionais.md`](../requisitos/funcionais.md), refinados se preciso.
- Uma spec pequena é melhor que uma grande. Se passar de uns dez critérios, divida.
- "Fora do escopo" é obrigatório; é o que impede o agente de expandir a entrega.

## Índice

| Spec | Título | Requisitos | Status |
| --- | --- | --- | --- |
| — | Nenhuma spec criada ainda | — | — |

Sugestão de primeira spec: a fatia vertical, uma pergunta respondida de ponta a ponta sobre um repositório, com citação e linha em `consultas` (RF06, RF12, RF16, RNF01, RNF08).
