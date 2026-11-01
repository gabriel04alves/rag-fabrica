# SPEC-051: Copiar resposta do modelo

- **Status:** Concluída (2026-11-01)
- **Tipo:** feat
- **Requisitos:** RF07, RNF01
- **CBBs:** KM B5 (instrumenta, pelo chat); KM A4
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

- [x] Cada resposta, inclusive abstenção e mensagem reaberta, tem botão de copiar à direita e joinhas à esquerda quando disponíveis.
- [x] O botão copia o texto integral da resposta, preservando links e blocos de código em Markdown.
- [x] O controle tem rótulo acessível e confirmação de cópia; falhas de acesso à área de transferência são informadas.
- [x] Verificação manual no navegador confirma cópia, disposição e avaliação preservada.
- [x] `uv run lint-imports` e testes pertinentes passam.

## Plano

Proposta para aprovação: ajustar a linha de ações de `src/rag_fabrica/app/app_pages/chat.py`, mantendo a avaliação à esquerda e o controle de cópia à direita. Conferir a API instalada do Streamlit para escolher o recurso de cópia; se necessário, usar componente v2 restrito à interface, sem dependência nova. Copiar o texto original da mensagem em Markdown. Não mudar núcleo, banco ou provedores.

## Tarefas

- [x] Implementar o controle de cópia e sua disposição.
- [x] Verificar no navegador e executar os checks pertinentes.

## Verificação

**2026-11-01, commit `9b4ea96`.** Todos os critérios passaram.

| Critério | Como | Resultado |
| --- | --- | --- |
| Botão à direita e joinhas à esquerda, também na abstenção e na conversa reaberta | `tests/app/test_chat.py` e passo manual no navegador (localhost) | Passou |
| Cópia integral em Markdown, com links e blocos de código | Passo manual: colado num editor | Passou |
| Rótulo acessível, confirmação e erro informado | `tests/app/test_chat.py` e passo manual (confirmação vista) | Passou |
| Verificação manual: cópia, disposição e avaliação preservada | Passo manual do humano, em 2026-11-01: o voto continua funcionando | Passou |
| `lint-imports` e testes pertinentes | `uv run pytest tests/app`, `uv run lint-imports` | Passou |

```
224 passed in 58.05s
Contracts: 9 kept, 0 broken.
```

## Revisão acadêmica

**2026-11-01, commit `9b4ea96`.** A entrega serve ao RF07 (chat) e instrumenta o KM B5 (compartilhamento): quem recebe a resposta leva o Markdown com as fontes para outro lugar. É só interface. Não toca o `responder`, o fluxo agêntico, o registro de consultas nem a avaliação (RF19). O campo CBBs dizia "Suporte", termo que não se usa mais; virou KM B5 e KM A4. Sem ponto para decidir e sem ganho direto para o texto, além de constar entre as funcionalidades do chat no Cap. 4.

## Desvios e notas

Pedido direto do humano em 2026-10-31. Spec aprovada e implementação na branch atual autorizada, para seguir com o PR existente. A pasta permanece inalterada até o command correspondente. Componente v2 inline sem dependência nova; cópia exige permissão do navegador e contexto seguro (HTTPS ou localhost).
