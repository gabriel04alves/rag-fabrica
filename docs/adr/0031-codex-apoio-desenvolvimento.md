# ADR-0031: Codex como ferramenta adicional de apoio ao desenvolvimento

- **Status:** Proposto
- **Data:** 2026-10-30
- **Requisitos:** RNF08; processo SDD de todas as entregas
- **Origem:** autorização do humano na abertura da SPEC-050

## Contexto

O ADR-0006, Aceito, prevê Claude Code e Codex. O ADR-0013, ainda Proposto, restringe o desenvolvimento ao Claude Code e pede um ADR novo caso outro agente entre. Na SPEC-050, o humano autorizou manter e commitar a exclusão de `.agents/`, justificando-a pela entrada do Codex como ferramenta de apoio extra.

## Decisão proposta

Usar também o Codex no desenvolvimento, subordinado ao mesmo `AGENTS.md`, memória, specs, ADRs e commands. Claude Code continua disponível. A ferramenta não autoriza pular aprovação, implementação, verificação, revisão acadêmica ou merge.

As skills locais de apoio em `.agents/` ficam fora do Git. Os documentos versionados do projeto continuam sendo a fonte de verdade. Nenhuma instalação local de skill é requisito para executar o produto. Registrar a ferramenta que de fato realizou o trabalho, sem atribuir autoria ao Claude Code quando o trabalho foi feito pelo Codex.

## Alternativas consideradas

- Usar somente Claude Code, como propõe o ADR-0013: não corresponde à escolha atual do humano.
- Versionar outra cópia completa das skills: amplia manutenção sem necessidade nesta entrega.

## Consequências

- A SPEC-050 inclui a mudança do `.gitignore` explicitamente autorizada pelo humano.
- Não muda stack, dependências, serviços, configuração do app ou agentes do RAG.
- O aceite formal deste ADR e a destinação do ADR-0013 ficam com o humano; ambos permanecem Propostos até essa decisão. O ADR-0006 não é alterado.
- O ambiente local de skills não é reproduzido pelo clone; as regras e decisões necessárias à entrega ficam nos documentos versionados.
