# SPEC-045: Skill e documentos alinhados ao RAG agêntico antes do Cap. 4

- **Status:** Rascunho
- **Tipo:** docs
- **Requisitos:** rastreio CBB → requisito → funcionalidade → métrica (objetivo específico 2); toca RF02, RF07, RF11, RF14, RF16
- **CBBs:** Suporte
- **ADRs relacionados:** [ADR-0025](../../adr/0025-modo-multiagente-implementacao-propria.md), [ADR-0026](../../adr/0026-resposta-aberta-com-atribuicao-de-origem.md) (Propostos), ADR-0013, ADR-0014, ADR-0016, ADR-0022, ADR-0023
- **Depende de:** `pendência: Modo multiagente com o orientador` (só para o enquadramento); o `/plano` da SPEC-010 (configurações da rodada)
- **Marco:** Texto (meados de novembro de 2026)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

A skill `tcc-rag-fabrica` e os documentos de `docs/` descrevem o artefato como ele é: o RAG agêntico como modo padrão, o embedder local, a permissão por projeto e as regras atuais de citação e abstenção. Assim o Cap. 4 pode ser escrito a partir deles sem repetir afirmações superadas. Junta as pendências da seção "Lacunas de documentação" num só lugar.

## Fora do escopo

- Escrever os capítulos do TCC no Overleaf.
- Mudar código, requisitos ou ADRs. Um ADR muda de status só por decisão do humano.
- Decidir o enquadramento acadêmico. A spec registra o que o orientador decidir.
- Editar `docs/contexto/`.

## Pronto quando

- [ ] Cada pendência de "skill desatualizada" de `pendencias.md` fica fechada com a data: embedder, checkpoint, RF07, RF14, RF16, RF02, permissão por projeto, camada prata, autoria, Codex e regra 9 dos commits. A classe A4 entra só se o ADR-0022 for aceito. Conferência: um `grep` pelos termos superados na skill não acha nada (comando descrito na Verificação).
- [ ] O `references/decisoes.md` da skill traz o cronograma e a ordem de corte do roadmap de 2026-10-25 (segundo), e não mais a busca híbrida como primeiro corte.
- [ ] O `references/avaliacao.md` da skill descreve as configurações da rodada decididas na SPEC-010, com o modo agêntico e a configuração RAG simples, mais a regra de "sem A3" no modo agêntico.
- [ ] O `references/contexto-academico.md` da skill e `docs/arquitetura/visao-geral.md` descrevem o enquadramento decidido com o orientador: o modo agêntico como parte dos objetivos específicos ou como trabalho futuro. O objetivo 5 fica alinhado ao que a avaliação mede.
- [ ] O `glossario.md` traz a definição dos códigos de CBB (B2, B3, B4, C1, C2, C4) e os termos do modo agêntico que faltarem.
- [ ] `docs/requisitos/funcionais.md` e a skill descrevem do mesmo jeito o RF06, o RF12 e o RF14 nos dois modos (conferência lado a lado na Verificação).

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Levantar as divergências entre a skill e `docs/` (lista das pendências)
- [ ] Atualizar `references/` e o `SKILL.md` da skill
- [ ] Atualizar `visao-geral.md`, `glossario.md` e os requisitos onde divergirem
- [ ] Fechar as pendências em `pendencias.md`

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- Criada no roadmap de 2026-10-25 (segundo). Só mexe em documentos e cabe numa sessão com pouco recurso de máquina (ordem de execução por ambiente). Os critérios que dependem do orientador ou da SPEC-010 podem fechar depois dos outros.
