# SPEC-045: Skill e documentos alinhados ao RAG agêntico como núcleo

- **Status:** Rascunho
- **Tipo:** docs
- **Requisitos:** rastreio CBB → requisito → funcionalidade → métrica (objetivo específico 2); toca RF02, RF07, RF09, RF11, RF14, RF16
- **CBBs:** Suporte
- **ADRs relacionados:** [ADR-0025](../../adr/0025-modo-multiagente-implementacao-propria.md), [ADR-0026](../../adr/0026-resposta-aberta-com-atribuicao-de-origem.md) (Propostos), ADR-0013, ADR-0014, ADR-0016, ADR-0022, ADR-0023, ADR-0028
- **Depende de:** nada. O enquadramento nos objetivos específicos segue com o orientador (`pendência: Modo multiagente com o orientador`), mas não bloqueia
- **Marco:** Texto (meados de novembro de 2026)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

A skill `tcc-rag-fabrica` e os documentos de `docs/` descrevem o artefato como ele é: o RAG agêntico é o núcleo e o foco da entrega, o modo simples é só o caminho de queda, e a avaliação não compara os modos. Assim o Cap. 4 pode ser escrito a partir deles sem repetir afirmações superadas. Roadmap de 2026-10-30 (segundo), decisão do humano: só os ajustes na skill que reflitam isso, nada além.

## Fora do escopo

- Escrever os capítulos do TCC no Overleaf.
- Mudar código, requisitos ou ADRs. Um ADR muda de status só por decisão do humano.
- A explicação de cada agente e das escolhas finas (SPEC-047).
- Editar `docs/contexto/`.

## Pronto quando

- [ ] A regra 1 da skill e o `references/decisoes.md` descrevem o RAG agêntico como núcleo, com o modo simples como queda, e tiram a ablação entre os modos (SPEC-037 abandonada).
- [ ] O `references/avaliacao.md` da skill traz as quatro configurações da SPEC-010 (Base, agêntico, agêntico sem A3, Cruzado), as repetições decididas e as métricas que ficaram nas SPEC-031, 011 e 012.
- [ ] O `references/decisoes.md` da skill traz o cronograma e a ordem de corte do roadmap de 2026-10-30 (segundo), e não mais a busca híbrida como primeiro corte.
- [ ] Cada pendência de "skill desatualizada" de `pendencias.md` fica fechada com a data: embedder, checkpoint, RF07, RF09, RF14, RF16, RF02, permissão por projeto, camada prata, autoria, Codex e regra 9 dos commits. A classe A4 entra só se o ADR-0022 for aceito. Conferência: um `grep` pelos termos superados na skill não acha nada (comando descrito na Verificação).
- [ ] O `glossario.md` traz a definição dos códigos de CBB (B2, B3, B4, C1, C2, C4) e os termos do modo agêntico que faltarem.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Levantar as divergências entre a skill e `docs/` (lista das pendências)
- [ ] Atualizar `references/` e o `SKILL.md` da skill
- [ ] Atualizar o `glossario.md`
- [ ] Fechar as pendências em `pendencias.md`

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- Criada no roadmap de 2026-10-25 (segundo). Só mexe em documentos e cabe numa sessão com pouco recurso de máquina.
- Roadmap de 2026-10-30 (segundo): virou a primeira entrega, enxuta. Saíram o critério do enquadramento com o orientador (fica na pendência) e a conferência lado a lado dos RF06, RF12 e RF14 (vai para a SPEC-047). Entraram o agêntico como núcleo e o RF09 na skill.
- 2026-10-30, pedido do humano numa sessão fora do fluxo de commands: a entrega também leva a troca do referencial da KAM pelo KM do IT-CMF.
  - **Na skill:** `references/km-itcmf.md` (novo) explica o IT-CMF, o KM, os 10 CBBs, o recorte, a tradução dos códigos da KAM e a lente de decisão para código. Os demais arquivos da skill passam a usar o KM.
  - **No repositório:** o [ADR-0030](../../adr/0030-km-no-lugar-da-kam.md) (Proposto) registra a correspondência. O glossário define os códigos dos dois sistemas, e o critério do glossário fica atendido com eles.
  - **Fora da skill:** o item 3 do `/revisar`, que ainda conferia "no máximo duas chamadas", passou a conferir o teto do modo agêntico; a linha da skill no `AGENTS.md` foi ajustada.
  - **Ficou de fora:** a troca dos códigos de CBB nos documentos vivos, que espera o aceite do ADR-0030.
  - **Classe A4:** a skill a descreve só pelo upload, com o ADR-0022 Proposto; a pendência segue aberta até o aceite.
