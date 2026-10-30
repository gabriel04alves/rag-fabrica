---
description: Revisa a entrega da branch atual contra a tese com a skill tcc-rag-fabrica e pondera com você os pontos antes do PR
argument-hint: "[foco da revisão, opcional]"
allowed-tools: Bash(git status:*), Bash(git branch:*), Bash(git log:*), Bash(git diff:*), Bash(ls:*)
disable-model-invocation: true
---

# /revisar

Foco pedido pelo humano (vazio = revisão completa): $ARGUMENTS

Esta é a revisão acadêmica da entrega. Ela confere se o que foi construído serve à pesquisa: a cadeia CBB → requisito → funcionalidade → métrica, as regras do trabalho e o que a entrega rende para o texto. O agente não decide sozinho: aponta os pontos e pondera cada um com o humano.

Siga o `AGENTS.md` e `docs/processo/fluxo-de-entrega.md`.

## Contexto

- Branch atual: !`git branch --show-current`
- Mudanças locais: !`git status --short`
- Commits da entrega: !`git log --oneline dev..HEAD`
- Arquivos mudados: !`git diff --stat dev...HEAD`
- Specs ativas: !`ls docs/specs/ativas`

## 1. Confira

- A branch corresponde a uma spec em `docs/specs/ativas/`, e a árvore está limpa.
- A seção "Verificação" está preenchida, com todos os critérios passando. Se não estiver, avise e sugira `/verificar` primeiro. Revisar antes é possível, mas a revisão vale para o commit revisado.

## 2. Carregue o contexto acadêmico

1. Invoque a skill `tcc-rag-fabrica`.
2. Leia as referências que a entrega pede:
   - `km-itcmf.md` (o KM do IT-CMF, o recorte de CBBs e a tradução dos códigos da KAM que os documentos do repositório ainda usam) sempre;
   - `contexto-academico.md` (objetivos, DSR, memória organizacional, taxonomia) sempre;
   - `requisitos.md` (CBB do KM de cada requisito) e `decisoes.md` (fechadas, propostas, pendentes, fora do escopo e ordem de corte) sempre;
   - `avaliacao.md` se a entrega toca recuperação, resposta, log, golden ou avaliação;
   - `arquitetura.md` se a entrega toca estrutura;
   - `escrita.md` se a entrega gera material para o texto.
3. Leia a spec, o diff da entrega (`git diff dev...HEAD`; num hotfix, `main...HEAD`) e os documentos do repositório que a skill cita (`docs/arquitetura/visao-geral.md`, `docs/adr/`, `docs/memoria/pendencias.md`).

## 3. Avalie

Para cada item, procure evidência no diff e na spec, e não no que a spec promete.

| # | Pergunta | Onde olhar |
| --- | --- | --- |
| 1 | **Rastreio:** cada funcionalidade entregue serve a um RF ou RNF e a um CBB do KM (traduza o código da KAM da spec)? Há código sem requisito? CBB diagnosticado (KM A3, B1, B6) virou código sem pedido? | Spec, diff, `requisitos.md`, `km-itcmf.md` |
| 2 | **Métrica:** que métrica da avaliação mede o que foi entregue, e os dados para ela já são registrados (por exemplo, campos de `consultas`, classes, SHAs, versão do perfil)? | `avaliacao.md`, diff |
| 3 | **RAG agêntico planejado:** no máximo 9 chamadas ao LLM por pergunta, sem tool calling nativo, sem laço decidido pelo modelo e sem framework de agentes; as ferramentas só leem o índice e nenhum agente escolhe o repositório; o modo simples continua como queda. Papel, chamada ou ferramenta nova tem ADR? | Diff do `responder`, de `aplicacao/multiagente/`, de `aplicacao/chamadas.py` e dos adaptadores; ADR-0025 |
| 4 | **Taxonomia e A3:** a classe vem do `Enum` único? A entrega preserva o diferencial A3 e a configuração "agêntico sem A3" (metadado de classe e `tipo_fonte` em cada chunk)? | Diff, `contexto-academico.md` |
| 5 | **Avaliação honesta:** a avaliação usa o mesmo `responder`, com índice e perfil congelados, sem caminho paralelo? | Diff, RF19 |
| 6 | **Reprodutibilidade e segredos:** modelo, versão do perfil e SHAs registrados; segredos mascarados e nunca exibidos | Diff, RNF03, RF18 |
| 7 | **Escopo:** nada de "Fora do escopo" nem de decisão fechada foi reaberto; o que depende de pendência está marcado `PENDENTE:` e citado | `decisoes.md`, `pendencias.md` |
| 8 | **Objetivo e DSR:** que objetivo específico (1 a 6) a entrega avança e em que etapa da DSR ela entra (projeto, demonstração, avaliação)? | `contexto-academico.md` |
| 9 | **Para o texto:** que decisão, tabela ou número desta entrega vai para os capítulos 4 ou 5, com o motivo de cada escolha técnica? Que pergunta da banca ela abre? | `escrita.md` |
| 10 | **Prazo:** a entrega está no caminho crítico? O que ela muda no cronograma e na ordem de corte? | `decisoes.md`, `estado.md` |
| 11 | **Divergências:** a skill e os documentos do repositório discordam em algo que a entrega tocou? | Skill, `AGENTS.md`, ADRs |

## 4. Pondere com o humano

1. Mostre a tabela # | Ponto | Evidência | Risco para a tese | Proposta, só com os itens que pedem atenção. Diga em uma linha quais itens passaram sem ressalva.
2. Para cada ponto que pede decisão, pergunte com `AskUserQuestion` (até 4 por vez), com as opções que couberem:
   - **Ajustar nesta entrega:** o ajuste vira tarefa nova na spec;
   - **Registrar como pendência:** vai para `docs/memoria/pendencias.md`;
   - **Levar ao orientador:** vai para a seção do orientador em `pendencias.md`;
   - **Aceitar como está:** com a justificativa, que vira delimitação no texto.
3. Não decida pelo humano um ponto que mexe na tese, no escopo ou numa decisão fechada. Se a conversa revelar uma decisão de arquitetura, ela vira ADR Proposto.

## 5. Registre

- Substitua o conteúdo da seção "Revisão acadêmica" da spec por:
  - data e commit revisado;
  - os CBBs e o objetivo atendidos;
  - a tabela Ponto | Decisão | Onde ficou (tarefa, pendência, ADR, aceito);
  - "Para o texto": o que a entrega rende para os capítulos.
- Ajustes aceitos viram tarefas novas, desmarcadas, em "Tarefas".
- Faça o commit `docs: record SPEC-NNN academic review`, com a atribuição padrão do Claude Code, e dê `git push`.

## 6. Termine

- **Há ajustes:** próximo `/implementar`, depois `/verificar` e `/revisar` de novo.
- **Sem ajustes:** próximo `/pr`. Uma revisão técnica do diff é opcional, com `/code-review`.
