# Specs (SDD)

Cada entrega do desenvolvimento tem uma spec: o contrato entre o humano e o agente sobre o que fazer, o que não fazer e quando está pronto. Uma entrega é uma spec, uma branch e um PR, e percorre os commands descritos em [`processo/fluxo-de-entrega.md`](../processo/fluxo-de-entrega.md).

## Pastas

| Pasta | Significa | Status possíveis |
| --- | --- | --- |
| [`backlog/`](backlog/) | Planejada, ainda sem branch | Rascunho, Aprovada |
| [`ativas/`](ativas/) | Com branch e PR em rascunho abertos | Rascunho, Aprovada, Em andamento |
| [`finalizadas/`](finalizadas/) | Verificada, revisada e encerrada | Concluída, Abandonada |

- As specs só mudam de pasta pelos commands, com `git mv`.
- Na `dev` só aparecem `backlog/` e `finalizadas/`; a entrega ativa está na branch dela.
- O nome é `NNN-slug.md`, com número sequencial que nunca é reaproveitado e slug sem acento. O NNN liga spec, branch e PR.

## Ciclo de uma spec

1. **Rascunho** (`backlog/`): o `/roadmap` cria a spec a partir de [`template.md`](template.md), com objetivo, requisitos, CBBs, critérios e tarefas preliminares.
2. **Plano** (`ativas/`): o `/plano` abre a branch, move a spec e preenche Plano e Tarefas.
3. **Aprovada:** o humano aprova no fim do `/plano`. O agente só implementa specs aprovadas.
4. **Em andamento:** o `/implementar` executa as tarefas, marcando cada uma e registrando desvios na própria spec.
5. **Verificada e revisada:** o `/verificar` registra a evidência de cada critério, e o `/revisar` confere a entrega contra a tese com o humano.
6. **Concluída** (`finalizadas/`): o `/pr` encerra a spec quando todos os critérios passam e a revisão acadêmica está feita. O merge leva a spec à `dev`.

**Abandonada** (`finalizadas/`): a entrega saiu do roadmap ou foi interrompida, com o motivo no Status.

Uma decisão de arquitetura que surge durante a spec vira ADR; a spec só aponta para ele.

## Regras

- Um critério de aceite é verificável: um teste, um comando ou uma checagem manual descrita passo a passo.
- Os critérios vêm do "Aceite" dos requisitos em [`requisitos/funcionais.md`](../requisitos/funcionais.md), refinados se preciso.
- Uma spec pequena é melhor que uma grande. Se passar de uns dez critérios, divida.
- "Fora do escopo" é obrigatório; é o que impede o agente de expandir a entrega.
- Toda spec cita os requisitos e os CBBs que atende: é o rastreio CBB → requisito → funcionalidade → métrica do TCC.

## Roadmap

Ordem das entregas, mantida pelos commands. O link aponta para a pasta onde a spec está.

| Ordem | Spec | Título | Requisitos | CBBs | Depende de | Marco | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| — | — | Roadmap ainda não planejado: rode `/roadmap` | — | — | — | — | — |

A primeira entrega sugerida é a fatia vertical: scaffold do projeto e uma pergunta respondida de ponta a ponta sobre um repositório, com citação e linha em `consultas` (RF06, RF12, RF16, RNF01, RNF08).

### Fora do roadmap

Requisitos vigentes que nenhuma spec cobre, com o motivo. Preenchido pelo `/roadmap`.

- Nada ainda.
