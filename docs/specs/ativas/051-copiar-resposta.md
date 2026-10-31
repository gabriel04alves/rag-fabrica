# SPEC-051: Copiar resposta do modelo

- **Status:** Em andamento (aprovada em 2026-10-31)
- **Tipo:** feat
- **Requisitos:** RF07, RNF01
- **CBBs:** Suporte
- **ADRs relacionados:** nenhum novo
- **Depende de:** nada
- **Marco:** Complementos
- **Branch:** feat/049-capacidade-ingestao (autorização expressa do humano)
- **PR:** [#52](https://github.com/gabriel04alves/rag-fabrica/pull/52)

## Objetivo

Permitir copiar a resposta do modelo por um pequeno botão à direita da linha de ações, no canto oposto aos joinhas.

## Fora do escopo

- Alterar a avaliação ou a geração de respostas.
- Copiar a pergunta ou o conteúdo do painel de fontes.

## Pronto quando

- [ ] Cada resposta, inclusive abstenção e mensagem reaberta, tem botão de copiar à direita e joinhas à esquerda quando disponíveis.
- [ ] O botão copia o texto integral da resposta, preservando links e blocos de código em Markdown.
- [ ] O controle tem rótulo acessível e confirmação de cópia; falhas de acesso à área de transferência são informadas.
- [ ] Verificação manual no navegador confirma cópia, disposição e avaliação preservada.
- [ ] `uv run lint-imports` e testes pertinentes passam.

## Plano

Proposta para aprovação: ajustar a linha de ações de `src/rag_fabrica/app/app_pages/chat.py`, mantendo a avaliação à esquerda e o controle de cópia à direita. Conferir a API instalada do Streamlit para escolher o recurso de cópia; se necessário, usar componente v2 restrito à interface, sem dependência nova. Copiar o texto original da mensagem em Markdown. Não mudar núcleo, banco ou provedores.

## Tarefas

- [x] Implementar o controle de cópia e sua disposição.
- [ ] Verificar no navegador e executar os checks pertinentes.

## Verificação

2026-10-31: import-linter com 9 contratos preservados. 33 testes do chat passaram (`33 passed in 22.04s`); `git diff --check` limpo. Verificação manual no navegador pendente (agent-browser indisponível no ambiente).

## Revisão acadêmica

Pendente.

## Desvios e notas

Pedido direto do humano em 2026-10-31. Spec aprovada e implementação na branch atual autorizada, para seguir com o PR existente. A pasta permanece inalterada até o command correspondente. Componente v2 inline sem dependência nova; cópia exige permissão do navegador e contexto seguro (HTTPS ou localhost).
